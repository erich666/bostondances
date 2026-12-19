"""Read exact dance dates from a group's own website, so the page can show its real
dates instead of working them out from the usual pattern ("2nd and 4th Fridays").

A session in data/<region>.py can name a source:

    "source": {"kind": "tribe", "site": "https://www.cds-boston.org", "category": 9,
               "name": "CDS Boston calendar",
               "link": "https://www.cds-boston.org/events/category/english-dance-programs/harvard-square/"}

kinds:
    tribe   WordPress sites using The Events Calendar; "category" is the category id
            (see <site>/wp-json/tribe/events/v1/categories), or "organizer" the organizer
            id (<site>/wp-json/tribe/events/v1/organizers?search=...).
    ics     an iCalendar feed (Google Calendar's public address, a site's .ics file);
            "match" is a regular expression the event's title must contain. Repeating
            events, skipped dates and changed dates are handled.
    page    a web page listing the dates as text; "parser" names one of the functions
            in PARSERS below, written for that page.

All kinds may give "skip": a regular expression for titles to leave out. Titles that
say the dance is cancelled ("CANCELLED", "NO Monday Contras", "CNXL") are always left
out. "name" and "link" are what the page shows as "All dates (<name>)".

fetch(source, today) returns [{"date": "2027-01-08", "start": "19:30", "end": "21:30",
"title": "..."}, ...] for dates from today on, or raises SourceError.
"""
import datetime as dt
import html
import json
import re
import urllib.parse
import urllib.request

UA = "bostondances/1.0 (+https://github.com/erich666/bostondances)"
AHEAD = 400                         # days of dates to read
CANCELLED = re.compile(r"cancel|postpone|\bcnxl\b|^\W*no\b|\bno dance\b", re.I)
DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


class SourceError(Exception):
    pass


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except OSError as e:
        raise SourceError(f"could not read {url}: {e}") from e


def fetch(src, today):
    kind = src.get("kind")
    if kind == "tribe":
        found = tribe(src, today)
    elif kind == "ics":
        found = ics(get(src["url"]), src["match"], today)
    elif kind == "page":
        found = PARSERS[src["parser"]](get(src["url"]), today)
    else:
        raise SourceError(f"unknown source kind {kind!r}")
    skip = re.compile(src["skip"], re.I) if src.get("skip") else None
    out = {}
    for e in found:
        if e["date"] < today.isoformat() or CANCELLED.search(e.get("title", "")):
            continue
        if skip and skip.search(e.get("title", "")):
            continue
        out.setdefault((e["date"], e["start"]), e)
    return [out[k] for k in sorted(out)]


# ---------- Boston time ----------

def _nth_sunday(year, month, n):
    d = dt.date(year, month, 1)
    d += dt.timedelta(days=(6 - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def boston(utc):
    """A UTC datetime as Boston local time (US daylight-time rules since 2007)."""
    y = utc.year
    start = dt.datetime.combine(_nth_sunday(y, 3, 2), dt.time(7))    # 2am EST = 7:00 UTC
    end = dt.datetime.combine(_nth_sunday(y, 11, 1), dt.time(6))     # 2am EDT = 6:00 UTC
    return utc + dt.timedelta(hours=-4 if start <= utc < end else -5)


# ---------- The Events Calendar (WordPress) ----------

def tribe(src, today):
    out, page = [], 1
    while True:
        which = {"categories": src["category"]} if "category" in src else {"organizer": src["organizer"]}
        q = urllib.parse.urlencode({**which, "start_date": today.isoformat(),
                                    "end_date": (today + dt.timedelta(days=AHEAD)).isoformat(),
                                    "per_page": 50, "page": page})
        url = f"{src['site'].rstrip('/')}/wp-json/tribe/events/v1/events?{q}"
        try:
            data = json.loads(get(url))
        except ValueError as e:
            raise SourceError(f"{url} did not give a list of events") from e
        if "events" not in data:
            if data.get("code") == "rest_no_route" or page == 1 and data.get("total") is None:
                raise SourceError(f"{url} did not give a list of events")
            break
        for e in data["events"]:
            if e.get("status", "publish") != "publish":
                continue
            out.append({"date": e["start_date"][:10], "start": e["start_date"][11:16],
                        "end": e["end_date"][11:16] if e["end_date"][:10] == e["start_date"][:10] else None,
                        "title": html.unescape(e.get("title", ""))})
        if page >= data.get("total_pages", 1):
            break
        page += 1
    return out


# ---------- iCalendar ----------

def _props(block):
    """[(name, params, value)] for one VEVENT, lines unfolded."""
    out = []
    for line in block.split("\n"):
        m = re.match(r"([A-Z-]+)((?:;[^:]*)?):(.*)", line)
        if m:
            out.append((m.group(1), m.group(2), m.group(3)))
    return out


def _when(params, value):
    """(local datetime or date, is_all_day) for a DTSTART/EXDATE/RECURRENCE-ID value."""
    if "VALUE=DATE" in params and "T" not in value:
        return dt.datetime.strptime(value[:8], "%Y%m%d"), True
    t = dt.datetime.strptime(value[:15], "%Y%m%dT%H%M%S")
    if value.endswith("Z"):
        t = boston(t)
    return t, False


def _unescape(text):
    return re.sub(r"\\([,;\\nN])", lambda m: "\n" if m.group(1) in "nN" else m.group(1), text)


def _expand(start, rule, until_day):
    """Local start datetimes of a repeating event, through until_day. Handles the
    FREQ=WEEKLY and FREQ=MONTHLY rules calendars write for regular events."""
    r = dict(p.split("=", 1) for p in rule.split(";") if "=" in p)
    freq, step = r.get("FREQ"), int(r.get("INTERVAL", "1"))
    count = int(r["COUNT"]) if "COUNT" in r else None
    if "UNTIL" in r:
        u = r["UNTIL"]
        last = (boston(dt.datetime.strptime(u[:15], "%Y%m%dT%H%M%S")) if u.endswith("Z") and "T" in u
                else dt.datetime.strptime(u[:8], "%Y%m%d").replace(hour=23, minute=59))
    else:
        last = None
    months = {int(m) for m in r["BYMONTH"].split(",")} if "BYMONTH" in r else None
    byday = [re.fullmatch(r"([+-]?\d)?(MO|TU|WE|TH|FR|SA|SU)", b).groups() for b in r.get("BYDAY", "").split(",") if b]
    if freq == "DAILY":              # as a weekly rule on every day of the week
        freq, r["BYDAY"] = "WEEKLY", ",".join(DAYS)
        byday = [(None, d) for d in DAYS]
        if step > 1:
            return [], f"can't read repeat rule {rule!r}"
    if freq not in ("WEEKLY", "MONTHLY"):
        return [], f"can't read repeat rule {rule!r}"
    out, n = [], 0
    stop = dt.datetime.combine(until_day, dt.time(23, 59))
    if last is not None:
        stop = min(stop, last)

    def keep(t):
        nonlocal n
        if t < start or t > stop or (months and t.month not in months):
            return True if t <= stop else False
        n += 1
        if count is not None and n > count:
            return False
        out.append(t)
        return True

    if freq == "WEEKLY":
        days = [DAYS.index(d) for _, d in byday] or [start.weekday()]
        wkst = DAYS.index(r.get("WKST", "MO"))
        week0 = start.date() - dt.timedelta(days=(start.weekday() - wkst) % 7)
        w = 0
        while True:
            base = week0 + dt.timedelta(weeks=w)
            times = sorted(dt.datetime.combine(base + dt.timedelta(days=(d - wkst) % 7), start.time()) for d in days)
            if not all(keep(t) for t in times) or base > stop.date():
                break
            w += step
    else:
        y, m = start.year, start.month
        while True:
            first = dt.date(y, m, 1)
            nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
            dates = []
            if byday:
                for num, d in byday:
                    wd = DAYS.index(d)
                    alld = [first + dt.timedelta(days=i) for i in range((nxt - first).days)
                            if (first + dt.timedelta(days=i)).weekday() == wd]
                    if num:
                        k = int(num)
                        if -len(alld) <= k <= len(alld) and k != 0:
                            dates.append(alld[k - 1] if k > 0 else alld[k])
                    else:
                        dates += alld
            else:
                day = int(r.get("BYMONTHDAY", start.day))
                if day <= (nxt - first).days:
                    dates.append(dt.date(y, m, day))
            times = sorted(dt.datetime.combine(d, start.time()) for d in dates)
            if not all(keep(t) for t in times) or first > stop.date():
                break
            m += step
            y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return out, None


def ics(text, match, today):
    text = re.sub(r"\r?\n[ \t]", "", text).replace("\r", "")
    want = re.compile(match, re.I)
    until_day = today + dt.timedelta(days=AHEAD)
    series, overrides, single = {}, {}, []
    for block in text.split("BEGIN:VEVENT")[1:]:
        block = block.split("END:VEVENT")[0]
        p = {}
        for name, params, value in _props(block):
            p.setdefault(name, []).append((params, value))
        if "DTSTART" not in p:
            continue
        title = _unescape(p.get("SUMMARY", [("", "")])[0][1]).strip()
        start, allday = _when(*p["DTSTART"][0])
        end = None
        if "DTEND" in p:
            e, _ = _when(*p["DTEND"][0])
            end = e if e.date() == start.date() and not allday else None
        status = p.get("STATUS", [("", "")])[0][1]
        ev = {"title": title, "start": start, "end": end, "allday": allday,
              "gone": status.upper() == "CANCELLED" or bool(CANCELLED.search(title))}
        uid = p.get("UID", [("", "")])[0][1]
        if "RECURRENCE-ID" in p:
            rid, _ = _when(*p["RECURRENCE-ID"][0])
            overrides[(uid, rid.date())] = ev
        elif "RRULE" in p:
            ev["rrule"] = p["RRULE"][0][1]
            ev["ex"] = {(_when(params, v)[0]).date() for params, value in p.get("EXDATE", [])
                        for v in value.split(",")}
            series[uid] = ev
        else:
            single.append(ev)

    found = []

    def add(ev, series_title=""):
        """Keep an event if it isn't cancelled, has a time, and its title (or, for a changed
        date of a repeating event, the series' title) matches."""
        if ev["gone"] or ev["allday"] or not (want.search(ev["title"]) or want.search(series_title)):
            return
        if ev["start"].date() < today:
            return
        found.append({"date": ev["start"].date().isoformat(), "start": ev["start"].strftime("%H:%M"),
                      "end": ev["end"].strftime("%H:%M") if ev["end"] else None, "title": ev["title"]})

    for ev in single:
        add(ev)
    for uid, ev in series.items():
        if not want.search(ev["title"]) and not any(k[0] == uid and want.search(o["title"]) for k, o in overrides.items()):
            continue                     # another event on the same calendar
        times, problem = _expand(ev["start"], ev["rrule"], until_day)
        if problem:
            raise SourceError(f"{ev['title']}: {problem}")
        for t in times:
            if t.date() in ev["ex"]:
                continue
            o = overrides.pop((uid, t.date()), None)
            if o is not None:
                add(o, ev["title"])
            else:
                add({**ev, "start": t, "end": t + (ev["end"] - ev["start"]) if ev["end"] else None})
    for (uid, _), o in overrides.items():          # changed dates whose series isn't repeating any more
        if uid in series:
            add(o, series[uid]["title"])
    return found


# ---------- Pages that list their dates as text ----------

def _text(page):
    page = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def _time(h, m, ampm):
    h = int(h) % 12 + (12 if ampm.lower().startswith("p") else 0)
    return f"{h:02d}:{int(m or 0):02d}"


def _month(name):
    return MONTHS.index(name[:3].lower()) + 1


def tuesday_night_revival(page, today):
    """'... our upcoming indoor dances ... 2026 Saturday June 13 Jane Katz ...
    2027 Saturday January 2 TBD ... When the weather is good ...'"""
    t = _text(page)
    a = t.find("upcoming indoor dances")
    b = t.find("When the weather", a)
    if a < 0 or b < 0:
        raise SourceError("Tuesday Night Revival's schedule is no longer where expected")
    year, out = None, []
    for m in re.finditer(r"\b(20\d\d)\b|\b(Saturday|Sunday|Friday|Monday) ([A-Z][a-z]+) (\d{1,2})\b", t[a:b]):
        if m.group(1):
            year = int(m.group(1))
        elif year:
            d = dt.date(year, _month(m.group(3)), int(m.group(4)))
            out.append({"date": d.isoformat(), "start": "20:00", "end": "23:00", "title": "Tuesday Night Revival"})
    return out


def zdravets(page, today):
    """'schedule of regular monthly parties: 2026 Sep 19 Oct 17 *Nov 21 AFTERNOON 2-5PM*
    note change Dec 5 2027 Jan 9 AFTERNOON 2-5PM Feb 20 ... Our regular monthly dances are at'"""
    t = _text(page)
    a = t.find("monthly parties")
    b = t.find("Our regular monthly dances", a)
    if a < 0 or b < 0:
        raise SourceError("Zdravets' schedule is no longer where expected")
    year, out = None, []
    pat = (r"\b(20\d\d)\b|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2})\b"
           r"(?:\s*AFTERNOON (\d{1,2})(?::(\d\d))?\s*-\s*(\d{1,2})(?::(\d\d))?\s*PM)?")
    for m in re.finditer(pat, t[a:b], re.I):
        if m.group(1):
            year = int(m.group(1))
        elif year:
            d = dt.date(year, _month(m.group(2)), int(m.group(3)))
            start, end = ("20:00", "23:00") if not m.group(4) else (_time(m.group(4), m.group(5), "pm"),
                                                                   _time(m.group(6), m.group(7), "pm"))
            out.append({"date": d.isoformat(), "start": start, "end": end, "title": "Zdravets dance party"})
    return out


def roaring_jelly(page, today):
    """Rows like 'Fri 2027 Jan 15 7:30PM Dance First Parish Church ...' in the
    'Roaring Jelly Dance Schedule' table, which ends where the 'Practice Schedule' starts."""
    t = _text(page)
    a = t.find("Dance Schedule")
    b = t.find("Practice Schedule", a)
    if a < 0:
        raise SourceError("Roaring Jelly's dance schedule is no longer where expected")
    out = []
    for m in re.finditer(r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (20\d\d) ([A-Z][a-z]{2}) (\d{1,2}) (\d{1,2}):(\d\d)(AM|PM) (\w+)(.{0,80})",
                         t[a:b if b > 0 else None]):
        if m.group(8) != "Dance":
            continue
        d = dt.date(int(m.group(2)), _month(m.group(3)), int(m.group(4)))
        out.append({"date": d.isoformat(), "start": _time(m.group(5), m.group(6), m.group(7)), "end": None,
                    "title": "Roaring Jelly " + m.group(8) + m.group(9)})
    return out


PARSERS = {"tuesday_night_revival": tuesday_night_revival, "zdravets": zdravets, "roaring_jelly": roaring_jelly}


if __name__ == "__main__":          # python sources.py: show what each source in data/ gives now
    import pathlib, importlib.util
    today = boston(dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)).date()
    for path in sorted((pathlib.Path(__file__).parent / "data").glob("*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for d in mod.DANCES:
            for s in d["sessions"]:
                if s.get("source"):
                    try:
                        got = fetch(s["source"], today)
                        print(f"{d['name']} ({s.get('rule') or s.get('day')}): {len(got)} dates")
                        for e in got[:8]:
                            print("   ", e["date"], dt.date.fromisoformat(e["date"]).strftime("%a"), e["start"], e["end"] or "", e["title"][:50])
                    except SourceError as e:
                        print(f"{d['name']}: PROBLEM {e}")
