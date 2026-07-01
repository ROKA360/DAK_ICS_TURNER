from __future__ import annotations

from datetime import date, timedelta, datetime
from pathlib import Path
import calendar
import hashlib

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ICS_PATH = DOCS / "us_holidays_national_days.ics"
INDEX_PATH = DOCS / "index.html"


def nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    d = date(year, month, 1)
    days = (weekday - d.weekday()) % 7
    return d + timedelta(days=days + 7 * (n - 1))


def last_weekday(year: int, month: int, weekday: int) -> date:
    last_day = calendar.monthrange(year, month)[1]
    d = date(year, month, last_day)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def easter(year: int) -> date:
    # Anonymous Gregorian algorithm
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def observed_fixed(year: int, month: int, day: int) -> date:
    d = date(year, month, day)
    if d.weekday() == 5:  # Saturday
        return d - timedelta(days=1)
    if d.weekday() == 6:  # Sunday
        return d + timedelta(days=1)
    return d


def add(events: list[tuple[date, str]], d: date, name: str) -> None:
    events.append((d, name))


def year_events(year: int) -> list[tuple[date, str]]:
    events: list[tuple[date, str]] = []

    # U.S. federal holidays, observed dates where applicable.
    add(events, observed_fixed(year, 1, 1), "New Year's Day")
    add(events, nth_weekday(year, 1, 0, 3), "Martin Luther King Jr. Day")
    add(events, nth_weekday(year, 2, 0, 3), "Presidents' Day")
    add(events, last_weekday(year, 5, 0), "Memorial Day")
    add(events, observed_fixed(year, 6, 19), "Juneteenth National Independence Day")
    add(events, observed_fixed(year, 7, 4), "Independence Day")
    add(events, nth_weekday(year, 9, 0, 1), "Labor Day")
    add(events, nth_weekday(year, 10, 0, 2), "Columbus Day / Indigenous Peoples' Day")
    add(events, observed_fixed(year, 11, 11), "Veterans Day")
    add(events, nth_weekday(year, 11, 3, 4), "Thanksgiving Day")
    add(events, observed_fixed(year, 12, 25), "Christmas Day")

    # Widely recognized U.S. observances and national days.
    fixed = [
        (1, 4, "National Trivia Day"),
        (1, 9, "National Law Enforcement Appreciation Day"),
        (1, 15, "National Hat Day"),
        (1, 19, "National Popcorn Day"),
        (1, 24, "National Compliment Day"),
        (2, 2, "Groundhog Day"),
        (2, 9, "National Pizza Day"),
        (2, 14, "Valentine's Day"),
        (2, 17, "Random Acts of Kindness Day"),
        (2, 20, "National Love Your Pet Day"),
        (3, 2, "Read Across America Day"),
        (3, 8, "International Women's Day"),
        (3, 14, "Pi Day"),
        (3, 17, "St. Patrick's Day"),
        (3, 20, "International Day of Happiness"),
        (4, 1, "April Fools' Day"),
        (4, 7, "World Health Day"),
        (4, 10, "National Siblings Day"),
        (4, 22, "Earth Day"),
        (4, 23, "World Book Day"),
        (5, 4, "Star Wars Day"),
        (5, 5, "Cinco de Mayo"),
        (5, 6, "National Nurses Day"),
        (5, 15, "National Chocolate Chip Day"),
        (6, 1, "Global Day of Parents"),
        (6, 14, "Flag Day"),
        (6, 21, "National Selfie Day"),
        (7, 7, "World Chocolate Day"),
        (7, 17, "World Emoji Day"),
        (7, 24, "National Tequila Day"),
        (7, 30, "International Day of Friendship"),
        (8, 8, "International Cat Day"),
        (8, 9, "National Book Lovers Day"),
        (8, 10, "National S'mores Day"),
        (8, 26, "National Dog Day"),
        (9, 11, "Patriot Day"),
        (9, 21, "International Day of Peace"),
        (9, 29, "National Coffee Day"),
        (10, 1, "International Coffee Day"),
        (10, 4, "World Animal Day"),
        (10, 10, "World Mental Health Day"),
        (10, 31, "Halloween"),
        (11, 13, "World Kindness Day"),
        (11, 15, "America Recycles Day"),
        (12, 7, "National Pearl Harbor Remembrance Day"),
        (12, 21, "Winter Solstice"),
        (12, 31, "New Year's Eve"),
    ]
    for m, d, name in fixed:
        add(events, date(year, m, d), name)

    # Floating observances.
    add(events, easter(year) - timedelta(days=2), "Good Friday")
    add(events, easter(year), "Easter Sunday")
    add(events, nth_weekday(year, 3, 6, 2), "Daylight Saving Time Begins")
    add(events, nth_weekday(year, 5, 6, 2), "Mother's Day")
    add(events, nth_weekday(year, 6, 6, 3), "Father's Day")
    add(events, nth_weekday(year, 6, 4, 1), "National Donut Day")
    add(events, nth_weekday(year, 9, 0, 2), "National Boss/Employee Exchange Day")
    add(events, nth_weekday(year, 10, 1, 1), "National Night Out")
    add(events, last_weekday(year, 10, 5), "National Make a Difference Day")
    add(events, nth_weekday(year, 11, 6, 1), "Daylight Saving Time Ends")
    add(events, nth_weekday(year, 11, 5, 4), "Small Business Saturday")
    add(events, nth_weekday(year, 11, 0, 4) + timedelta(days=1), "Black Friday")
    add(events, nth_weekday(year, 11, 0, 4) + timedelta(days=4), "Cyber Monday")

    return events


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line: str) -> str:
    if len(line) <= 73:
        return line
    out = []
    while len(line) > 73:
        out.append(line[:73])
        line = " " + line[73:]
    out.append(line)
    return "\r\n".join(out)


def build_calendar() -> str:
    today = date.today()
    years = range(today.year, today.year + 11)
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Turner Calendar Feed//US Holidays National Days//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:US Holidays + National Days",
        "X-WR-CALDESC:U.S. holidays and popular national days for DAKboard and calendar subscriptions.",
    ]
    seen = set()
    for y in years:
        for d, name in sorted(year_events(y)):
            key = (d, name)
            if key in seen:
                continue
            seen.add(key)
            uid_base = f"{d.isoformat()}-{name}"
            uid = hashlib.sha1(uid_base.encode()).hexdigest()[:16] + "@us-holidays-national-days"
            lines.extend([
                "BEGIN:VEVENT",
                f"UID:{uid}",
                f"DTSTAMP:{stamp}",
                f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
                f"DTEND;VALUE=DATE:{(d + timedelta(days=1)).strftime('%Y%m%d')}",
                fold(f"SUMMARY:{esc(name)}"),
                "TRANSP:TRANSPARENT",
                "END:VEVENT",
            ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    ICS_PATH.write_text(build_calendar(), encoding="utf-8", newline="")
    INDEX_PATH.write_text(
        """<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <title>US Holidays + National Days iCal Feed</title>
</head>
<body>
  <h1>US Holidays + National Days iCal Feed</h1>
  <p>Use this iCal feed URL in DAKboard, Google Calendar, Outlook, or Apple Calendar:</p>
  <p><a href=\"us_holidays_national_days.ics\">us_holidays_national_days.ics</a></p>
</body>
</html>
""",
        encoding="utf-8",
    )
    print(f"Wrote {ICS_PATH}")


if __name__ == "__main__":
    main()
