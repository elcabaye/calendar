# Hebrew & Biblical Calendar Generator

A modular Python CLI tool that generates a 12-month wall calendar featuring weekly Sabbaths, single-day Mosaic/Biblical Holy Days, New Moons, optional Omer counting, sunset-to-sunset times, and custom office/personal events.

Outputs three formats simultaneously:
- **Printable 12-page Landscape HTML** (`Hebrew_Calendar_<YEAR>.html`)
- **Editable 12-tab Excel / Google Sheets Workbook** (`Hebrew_Calendar_<YEAR>.xlsx`)
- **Importable iCalendar File** (`Hebrew_Calendar_<YEAR>.ics`)

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Setup Custom Events

Copy `events.example.csv` to `events.csv` and add your office closures, birthdays, or anniversaries:

```bash
cp events.example.csv events.csv
```

- Leave `year` blank (or use `YYYY`) for recurring annual events.
- Use a 4-digit year (e.g., `2027`) for floating holidays.
- Set `category` to `office` to prepend `OFFICE CLOSED - ` in bold, or `personal` for standard bold labels.

## Usage

You must provide either `--city` or `--lat` and `--lon`:

```bash
# Specify a city name (resolves coordinates and timezone automatically)
./main.py 2027 --city "Chicago, IL"

# Specify custom coordinates (timezone is auto-detected, or pass --tz)
./main.py 2027 --lat 40.7128 --lon=-74.0060

# Add sunset buffers (in minutes) and include daily Omer counting
./main.py 2027 --city "New York, NY" --start-offset -5 --end-offset 5 --omer
```

## CLI Options

| Flag | Description | Default |
| :--- | :--- | :--- |
| `year` | Gregorian year to generate | Next year |
| `--city` | City name for automatic geocoding & timezone lookup | None |
| `--lat` / `--lon` | Latitude and longitude in decimal degrees | None |
| `--tz` | IANA timezone override | Auto-detected |
| `--omer` | Include daily Omer count labels | Excluded |
| `--start-offset` | Minutes offset from sunset for Sabbath/Holy Day start | `0` |
| `--end-offset` | Minutes offset from sunset for Sabbath/Holy Day end | `0` |
| `--events-csv` | Path to custom events CSV file | `./events.csv` |
| `--excel-out` | Custom `.xlsx` output path | `Hebrew_Calendar_<YEAR>.xlsx` |
| `--html-out` | Custom `.html` output path | `Hebrew_Calendar_<YEAR>.html` |
| `--ics-out` | Custom `.ics` output path | `Hebrew_Calendar_<YEAR>.ics` |

