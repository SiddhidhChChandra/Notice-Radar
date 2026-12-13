"""Rule-based extractor: works offline, quotes the notice and never guesses a date."""
import re
from datetime import date

from .dates import find_dates, find_times
from .models import Category, Deadline, Notice

_DEADLINE = re.compile(
    r"\b(deadline|last date|due|by|before|till|until|latest by|closes?|closing|open|submi\w+|regist\w+|"
    r"apply|applications?|exam\w*|held|scheduled|conducted|interview|audition|test|pay\w*)\b", re.I)
_ISSUE_LINE = re.compile(r"^\s*(date[d]?\s*[:\-]|ref\b|notice no)", re.I)
_NEW_ITEM = re.compile(r"^\s*([•\-*–▪]|\(?\d{1,2}[.)]\s|(subject|date[d]?|ref|eligibility)\s*:)", re.I)
_CATEGORY = {
    Category.SCHOLARSHIPS: r"scholarship|fellowship|stipend for students|financial aid",
    Category.INTERNSHIPS: r"internship|placement|recruit(ment)? drive|company",
    Category.EXAMINATIONS: r"examination|mid[- ]?sem|end[- ]?sem|admit card|exam",
    Category.CLUBS: r"club|society|audition|core team",
    Category.EVENTS: r"workshop|seminar|hackathon|fest\b|webinar|competition",
    Category.ACADEMICS: r"assignment|project|course|registration|semester|faculty",
}


def segments(page: str) -> list[str]:
    """Rejoin wrapped PDF lines into sentences while keeping table rows and list items apart."""
    blocks: list[str] = []
    previous = ""
    for raw in page.splitlines():
        line = " ".join(raw.split())
        if not line:
            previous = ""
            continue
        dates = find_dates(line, date(2000, 1, 1))
        starts_new = (
            not previous
            or _NEW_ITEM.match(line)
            or previous.endswith((".", ":", ";", "?", "!"))
            or (dates and dates[0].start < 8 and len(previous) < 60)  # table row
            or (len(previous) < 60 and line[0].isupper())              # heading or letterhead
        )
        if starts_new:
            blocks.append(line)
        else:
            blocks[-1] += " " + line
        previous = line
    return [s.strip() for b in blocks
            for s in re.split(r"(?<=[.!?])(?<!\bNo\.)(?<!\bDr\.)\s+(?=[A-Z(\d])", b) if s.strip()]


def _title(pages: list[str], fallback: str) -> str:
    lines = [" ".join(x.split()) for x in pages[0].splitlines() if x.strip()]
    for line in lines:
        if line.lower().startswith("subject"):
            return line.split(":", 1)[-1].strip()[:200] or fallback
    skip = re.compile(r"university|institute|college|^notice$|sample|^(ref|date)|office of|department|school of", re.I)
    return next((x for x in lines if not skip.search(x) and len(x) > 8), fallback)[:200]


def _category(title: str, text: str) -> Category:
    scores = {c: len(re.findall(p, text, re.I)) + 5 * len(re.findall(p, title, re.I))
              for c, p in _CATEGORY.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else Category.ACADEMICS


def _label(sentence: str, start: int, end: int, title: str) -> str:
    """Short name for a deadline: the row text for tables, otherwise the notice title."""
    if start < 8 and len(sentence) < 120:
        rest = re.sub(r"\b\d{1,2}([:.]\d\d)?\s*[ap]\.?m\.?|\b\d{1,2}:\d\d|\b(mon|tues|wednes|thurs|fri|satur|sun)day\b",
                      "", sentence[end:], flags=re.I).strip(" -–|:,.()")
        if len(rest) > 3:
            return rest[:200]
    return title


def _matching(all_segments: list[str], pattern: str, limit: int = 5) -> list[str]:
    return [s for s in all_segments if re.search(pattern, s, re.I)][:limit]


def extract_notice(pages: list[str], filename: str, today: date) -> tuple[Notice, list[str]]:
    """Return the notice plus sentences that contain a date we did not treat as a deadline."""
    by_page = [segments(p) for p in pages]
    everything = [s for page in by_page for s in page]
    title = _title(pages, filename)

    # The notice's own issue date, if stated, is the better anchor for missing years.
    issued = next((d[0].value for s in everything
                   if _ISSUE_LINE.match(s) and (d := find_dates(s, today))), None)
    reference = issued or today

    deadlines: list[Deadline] = []
    skipped: list[str] = []
    for number, page in enumerate(by_page, start=1):
        for sentence in page:
            dates = find_dates(sentence, reference)
            if not dates:
                continue
            is_row = dates[0].start < 8 and len(sentence) < 120
            if _ISSUE_LINE.match(sentence) or not (is_row or _DEADLINE.search(sentence)):
                skipped.append(sentence)
                continue
            # "from A to B" and "extended from A to B": only B is the deadline.
            if len(dates) == 2 and re.search(r"\bfrom\b", sentence[:dates[0].start], re.I) \
                    and re.fullmatch(r"\s*(to|till|until|-|–)\s*", sentence[dates[0].end:dates[1].start], re.I):
                skipped.append(sentence)
                dates = dates[1:]
            times = find_times(sentence)
            for found in dates:
                deadlines.append(Deadline(
                    title=_label(sentence, found.start, found.end, title),
                    due_date=found.value,
                    # A time is only attached when there is no doubt which date it belongs to.
                    due_time=times[0] if len(times) == 1 and len(dates) == 1 else None,
                    source_sentence=sentence,
                    page=number,
                    year_inferred=found.year_inferred,
                ))

    text = "\n".join(pages)
    department = next((s for s in everything if len(s) < 90 and re.search(r"office of|department of|school of", s, re.I)), None)
    notice = Notice(
        title=title,
        category=_category(title, text),
        summary=" ".join([s for s in everything if len(s) > 60][:2]),
        eligibility=_matching(everything, r"eligib|only students|students of|open to|cgpa"),
        required_documents=_matching(everything, r"marksheet|certificate|resume|\bcv\b|id card|photograph|documents?\b|copy of"),
        actions=_matching(everything, r"\b(must|should|required to|are requested|submit|register|apply)\b"),
        department=department,
        deadlines=deadlines,
    )
    return notice, skipped
