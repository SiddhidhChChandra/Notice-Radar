"""Find dates and times written in a sentence. Numeric dates are read day-first (Indian usage)."""
import re
from dataclasses import dataclass
from datetime import date, time

_MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
_M = (r"(?P<month>jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|"
      r"sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?")
_D = r"(?P<day>0?[1-9]|[12]\d|3[01])"
_Y = r"(?P<year>20\d\d)"
_PATTERNS = [re.compile(p, re.I) for p in (
    rf"\b{_D}(?:st|nd|rd|th)?[\s-]+(?:of\s+)?{_M}(?:[\s,-]+{_Y}\b)?",
    rf"\b{_M}\s+{_D}(?:st|nd|rd|th)?\b(?:,?\s*{_Y}\b)?",
    rf"\b{_D}[./-](?P<month>0?[1-9]|1[0-2])[./-]{_Y}\b",
    rf"\b{_Y}-(?P<month>0[1-9]|1[0-2])-{_D}\b",
)]
_TIME = re.compile(
    r"\b(?:(?P<h>1[0-2]|0?[1-9])(?:[:.](?P<m>[0-5]\d))?\s*(?P<ap>[ap]\.?m\.?)(?![a-z])|"
    r"(?P<h24>[01]?\d|2[0-3]):(?P<m24>[0-5]\d))", re.I)


@dataclass(frozen=True)
class Found:
    value: date
    start: int
    end: int
    year_inferred: bool


def find_dates(text: str, reference: date) -> list[Found]:
    """`reference` supplies the year when the text has none; such results are flagged."""
    found: list[Found] = []
    for pattern in _PATTERNS:
        for match in pattern.finditer(text):
            if any(match.start() < f.end and f.start < match.end() for f in found):
                continue
            month = match["month"]
            if month == "may":  # lowercase "may" is usually the verb
                continue
            number = int(month) if month.isdigit() else _MONTHS.index(month[:3].lower()) + 1
            year = match.groupdict().get("year")
            try:
                value = date(int(year or reference.year), number, int(match["day"]))
                # "5 January" in a December notice means next January.
                if not year and (reference - value).days > 180:
                    value = value.replace(year=value.year + 1)
            except ValueError:
                continue  # impossible dates such as 30 February are never "fixed"
            found.append(Found(value, match.start(), match.end(), not year))
    return sorted(found, key=lambda f: f.start)


def find_times(text: str) -> list[time]:
    times = []
    for m in _TIME.finditer(text):
        if m["h"]:
            hour = int(m["h"]) % 12 + (12 if m["ap"].lower().startswith("p") else 0)
            times.append(time(hour, int(m["m"] or 0)))
        else:
            times.append(time(int(m["h24"]), int(m["m24"])))
    return times
