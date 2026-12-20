#!/usr/bin/env python3
import argparse
import datetime
from pathlib import Path
from location_utils import resolve_location
from hebrew_data import load_csv_events, build_day_record
from excel_export import export_excel_grid
from html_export import export_html_grid
from ics_export import export_ics_calendar

EVENTS_CSV_PATH = Path(__file__).parent / "events.csv"

def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate a 12-month Hebrew/Biblical & custom calendar (HTML, Excel, and ICS)."
    )
    parser.add_argument(
        "year",
        type=int,
        nargs="?",
        default=datetime.date.today().year + 1,
        help="Gregorian year to generate (default: next year)",
    )
    parser.add_argument(
        "--city",
        type=str,
        default=None,
        help="City name to look up coordinates & timezone (e.g., 'New York, NY')",
    )
    parser.add_argument(
        "--lat",
        type=float,
        default=None,
        help="Latitude in decimal degrees (required if --city is not set)",
    )
    parser.add_argument(
        "--lon",
        type=float,
        default=None,
        help="Longitude in decimal degrees (required if --city is not set)",
    )
    parser.add_argument(
        "--tz",
        type=str,
        default=None,
        help="IANA timezone override (auto-detected if omitted)",
    )
    parser.add_argument(
        "--omer",
        action="store_true",
        help="Include daily Omer count labels (excluded by default)",
    )
    parser.add_argument(
        "--start-offset",
        type=int,
        default=0,
        help="Minutes offset from sunset for Sabbath/Holy Day start (default: 0)",
    )
    parser.add_argument(
        "--end-offset",
        type=int,
        default=0,
        help="Minutes offset from sunset for Sabbath/Holy Day end (default: 0)",
    )
    parser.add_argument(
        "--events-csv",
        type=Path,
        default=EVENTS_CSV_PATH,
        help="Path to custom events CSV file (default: ./events.csv)",
    )
    parser.add_argument(
        "--excel-out",
        type=str,
        default=None,
        help="Custom output .xlsx filename",
    )
    parser.add_argument(
        "--html-out",
        type=str,
        default=None,
        help="Custom output .html filename",
    )
    parser.add_argument(
        "--ics-out",
        type=str,
        default=None,
        help="Custom output .ics filename",
    )
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    try:
        city = resolve_location(city_name=args.city, lat=args.lat, lon=args.lon, tz=args.tz)
    except ValueError as err:
        raise SystemExit(f"Error: {err}") from err

    print(f"Using location: {city.name} ({city.latitude:.4f}, {city.longitude:.4f}) [{city.timezone}]")

    rec_ev, spec_ev = load_csv_events(args.events_csv)
    start_d = datetime.date(args.year - 1, 12, 20)
    end_d = datetime.date(args.year + 1, 1, 10)

    day_records = {}
    curr = start_d
    while curr <= end_d:
        day_records[curr] = build_day_record(
            curr,
            rec_ev,
            spec_ev,
            city=city,
            include_omer=args.omer,
            start_offset=args.start_offset,
            end_offset=args.end_offset,
        )
        curr += datetime.timedelta(days=1)

    export_excel_grid(args.year, day_records, filename=args.excel_out)
    export_html_grid(args.year, day_records, filename=args.html_out)
    export_ics_calendar(
        args.year,
        rec_ev,
        spec_ev,
        city=city,
        include_omer=args.omer,
        start_offset=args.start_offset,
        end_offset=args.end_offset,
        filename=args.ics_out,
    )
