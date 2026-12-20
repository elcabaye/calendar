import csv
import datetime
from astral import LocationInfo
from astral.geocoder import database, lookup
from astral.sun import sun
from pyluach import dates
from zoneinfo import ZoneInfo


def get_sunset(date_obj, city, offset_minutes=0):
    s = sun(city.observer, date=date_obj, tzinfo=ZoneInfo(city.timezone))
    adjusted = s["sunset"] + datetime.timedelta(minutes=offset_minutes)
    return adjusted.strftime("%-I:%M%p")


def get_sunset_dt(date_obj, city, offset_minutes=0):
    s = sun(city.observer, date=date_obj, tzinfo=ZoneInfo(city.timezone))
    return s["sunset"] + datetime.timedelta(minutes=offset_minutes)


def ordinal(n):
    if 11 <= (n % 100) <= 13:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def load_csv_events(filepath):
    recurring, specific = {}, {}
    if not filepath.exists():
        return recurring, specific
    with open(filepath, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            y_str = row["year"].strip().upper()
            m, d = int(row["month"].strip()), int(row["day"].strip())
            cat = row.get("category", "personal").strip().lower()
            label = row["label"].strip()
            if y_str in ("", "YYYY"):
                recurring.setdefault((m, d), []).append((cat, label))
            else:
                specific.setdefault((int(y_str), m, d), []).append((cat, label))
    return recurring, specific


def get_omer_start_gregorian(heb_year):
    ub_day1 = dates.HebrewDate(heb_year, 1, 15).to_pydate()
    days_until_sat = (5 - ub_day1.weekday()) % 7
    sabbath_during_ub = ub_day1 + datetime.timedelta(days=days_until_sat)
    return sabbath_during_ub + datetime.timedelta(days=1)


def get_omer_info(g_date, heb_year):
    omer_day1 = get_omer_start_gregorian(heb_year)
    delta_days = (g_date - omer_day1).days
    if 0 <= delta_days < 50:
        omer_num = delta_days + 1
        if omer_num == 50:
            return 50, None
        if omer_num % 7 == 0:
            return omer_num, f"Omer Day {omer_num} (Week {omer_num // 7} ends)"
        return omer_num, f"Omer Day {omer_num}"
    return None, None


def get_english_feast_info(g_date, h_date):
    m, d = h_date.month, h_date.day

    if m == 1:
        if d == 14:
            return ("Passover", False, "Feast of Flat Bread starts", None)
        if d == 15:
            return ("Flat Bread day 1", True, None, "Feast day 1 ends")
        if 16 <= d <= 19:
            return (f"Flat Bread day {d - 14}", False, None, None)
        if d == 20:
            return ("Flat Bread day 6", False, "Feast day 7 starts", None)
        if d == 21:
            return ("Flat Bread day 7", True, None, "Feast day 7 ends")

    omer_num, _ = get_omer_info(g_date, h_date.year)
    if omer_num == 50:
        return ("Feast of Weeks", True, None, "Feast of Weeks ends")

    if m == 7:
        if d == 1:
            return ("Trumpets", True, None, "Trumpets ends")
        if d == 10:
            return ("Atonement (FAST)", True, None, "Atonement ends")
        if d == 15:
            return ("Tents day 1", True, None, "Tents day 1 ends")
        if 16 <= d <= 20:
            return (f"Tents day {d - 14}", False, None, None)
        if d == 21:
            return ("Tents day 7", False, "Tents day 8 starts", None)
        if d == 22:
            return ("Tents day 8", True, None, "Tents day 8 ends")

    return (None, False, None, None)


def build_day_record(
    curr,
    recurring_ev,
    specific_ev,
    city,
    include_omer=False,
    start_offset=0,
    end_offset=0,
):
    tomorrow = curr + datetime.timedelta(days=1)
    h_date = dates.GregorianDate.from_pydate(curr).to_heb()
    tom_h = dates.GregorianDate.from_pydate(tomorrow).to_heb()

    start_str = get_sunset(curr, city, offset_minutes=start_offset)
    end_str = get_sunset(curr, city, offset_minutes=end_offset)

    bold_lines = []
    regular_lines = []
    bottom_lines = []

    heb_ord_str = f"{ordinal(h_date.day)} of {ordinal(h_date.month)} month"
    greg_str = f"{curr.strftime('%b')} {curr.day}"
    header_line = f"{heb_ord_str} / {greg_str}"
    if h_date.day == 1:
        header_line += " (New Moon)"

    feast_name, is_high_sab, start_today_lbl, end_today_lbl = get_english_feast_info(curr, h_date)
    tom_feast, _, _, _ = get_english_feast_info(tomorrow, tom_h)

    if feast_name:
        if is_high_sab:
            bold_lines.append(f"{feast_name} - NO WORK")
        else:
            bold_lines.append(feast_name)

    todays_csv = recurring_ev.get((curr.month, curr.day), []) + specific_ev.get((curr.year, curr.month, curr.day), [])
    for cat, label in todays_csv:
        if cat == "office":
            clean_lbl = label.replace("Office Closed - ", "").replace("OFFICE CLOSED - ", "")
            bold_lines.append(f"OFFICE CLOSED - {clean_lbl}")
        else:
            bold_lines.append(label)

    if include_omer:
        _, omer_label = get_omer_info(curr, h_date.year)
        if omer_label:
            regular_lines.append(omer_label)

    is_fri = (curr.weekday() == 4)
    is_sat = (curr.weekday() == 5)

    eve_start_name = None
    if start_today_lbl:
        eve_start_name = start_today_lbl.replace(" starts", "")
    elif (tom_feast and tom_h.day in (1, 10, 15, 22)) or (tom_feast == "Feast of Weeks"):
        eve_start_name = tom_feast

    if is_fri and eve_start_name:
        bottom_lines.append((True, f"{start_str} Sabbath and {eve_start_name} start"))
    elif is_fri:
        bottom_lines.append((False, f"{start_str} Sabbath starts"))
    elif eve_start_name:
        bottom_lines.append((True, f"{start_str} {eve_start_name} starts"))

    if is_sat and end_today_lbl:
        feast_short = end_today_lbl.replace(" ends", "")
        bottom_lines.append((True, f"{end_str} Sabbath and {feast_short} end"))
    elif is_sat:
        bottom_lines.append((False, f"{end_str} Sabbath ends"))
    elif end_today_lbl:
        bottom_lines.append((True, f"{end_str} {end_today_lbl}"))

    return {
        "date_obj": curr,
        "header_line": header_line,
        "bold_lines": bold_lines,
        "regular_lines": regular_lines,
        "bottom_lines": bottom_lines,
    }
