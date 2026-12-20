import argparse
import datetime
import getpass
import json
import os
import pronotepy
import re
import random
import shutil
import textwrap
import uuid as uuid_module
from collections import defaultdict
from pathlib import Path
from urllib.request import urlretrieve

CONFIG_DIR = Path(os.getenv("PRONOTECFG", "./config"))
EXPORT_DIR = Path(os.getenv("PRONOTEEXPORT", "./export"))
CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"
UUID_FILE = CONFIG_DIR / "uuid"
SETTINGS = CONFIG_DIR / "settings.json"

class Obj(dict):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key, value in self.items():
            super().__setitem__(key, self._wrap(value))

    @staticmethod
    def _wrap(value):
        if isinstance(value, dict) and not isinstance(value, Obj):
            return Obj(value)
        if isinstance(value, list):
            return [Obj._wrap(v) for v in value]
        return value

    def __setitem__(self, key, value):
        super().__setitem__(key, self._wrap(value))

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None

    def __setattr__(self, name, value):
        self[name] = value

    def __delattr__(self, name):
        try:
            del self[name]
        except KeyError:
            raise AttributeError(name) from None

def save_credentials(credentials):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    tmp = CREDENTIALS_FILE.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(credentials, indent=2),
        encoding="utf-8",
    )

    os.chmod(tmp, 0o600)
    tmp.replace(CREDENTIALS_FILE)

def save_settings(settings):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    tmp = SETTINGS.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(settings, indent=2),
        encoding="utf-8",
    )

    os.chmod(tmp, 0o666)
    tmp.replace(SETTINGS)

def load_credentials():
    if not CREDENTIALS_FILE.exists():
        return [None, None]

    settings = Obj({
        "preferences": {
            "columns": 80
        },
        "timetable": {
            "aliases": {
                "from": {},
                "to": {}
            }
        },
        "subjects": {},
        "teachers": {},
        "classrooms": {},
        "mapping": {
            "informations": {
                "nextId": 0
            }
        }
    })
        
    if SETTINGS.exists():
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"), object_hook=Obj)

    return [json.loads(CREDENTIALS_FILE.read_text(encoding="utf-8")), settings]


def get_uuid():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if UUID_FILE.exists():
        value = UUID_FILE.read_text(encoding="utf-8").strip()
        if value:
            return value

    value = str(uuid_module.uuid4())

    UUID_FILE.write_text(value, encoding="utf-8")
    os.chmod(UUID_FILE, 0o600)

    return value

def login_from_qr():
    print("Paste the complete PRONOTE QR JSON.")
    qr_text = input("> ").strip()

    try:
        qr = json.loads(qr_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid QR JSON: {exc}")

    if not all(k in qr for k in ("url", "login", "jeton")):
        raise RuntimeError(
            "QR JSON must contain: login, jeton, url"
        )

    pin = getpass.getpass("QR PIN: ")
    device_uuid = get_uuid()

    print("Logging in with QR code...")

    client = pronotepy.Client.qrcode_login(
        qr,
        pin,
        device_uuid,
    )

    if not client.logged_in:
        raise RuntimeError("PRONOTE QR login failed.")

    save_credentials(client.export_credentials())

    print(f"\nLogin successful.\nCredentials saved to {CREDENTIALS_FILE}")


def create_client():
    [credentials, settings] = load_credentials()

    if not credentials:
        raise RuntimeError(
            "No credentials found. Run `login` first."
        )

    client = pronotepy.Client.token_login(**credentials)

    if not client.logged_in:
        raise RuntimeError(
            "PRONOTE login failed. Run `login` again with a fresh QR code."
        )

    save_credentials(client.export_credentials())

    return [client, settings]

def dev(args):
    [credentials, settings] = load_credentials()
    print(settings)

def getAlias(type: str, key: str, settings, getcolor=False):
    try:
        if type == "fromtime":
            return settings.timetable.aliases["from"][key]
        if type == "totime":
            return settings.timetable.aliases.to[key]
        if type == "subject":
            if getcolor:
                return {
                    "alias": settings.subjects[key].alias,
                    "color": settings.subjects[key].color
                }
            return settings.subjects[key].alias
        if type == "teacher":
            return settings.teachers[key].alias
        if type == "room":
            return settings.classrooms[key].alias
    except:
        return key

def dedup_lessons(lessons):
    slots = defaultdict(list)
    for lesson in lessons:
        slots[lesson.start].append(lesson)

    result = []
    for group in slots.values():
        non_canceled = [l for l in group if not l.canceled]
        pool = non_canceled or group
        result.append(max(pool, key=lambda l: l.num))

    active = [l for l in result if not l.canceled]
    def overlaps(a, b):
        return a.start < b.end and b.start < a.end
    result = [
        l for l in result
        if not l.canceled or not any(overlaps(l, a) for a in active)
    ]
    return sorted(result, key=lambda l: l.start)

def print_lesson(lesson, settings, options = []):
    start = getAlias("fromtime", lesson.start.strftime("%H:%M"), settings)
    end = getAlias("totime", lesson.end.strftime("%H:%M"), settings)

    subject = lesson.subject.name
    s = getAlias("subject", lesson.subject.name, settings, getcolor=True)

    if type(s) == dict:
        subject = s["alias"]
        color = s["color"]
    elif type(s) == str:
        subject = getAlias("subject", s, settings)
        color = lesson.background_color
    else:
        subject = lesson.subject.name
        color = lesson.background_color
    settings.subjects[subject] = {
        "color": color,
        "alias": subject
    }
    save_settings(settings)

    i = 0
    for teacher in lesson.teacher_names:
        lesson.teacher_names[i] = getAlias("teacher", teacher, settings)
        if lesson.teacher_names[i] == teacher:
            settings.teachers[teacher] = {"alias": teacher}
            save_settings(settings)
        i += 1

    teacher = ", ".join(lesson.teacher_names)
    if not teacher:
        teacher = ""

    i = 0
    for classroom in lesson.classrooms:
        lesson.classrooms[i] = getAlias("room", classroom, settings)
        if classroom == lesson.classrooms[i]:
            settings.classrooms[classroom] = {"alias": classroom}
            save_settings(settings)
        i += 1
    classrooms = ", ".join(lesson.classrooms)
    if not classrooms:
        classrooms = lesson.classroom

    parts = []
    if teacher:
        parts.append(teacher)
    if classrooms:
        parts.append(f"\x1b[1m{classrooms}\x1b[m")
    suffix = " ".join(parts) if parts else ""

    def visible_len(s: str) -> int:
        return len(re.sub(r'\x1b\[[0-9;]*m', '', s))

    if not lesson.canceled:
        color = list(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        color = f'\x1b[38;2;{color[0]};{color[1]};{color[2]}m'
        inner_one = f" \x1b[35;1m{start}\x1b[m  {color}{subject}\x1b[m"
        inner_two = f" \x1b[95;1m{end}\x1b[m  {suffix}"
    elif lesson.status == "Cours annulé" or lesson.status == "Prof. absent" or lesson.status == "Motif administratif" or lesson.status == "Classe absente":
        inner_one = f" \x1b[35;1m{start}\x1b[m  \x1b[31;9m{subject}\x1b[0;5m [{lesson.status}]\x1b[m"
        inner_two = f" \x1b[35;1m{end}\x1b[m  {", ".join(lesson.teacher_names) or "banal"} \x1b[1m{ ", ".join(lesson.classrooms) or lesson.classroom or ""}\x1b[m"
    else:
        inner_one = f" \x1b[35;1m{start}\x1b[m  \x1b[1m{lesson.status or "CANCELED"}\x1b[m"
        inner_two = f" \x1b[35;1m{end}\x1b[m"
    pad_one = max(0, (settings.preferences.columns-2) - visible_len(inner_one))
    pad_two = max(0, (settings.preferences.columns-2) - visible_len(inner_two))
    print(f"┃{inner_one}{' ' * pad_one}┃")
    print(f"┃{inner_two}{' ' * pad_two}┃")

def timetable(date):
    [client, settings] = create_client()

    if date is None:
        date = datetime.date.today()
        now = datetime.datetime.now()

        lessons = sorted(client.lessons(date), key=lambda x: x.start)

        while not lessons:
            date += datetime.timedelta(days=1)
            lessons = sorted(client.lessons(date), key=lambda x: x.start)

        if date == now.date() and lessons[-1].start <= now:
            date += datetime.timedelta(days=1)

    lessons = client.lessons(date)

    print(f"\n{' ' * int((settings.preferences.columns - len(date.strftime("%A %d %B %Y"))) / 2)}\x1b[35;1m{date.strftime("%A %d %B %Y")}\x1b[m")

    if not lessons:
        print("No lessons.")
        return

    lessons = dedup_lessons(lessons)

    print(f"┏{"━"*(settings.preferences.columns-2)}┓")
    for lesson in lessons:
        print_lesson(lesson, settings)
        if lessons[len(lessons)-1] != lesson:
            print(f"┠{"─"*(settings.preferences.columns-2)}┨")
    print(f"┗{"━"*(settings.preferences.columns-2)}┛")

def averages():
    [client, settings] = create_client()

    for period in client.periods:
        if len(period.averages) != 0:
            print(f"\n \x1b[1m{period.name}\x1b[m")
        for avg in period.averages:
            if avg != []:
                subject = avg.subject.name
                try:
                    color = getAlias("subject", subject.split(" > ")[0], settings, getcolor=True)["color"]
                    color = list(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
                    color = f'\x1b[38;2;{color[0]};{color[1]};{color[2]}m'
                except (KeyError, AttributeError):
                    color = f"\x1b[{random.randint(31, 37)+random.randint(0, 1)*60}m"
                subject = getAlias("subject", subject.split(" > ")[0], settings)
                print(f"   {color}{subject}\x1b[m: {avg.student.replace(",", ".")}/20")

def grades(sortby):
    [client, settings] = create_client()
    print()

    for period in client.periods:
        if period.grades:
            print(f"\n\x1b[1m {period.name}\x1b\n[m")
        _grades = []
        for grade in period.grades:
            _grades.append(grade)
        if sortby == "oldest":
            _grades.sort(key=lambda x: x.date, reverse=True)
            for grade in _grades:
                print_grade(grade, settings)
        elif sortby == "subject":
            _grades.sort(key=lambda x: x.subject.name)
            for grade in _grades:
                print_grade(grade, settings)
        else:
            _grades.sort(key=lambda x: x.date)
            for grade in _grades:
                print_grade(grade, settings)

def print_grade(grade, settings):
    extra = []
    try:
        float(grade.grade.replace(",", "."))
        isNum = True
    except ValueError:
        isNum = False

    if float(grade.coefficient) != 1.0:
        extra.append(f"coef {grade.coefficient}")
    if len(extra) > 0:
        suffix = f"— {" ".join(extra)}"
    else:
        suffix = ""

    if float(grade.out_of.replace(",", ".")) == 20.0:
        out_of_20 = ""
    elif isNum:
        out_of_20 = f"= {round(float(grade.grade.replace(",", "."))/float(grade.out_of.replace(",", "."))*20.0, 2)}/20"

    try:
        color = getAlias("subject", grade.subject.name.split(" > ")[0], settings, getcolor=True)["color"]
        color = list(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        color = f'\x1b[38;2;{color[0]};{color[1]};{color[2]}m'
    except TypeError:
        color = f"\x1b[{random.randint(31, 37)+random.randint(0, 1)*60}m"

    grade.subject.name = getAlias("subject", grade.subject.name.split(" > ")[0], settings)

    if isNum:
        print(f"{color}┃\x1b[m {grade.date.strftime("%d")}    {color}{grade.subject.name.split(" > ")[0]:<35}\x1b[m \x1b[1m{grade.grade.replace(",", ".")}/{grade.out_of or "20"}\x1b[m {out_of_20} {suffix}\n{color}┃\x1b[m {grade.date.strftime("%b")}   \x1b[90m{grade.comment}\x1b[m\n")
    else:
        print(f"{color}┃\x1b[m {grade.date.strftime("%d")}   {color}{grade.subject.name.split(" > ")[0]:<35}\x1b[m \x1b[1m{grade.grade}\x1b[m {suffix}\n{color}┃\x1b[m {grade.date.strftime("%b")}   \x1b[90m{grade.comment}\x1b[m\n")

def export_timetable(day = None, portrait: bool = False, overflow: int = 0, font_size: (int, int) = (8, 3)):
    [client, _] = create_client()

    OUT = EXPORT_DIR / "timetable.pdf"
    if OUT.exists():
        OUT.unlink()

    url = client.generate_timetable_pdf(day, portrait, overflow, font_size)
    filename = "timetable.pdf.tmp"
    urlretrieve(url, filename)
    shutil.move("/app/timetable.pdf.tmp", "/export/timetable.pdf")
    print("\x1b[90m[SAVED]\x1b[m")

    OUT.chmod(0o666)

def change_setting(category, item, key, value):
    [_, settings] = create_client()
    settings[category].get(item, {})[key] = value
    save_settings(settings)

def homeworks():
    [client, settings] = create_client()

    today = datetime.date.today()
    end = today + datetime.timedelta(days=15)
    homework_items = client.homework(today)

    print(f"\nHomeworks from \x1b[1m{today.isoformat()}\x1b[m to \x1b[1m{end.isoformat()}\x1b[m\n")

    if not homework_items:
        print("\x1b[30mNo homeworks found.\x1b[m")
        return

    selected = []

    for homework in homework_items:
        if isinstance(homework.date, datetime.datetime):
            homework.date = homework.date.date()

        if isinstance(homework.date, datetime.date):
            if today <= homework.date <= end:
                selected.append(homework)

    if not selected:
        print("No homeworks for the next 7 days. :tada:")
        return

    selected.sort(
        key=lambda hw: (
            hw.date,
            hw.subject.name
        )
    )

    current_date = None

    for homework in selected:
        if isinstance(homework.date, datetime.datetime):
            homework.date = homework.date.date()

        if homework.date != current_date:
            if current_date is not None:
                print()
            current_date = homework.date

            print(f"========== \x1b[35;1m{current_date.strftime("%A %d %B %Y")}\x1b[m ==========")

        s = getAlias("subject", homework.subject.name, settings, getcolor=True)
        try:
            subject = s["alias"]
            color = s["color"]
        except (TypeError, ValueError):
            subject = getAlias("subject", homework.subject.name, settings)
            color = homework.background_color
            settings.subjects[homework.subject.name] = {
                "color": color,
                "alias": subject
            }
            save_settings(settings)
        description = homework.description

        color = list(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        color = f'\x1b[38;2;{color[0]};{color[1]};{color[2]}m'

        if homework.done:
            label = " Done "
        else:
            label = " To Do "

        print(f"  {color}{subject} \x1b[0;30;100m{label}\x1b[m")

        if description:
            lines = str(description).strip().splitlines()

            for line in lines:
                print(f"    {line}")
        
        print()

        attachements = homework.files
        for attachement in attachements:
            print(f"\033]8;;{attachement.url}\033\\{attachement.name}\033]8;;\033\\")

def informations(id=None):
    client, settings = create_client()
    infos = client.information_and_surveys()

    mapping = settings.mapping.setdefault("informations", {})
    mapping.setdefault("nextId", 0)

    known = {
        (v["title"], v["sender"], v["date"]): int(k[3:])
        for k, v in mapping.items() if k.startswith("id_")
    }
    changed = False
    for info in infos:
        k = (info.title, info.author, info.start_date.isoformat())
        if k not in known:
            new_id = mapping["nextId"]
            mapping[f"id_{new_id}"] = {"title": k[0], "sender": k[1], "date": k[2]}
            mapping["nextId"] += 1
            known[k] = new_id
            changed = True
    if changed:
        save_settings(settings)

    if id is not None:
        target = mapping[f"id_{id}"]
        if target is None:
            print(f"No information with id {id}")
            return
        for info in infos:
            if (info.title, info.author, info.start_date.isoformat()) == (target["title"], target["sender"], target["date"]):
                print(f"\n\x1b[1m{info.title}\x1b[m\n\x1b[90m{info.author} — {info.start_date}\x1b[m\n")
                for line in str(info.content()).strip().splitlines():
                    if line.strip():
                        print(textwrap.fill(
                            line.strip(),
                            width=settings.preferences.columns,
                            initial_indent="    ",
                            subsequent_indent="    ",
                        ))
                print()
                for attachement in info.attachments():
                    print(f"\033]8;;{attachement.url}\033\\{attachement.name}\033]8;;\033\\")
                return
        print("Information no longer available on the server")

    for info in infos:
        i = known[(info.title, info.author, info.start_date.isoformat())]
        title = f"\x1b[1m{info.title}\x1b[m" if not info.read else info.title
        print(f"\n\x1b[90m[{i}]\x1b[m {title}\n    \x1b[90m{info.author} — {info.start_date}\x1b[m")

def discussions(onlyRead=False):
    [client, settings] = create_client()
    for discussion in client.discussions(onlyRead):
        print(discussion.subject or "(no subject)")
        print("-------------------")
        last_msg = None

        for message in discussion.messages:
            if message.replying_to != last_msg and message.replying_to:
                print(f"  (replying to {message.replying_to.author or 'Me'}: {message.replying_to.content[:20]})")

            print(f"\x1b[1m{message.author or "Me"}\x1b[m\n{message.content}")
            print()

            last_msg = message

def staff():
    [client, settings] = create_client()
    teachers = client.get_teaching_staff()
    for teacher in teachers:
        teacher.name = teacher.name.replace('M. ', '').replace('Mme ', '')
        try:
            teacher.name = getAlias("teacher", teacher.name, settings)
        except KeyError:
            None
        print(f"{teacher.name:>{int(settings.preferences.columns/2)}}", end="  ")
        for subject in teacher.subjects:
            color = "#ffffff"
            s = getAlias("subject", subject.name, settings, getcolor=True)
            if type(s) == dict:
                color = s["color"]
                subject = s["alias"]
            else:
                subject = getAlias("subject", subject.name, settings)
            color = list(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
            color = f'\x1b[38;2;{color[0]};{color[1]};{color[2]}m'
            print(f"{color}{subject}\x1b[0m  ", end="")
        print()

def logout():
    for path in (CREDENTIALS_FILE, UUID_FILE):
        if path.exists():
            path.unlink()

    print("Credentials removed.")

def main():
    parser = argparse.ArgumentParser(
        prog='pronote',
        description="PRONOTE CLI using pronotepy."
    )

    sub = parser.add_subparsers(
        dest="command",
        required=True,
    )

    sub.add_parser(
        "login",
        help="Set up credentials using a PRONOTE QR code.",
    )

    infos_parser = sub.add_parser(
        "informations",
        help="Show all informations messages.",
    )

    infos_parser.add_argument("-i", "--id", help="Read an information from its ID")

    sub.add_parser(
        "homeworks",
        help="Show homeworks for the next 7 days.",
    )

    grades_parser = sub.add_parser(
        "grades",
        help="Show all grades of the year.",
    )
    grades_parser.add_argument('-s', '--sort-by', choices=["latest", "oldest", "subject"])
    grades_parser.add_argument('--subject')

    sub.add_parser(
        "averages",
        help="Show all averages of the year.",
    )

    timetable_parser = sub.add_parser(
        "timetable",
        help="Show timetable, use with --day to change the day.",
    )
    timetable_parser.add_argument('-d', '--day', help="execute for a specific day")

    pdf_parser = sub.add_parser(
        "pdf",
        help="Generate timetable as PDF and download to export directory"
    )
    pdf_parser.add_argument('-d', '--day', help="the day for which to create the timetable, the whole week is always generated")
    pdf_parser.add_argument('-p', '--portrait', help="switches the timetable to portrait mode", action='store_true')
    pdf_parser.add_argument('--font-size', help="preferred font size")
    pdf_parser.add_argument('--font-size-min', help="minimum font size")

    settings_parser = sub.add_parser("set", help="Change a display setting")
    settings_parser.add_argument("setting", choices=["subject", "teacher", "room"])
    settings_parser.add_argument("item")
    settings_parser.add_argument("key", choices=["color", "alias"], help="color in hex")
    settings_parser.add_argument("value")

    sub.add_parser(
        "staff",
        help="Display your teaching staff.",
    )

    discuss_parser = sub.add_parser(
        "discussions",
        help="Show all discussions.",
    )
    discuss_parser.add_argument("-r", "--only-unread", help="Show only unread discussions", required=False, action='store_true')

    sub.add_parser(
        "dev",
        help="You shouldn't run this command.",
    )

    sub.add_parser(
        "logout",
        help="Delete saved PRONOTE credentials.",
    )

    args = parser.parse_args()

    try:
        if args.command == "login":
            login_from_qr()

        elif args.command == "homeworks":
            homeworks()

        elif args.command == "grades":
            grades(args.sort_by)

        elif args.command == "averages":
            averages()

        elif args.command == "informations":
            informations(args.id)

        elif args.command == "timetable":
            if args.day:
                date = datetime.date.fromisoformat(args.day)
            else:
                date = None
            timetable(date)
        
        elif args.command == "pdf":
            if args.day:
                date = datetime.date.fromisoformat(args.day)
            else:
                date = None

            font = (8, 3)
            if args.font_size:
                fs = args.font_size
                if args.font_size_min:
                    fsm = args.font_size_min
                else:
                    fsm = fs
                font=(fs, fsm)
            elif args.font_size_min:
                fs = fsm = args.font_size_min
                font=(fs, fsm)
            export_timetable(day=date, portrait=args.portrait, font_size=font)
        
        elif args.command == "set":
            if args.setting == "teacher":
                if args.key == "color":
                    print("\x1b[31mNO COLOR SETTING FOR TEACHERS\x1b[m")
                    raise SystemExit(2)
                setting = "teachers"
            elif args.setting == "room":
                if args.key == "color":
                    print("\x1b[31mNO COLOR SETTING FOR ROOMS\x1b[m")
                    raise SystemExit(2)
                setting = "classrooms"
            elif args.setting == "subject":
                setting = "subjects"
            change_setting(setting, args.item, args.key, args.value)

        elif args.command == "staff":
            staff()

        elif args.command == "discussions":
            discussions(args.only_unread)

        elif args.command == "dev":
            dev(args)

        elif args.command == "logout":
            logout()

    except KeyboardInterrupt:
        print()
        raise SystemExit(130)

if __name__ == "__main__":
    main()