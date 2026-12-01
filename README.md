# gerber-peek

<p align="center"><img src="assets/banner.svg" alt="gerber-peek animated banner" width="100%"></p>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success)](#)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A lightweight, offline overview of RS-274X Gerber artwork. It helps inspect exported PCB layers and catch empty or suspicious files before fabrication.

## Features
- Detects declared coordinate format and metric/inch units.
- Counts aperture definitions and D01/D02/D03 operations.
- Extracts explicit or format-defined coordinates for approximate bounds.
- Reports missing format/unit declarations and malformed commands.

## Run
Requires Python 3.9 or newer. No package installation is needed.

```bash
python3 main.py top-copper.gbr
python3 main.py top-copper.gbr --json
python3 main.py --self-test
```

## Scope
This is a preflight summary, not a Gerber renderer or CAM verification system. It does not evaluate aperture macros or perform copper-clearance checks.

## Project layout
```text
gerber-peek/
├── main.py
├── assets/banner.svg
├── LICENSE
└── .github/workflows/test.yml
```

## Contributing
Run the self-test before opening a pull request. Keep unsupported syntax explicit and report malformed input with actionable errors.

More tools and notes: [error404dt.ir](https://error404dt.ir).
