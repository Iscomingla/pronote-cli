# Pronote CLI

unofficial pronote client for students accounts using [pronotepy](https://github.com/bain3/pronotepy).
This project is not affiliated with Index-Education or PRONOTE in any way.

> [!CAUTION]
> SOME DATA ABOUT PEDAGOGICAL OUTINGS MAY BE UNCOMPLETE, THIS IS NOT A BUG: DATA ISN'T PRESENT AT ALL IN PRONOTEPY

- [Pronote CLI](#pronote-cli)
	- [Roadmap](#roadmap)
		- [Timetable](#timetable)
		- [Homeworks](#homeworks)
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

## Roadmap
- [**Timetable**](#timetable) [100%]
- [**Homeworks**](#homeworks) [100%]
- [**Grades**](#grades) [100%]
- [**Averages**](#averages) [100%]
- [**Informations**](#informations) [90%]
- [**Discussions**](#discussions) [75%]
- [**Teaching staff**](#teaching-staff) [100%]

### Timetable
![Screenshot of timetable display](./doc/timetable.png)

- [x] cancelled lessons
- [x] pedagogical outings
- [x] subjects colors and aliases
- [x] teachers and rooms aliases
- [x] export to PDF

### Homeworks
![Screenshot of homeworks display](./doc/homeworks.png)

- [x] done/to do label
- [x] pedagogical outings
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
create program directories:
```bash
mkdir -p config export
```

### pip
download dependencies:
```bash
pip install --no-cache-dir pronotepy
```

login:
```bash
python ./src/main.py login
```

### Docker
build docker image:
```bash
make build
```

login:
```bash
make cmd="login"
```

## Contributing
Feel free to [open an issue](https://github.com/Iscomingla/pronote-cli/issues/new) or submit PRs.

### Contributors
Thanks to
- Iscomingla (owner/coder)
- Nilap38 (mobile tester)

and to all the people who contribute to this project.

## License
[MIT](LICENSE) © Iscomingla