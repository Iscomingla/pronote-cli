# PRONOTE CLI

Unofficial PRONOTE client for student accounts using [Pronotepy](https://github.com/bain3/pronotepy).
This project is not affiliated with Index-Education or PRONOTE in any way.

> [!CAUTION]
> Some data may be incomplete; this is not a bug: data isn't present at all in PRONOTEpy

- [PRONOTE CLI](#PRONOTE-cli)
	- [Roadmap](#roadmap)
		- [Timetable](#timetable)
		- [Homework](#homework)
		- [Grades](#grades)
		- [Averages](#averages)
		- [Informations](#informations)
		- [Discussions](#discussions)
		- [Teaching staff](#teaching-staff)
	- [Usage](#usage)
		- [pip](#pip)
		- [Docker](#docker)
	- [Contributing](#contributing)
		- [Contributors](#contributors)
	- [License](#license)

## Roadmap
- [**Timetable**](#timetable) [100%]
- [**Homework**](#homework) [100%]
- [**Grades**](#grades) [100%]
- [**Averages**](#averages) [100%]
- [**Informations**](#informations) [100%]
- [**Discussions**](#discussions) [75%]
- [**Teaching staff**](#teaching-staff) [100%]

### Timetable
![Screenshot of timetable display](./doc/timetable.png)

- [x] cancelled lessons
- [x] pedagogical outings
- [x] subjects colors and aliases
- [x] teachers and rooms aliases
- [x] export to PDF

### Homework
![Screenshot of homework display](./doc/homework.png)

- [x] done/to do label
- [x] pedagogical outings (may be incomplete/truncated, nothing can be done with PRONOTEpy to fix it)
- [x] subjects colors (from timetable cache, random if not saved)

### Grades
![Screenshot of grades display](./doc/grades.png)

- [x] sorting (`latest`, `oldest` or `subject`)
- [x] subjects colors (from timetable cache, random if not saved)
- [x] coefficients
- [x] out of 20 conversion

### Averages
![Screenshot of averages display](./doc/averages.png)

- [x] periods
- [x] subjects colors (from timetable cache, random if not saved)

### Informations
![Screenshot of informations display](./doc/informations.png)
![Screenshot of informations display (expanded)](./doc/informations_2.png)

- [x] link to joined files
- [x] expanding from ID

### Discussions
![Screenshot of discussions display](./doc/discussions.png)

- [x] display of all discussions with subject and messages
- [ ] overview without arguments and expanding from ID

### Teaching staff
![Screenshot of teaching staff display](./doc/staff.png)

- [x] teachers and subjects aliases
- [x] subjects colors (from timetable cache, random if not saved)


## Usage
```text
usage: python src/main.py [-h] {login,informations,homeworks,grades,averages,timetable,pdf,staff,discussions,logout} ...

positional arguments:
    login               Set up credentials using a PRONOTE QR code.
    informations        Display informations and polls.
    homeworks           Dislpay homework for the next 15 days.
    grades              Display all grades you got this year.
    averages            Display your averages of the year.
    timetable           Display your timetable.
    pdf                 Generate timetable as PDF in export directory.
    staff               Display your teaching staff.
    discussions         Display all your discussions.
    logout              Delete saved PRONOTE credentials.

options:
  -h, --help            show this help message and exit
```

create program directories:
```bash
mkdir -p config export
```
`config` is used to save credentials and custom overrides; mounted as `/config` in container. **DO NOT SHARE IT: it contains the full access to your PRONOTE account**

`export` is used for timetable exports as PDF; mounted as `/export` in container

You can get the QR code from PRONOTE web (desktop version only), then use a QR code scanner like [QRscanner](https://qrscanner.net) to extract its data.

### pip
download dependencies:
```bash
pip install --no-cache-dir PRONOTEpy
```

login:
```bash
python src/main.py login
```

### Docker
you need to have [`docker`](https://www.docker.com) and `make` installed

build docker image:
```bash
make build
```

login:
```bash
make cmd="login"
```

## Contributing
Feel free to [open an issue](https://github.com/Iscomingla/PRONOTE-cli/issues/new) or submit PRs.

### Contributors
Thanks to
- Iscomingla (owner/coder)
- Nilap38 (mobile tester)

and to all the people who contribute to this project.

## License
[MIT](LICENSE) © Iscomingla
