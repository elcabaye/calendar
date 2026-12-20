import datetime
from zoneinfo import ZoneInfo
from pyluach import dates
from hebrew_data import (
    ordinal,
    get_sunset_dt,
    get_english_feast_info,
    get_omer_info,
)

def _fmt_utc(dt_obj):
    return dt_obj.astimezone(ZoneInfo("UTC")).strftime("%Y%m%dT%H%M%SZ")

def _escape_ics(text):
    return (
        text.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )

def export_ics_calendar(
    year,
    recurring_ev,
    specific_ev,
    city,
    include_omer=False,
    start_offset=0,
    end_offset=0,
    filename=None,
):
    if filename is None:
        filename = f"Hebrew_Calendar_{year}.ics"

    now_utc = _fmt_utc(datetime.datetime.now(datetime.timezone.utc))
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Custom Hebrew Calendar Generator//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]

    def add_timed_event(uid_suffix, summary, start_dt, end_dt, description=""):
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{year}-{uid_suffix}@hebrew-calendar.local",
            f"DTSTAMP:{now_utc}",
            f"DTSTART:{_fmt_utc(start_dt)}",
            f"DTEND:{_fmt_utc(end_dt)}",
            f"SUMMARY:{_escape_ics(summary)}",
        ])
        if description:
            lines.append(f"DESCRIPTION:{_escape_ics(description)}")
        lines.append("END:VEVENT")

    def add_all_day_event(uid_suffix, summary, date_obj, description=""):
        next_day = date_obj + datetime.timedelta(days=1)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{year}-{uid_suffix}@hebrew-calendar.local",
            f"DTSTAMP:{now_utc}",
            f"DTSTART;VALUE=DATE:{date_obj.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{next_day.strftime('%Y%m%d')}",
            f"SUMMARY:{_escape_ics(summary)}",
        ])
        if description:
            lines.append(f"DESCRIPTION:{_escape_ics(description)}")
        lines.append("END:VEVENT")

    curr = datetime.date(year, 1, 1)
    end_d = datetime.date(year, 12, 31)

    while curr <= end_d:
        prev_day = curr - datetime.timedelta(days=1)
        h_date = dates.GregorianDate.from_pydate(curr).to_heb()
        heb_ord = f"{ordinal(h_date.day)} of {ordinal(h_date.month)} month"
        date_tag = curr.strftime("%Y%m%d")

        # 1. Weekly Sabbath (Friday evening -> Saturday evening)
        if curr.weekday() == 5:
            sab_start = get_sunset_dt(prev_day, city, offset_minutes=start_offset)
            sab_end = get_sunset_dt(curr, city, offset_minutes=end_offset)
            add_timed_event(
                f"sabbath-{date_tag}",
                f"Sabbath ({heb_ord})",
                sab_start,
                sab_end,
                f"Weekly Sabbath - {heb_ord}",
            )

        # 2. Biblical Feasts (Prior evening -> Current evening)
        feast_name, is_high_sab, _, _ = get_english_feast_info(curr, h_date)
        if feast_name:
            f_start = get_sunset_dt(prev_day, city, offset_minutes=start_offset)
            f_end = get_sunset_dt(curr, city, offset_minutes=end_offset)
            title = f"{feast_name} - NO WORK" if is_high_sab else feast_name
            add_timed_event(
                f"feast-{date_tag}",
                title,
                f_start,
                f_end,
                f"{title} ({heb_ord})",
            )

        # 3. New Moon (Rosh Chodesh)
        if h_date.day == 1:
            add_all_day_event(
                f"newmoon-{date_tag}",
                f"New Moon ({heb_ord})",
                curr,
            )

        # 4. CSV Office Closures & Personal Events
        todays_csv = recurring_ev.get((curr.month, curr.day), []) + specific_ev.get((curr.year, curr.month, curr.day), [])
        for idx, (cat, label) in enumerate(todays_csv):
            if cat == "office":
                clean_lbl = label.replace("Office Closed - ", "").replace("OFFICE CLOSED - ", "")
                summary = f"OFFICE CLOSED - {clean_lbl}"
            else:
                summary = label
            add_all_day_event(f"csv-{date_tag}-{idx}", summary, curr)

        # 5. Optional Omer Count
        if include_omer:
            _, omer_label = get_omer_info(curr, h_date.year)
            if omer_label:
                add_all_day_event(f"omer-{date_tag}", omer_label, curr)

        curr += datetime.timedelta(days=1)

    lines.append("END:VCALENDAR")
    with open(filename, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\r\n".join(lines) + "\r\n")
    print(f"Saved {filename}")
