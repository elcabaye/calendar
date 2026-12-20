import calendar
import xml.etree.ElementTree as ET


def build_mini_month_el(parent, year, month):
    cal = calendar.Calendar(firstweekday=6)
    table = ET.SubElement(parent, "table", {"class": "mini-cal"})
    cap = ET.SubElement(table, "caption")
    cap.text = f"{calendar.month_name[month].upper()} {year}"

    hrow = ET.SubElement(table, "tr")
    for ch in ["S", "M", "T", "W", "T", "F", "S"]:
        th = ET.SubElement(hrow, "th")
        th.text = ch

    for week in cal.monthdayscalendar(year, month):
        tr = ET.SubElement(table, "tr")
        for d in week:
            td = ET.SubElement(tr, "td")
            td.text = str(d) if d != 0 else ""


def export_html_grid(year, day_map, filename=None):
    if filename is None:
        filename = f"Hebrew_Calendar_{year}.html"

    cal = calendar.Calendar(firstweekday=6)
    days_header = ["SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SABBATH"]

    html_root = ET.Element("html")
    head = ET.SubElement(html_root, "head")
    ET.SubElement(head, "meta", {"charset": "utf-8"})
    title = ET.SubElement(head, "title")
    title.text = f"Calendar {year}"
    ET.SubElement(head, "link", {"rel": "stylesheet", "href": "calendar.css"})

    body = ET.SubElement(html_root, "body")

    for month in range(1, 13):
        prev_y, prev_m = (year - 1, 12) if month == 1 else (year, month - 1)
        next_y, next_m = (year + 1, 1) if month == 12 else (year, month + 1)

        page_div = ET.SubElement(body, "div", {"class": "month-page"})
        header_bar = ET.SubElement(page_div, "div", {"class": "header-bar"})

        prev_wrap = ET.SubElement(header_bar, "div", {"class": "mini-wrap"})
        build_mini_month_el(prev_wrap, prev_y, prev_m)

        main_title = ET.SubElement(header_bar, "div", {"class": "main-title"})
        main_title.text = f"{calendar.month_name[month].upper()} {year}"

        next_wrap = ET.SubElement(header_bar, "div", {"class": "mini-wrap"})
        build_mini_month_el(next_wrap, next_y, next_m)

        grid_table = ET.SubElement(page_div, "table", {"class": "cal-grid"})
        thead = ET.SubElement(grid_table, "thead")
        hrow = ET.SubElement(thead, "tr")
        for day_n in days_header:
            th = ET.SubElement(hrow, "th")
            th.text = day_n

        tbody = ET.SubElement(grid_table, "tbody")
        for week in cal.monthdatescalendar(year, month):
            tr = ET.SubElement(tbody, "tr")
            for d in week:
                td_attrs = {"class": "other-month"} if d.month != month else {}
                td = ET.SubElement(tr, "td", td_attrs)
                cell_wrap = ET.SubElement(td, "div", {"class": "cell-wrap"})

                cell_top = ET.SubElement(cell_wrap, "div", {"class": "cell-top"})
                cell_bot = ET.SubElement(cell_wrap, "div", {"class": "cell-bot"})

                rec = day_map.get(d)
                hdr_div = ET.SubElement(cell_top, "div", {"class": "cell-header"})
                if rec:
                    hdr_div.text = rec["header_line"]
                    for line in rec["bold_lines"]:
                        b_div = ET.SubElement(cell_top, "div", {"class": "bold-line"})
                        b_div.text = line
                    for line in rec["regular_lines"]:
                        r_div = ET.SubElement(cell_top, "div", {"class": "reg-line"})
                        r_div.text = line
                    for is_bold, line in rec["bottom_lines"]:
                        cls_name = "bold-line" if is_bold else "reg-line"
                        bot_div = ET.SubElement(cell_bot, "div", {"class": cls_name})
                        bot_div.text = line
                else:
                    hdr_div.text = f"{d.strftime('%b')} {d.day}"

    html_str = ET.tostring(html_root, encoding="unicode", method="html")
    with open(filename, "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html>\n" + html_str)
    print(f"Saved {filename}")
