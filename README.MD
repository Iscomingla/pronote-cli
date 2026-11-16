# Pronote CLI
unofficial pronote client using [pronotepy library](https://github.com/bain3/pronotepy) to acces student accounts data.
This project is not affiliated with Index-Education or PRONOTE in any way.

> [!CAUTION]
> DATA ABOUT PEDAGOGICAL OUTINGS MAY BE UNCOMPLETE, THIS IS NOT A BUG: DATA ISN'T PRESENT AT ALL IN PRONOTE API

## Features
### timetable display
![timetable screenshot](./doc/timetable.png)

### homeworks display
![homeworks screenshot](./doc/homeworks.png)

### grades list
![grades screenshot](./doc/grades.png)

### averages display
![averages screenchot](./doc/averages.png)

### teaching staff list
![staff screenshot](./doc/staff.png)

### Customisation
![display settings screenshot](./doc/display_settings.png)

## Installation
clone from git
```bash
git clone git@github.com:Iscomingla/pronote-cli.git
```

### Docker
build docker image:
```bash
make build
```

create program directories:
```bash
mkdir -p config export
```

login in your pronote account:
```bash
make cmd="login"
```

### pip
download pronotepy dependency:
```bash
pip install pronotepy
```

## Use
### Docker
```bash
make cmd="-h"
```

### Python
```bash
python ./src/main.py -h
```