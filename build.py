"""Build the regular-dances pages from the files in data/.

    python build.py

Each data/<region>.py becomes one page in ./site/ (data/boston.py -> site/index.html;
its REGION["page"] says which file). Also copied into site/: leaflet/ (the map,
loaded only when someone clicks "Show map") and the tab icon.

New venues are looked up on OpenStreetMap and saved in geocache.json (see geocode.py).
Sessions with a "source" get their exact dates from the group's own website (see
sources.py); if it can't be read, the page falls back to the usual pattern, with a warning.
Nothing else is generated: the "+ Add to calendar" menus build their links and
.ics files in the visitor's browser.
"""
import datetime as dt
import importlib.util
import json
import pathlib
import re
import shutil
import sys
import urllib.request

import geocode
import sources

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "site"
DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
# Exact dates for the Folk Arts Center's own series, with subscribable feeds.
FACONE = "https://erich666.github.io/facone/"
UA = "bostondances/1.0 (+https://github.com/erich666/bostondances)"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_rule(rule):
    """'WE' -> (2, []) weekly; '2FR 4FR' -> (4, [2, 4]); '-1SA' -> (5, [-1])."""
    day, nth = None, []
    for part in rule.split():
        m = re.fullmatch(r"(-?[1-5])?(MO|TU|WE|TH|FR|SA|SU)", part)
        if not m:
            raise ValueError(f"can't read rule part {part!r}")
        d = DAYS.index(m.group(2))
        if day is not None and d != day:
            raise ValueError("a rule can have only one weekday; use two sessions instead")
        day = d
        if m.group(1):
            nth.append(int(m.group(1)))
    if nth and len(nth) != len(rule.split()):
        raise ValueError("mix of weekly and nth-weekday parts")
    return day, nth


def season(months):
    """(9, 6) -> [9, 10, 11, 12, 1, 2, 3, 4, 5, 6]"""
    if not months:
        return None
    a, b = months
    return [((a - 1 + i) % 12) + 1 for i in range(((b - a) % 12) + 1)]


def rrule(day, nth, months):
    code = DAYS[day]
    parts = ["FREQ=MONTHLY;BYDAY=" + ",".join(f"{n}{code}" for n in nth)] if nth else ["FREQ=WEEKLY;BYDAY=" + code]
    if months and len(months) < 12:
        parts.append("BYMONTH=" + ",".join(map(str, sorted(months))))
    return ";".join(parts)


def build_region(mod, problems):
    styles, venues = mod.STYLES, mod.VENUES
    dances = []
    for i, d in enumerate(mod.DANCES):
        where = f"{d.get('name', '#' + str(i))}"
        for s in d["styles"]:
            if s not in styles:
                problems.append(f"{where}: unknown style {s!r}")
        if d.get("venue") and d["venue"] not in venues:
            problems.append(f"{where}: unknown venue {d['venue']!r}")
        sessions = []
        for s in d["sessions"]:
            try:
                if s.get("rule"):
                    day, nth = parse_rule(s["rule"])
                else:
                    day, nth = DAYS.index(s["day"]), None
            except (ValueError, KeyError) as e:
                problems.append(f"{where}: {e}")
                continue
            for t in ("start", "end"):
                if s.get(t) and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", s[t]):
                    problems.append(f"{where}: bad {t} time {s[t]!r}")
            months = season(s.get("months"))
            sessions.append({
                "day": day,                     # 0 = Monday
                "nth": nth,                     # [] weekly, [2, 4] 2nd & 4th, None = dates vary
                "months": months,               # None = year-round
                "rrule": rrule(day, nth, months) if nth is not None else None,
                "start": s["start"], "end": s.get("end"),
                "when": s["when"],
                "feed": s.get("feed"),
                "source": s.get("source"),      # replaced in main() by "dates" and "src"
            })
        dances.append({
            "name": d["name"], "styles": d["styles"], "sponsor": d.get("sponsor", ""),
            "url": d.get("url", ""), "town": d.get("town", ""),
            "venue": venues[d["venue"]] if d.get("venue") in venues else d.get("venue_text", ""),
            "about": d.get("about", ""), "updated": d.get("updated", ""), "sessions": sessions,
        })
    return dances


def own_dates(dances, problems):
    """Give each session with a "source" its exact dates from the group's own website:
    "dates" ([{"date", "start", "end"}], from today on) and "src" ({"name", "link"}).
    Dates on another weekday go to the dance's session for that weekday, if it has one."""
    today = sources.boston(dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)).date()
    cache = {}
    for d in dances:
        claimed, offered = set(), {}
        for s in d["sessions"]:
            src = s.pop("source", None)
            s["dates"], s["src"] = None, None
            if not src:
                continue
            key = json.dumps(src, sort_keys=True)
            if key not in cache:
                try:
                    cache[key] = sources.fetch(src, today)
                except (sources.SourceError, KeyError, ValueError) as e:
                    cache[key] = e
            got = cache[key]
            if isinstance(got, Exception):
                problems.append(f"{d['name']}: own dates not read, so using the usual pattern: {got}")
                continue
            mine = [e for e in got if dt.date.fromisoformat(e["date"]).weekday() == s["day"]]
            s["dates"] = [{"date": e["date"], "start": e["start"], "end": e["end"]} for e in mine]
            s["src"] = {"name": src["name"], "link": src.get("link") or src.get("url")}
            claimed |= {e["date"] for e in mine}
            offered.update({e["date"]: e for e in got})
        for day, e in sorted(offered.items()):
            if day not in claimed:
                problems.append(f"{d['name']}: {day} ({e['title'][:40]}) is on a weekday none of its sessions has")


def facone_dates(keys, problems):
    """Dates of the Folk Arts Center's own series, from the FACONE calendar's feeds
    ({"friday": ["2026-09-18", ...]}). Only today's and later dates are kept. The page
    also re-reads the feeds in the visitor's browser; these are the fallback."""
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date().isoformat()
    out = {}
    for key in sorted(keys):
        try:
            req = urllib.request.Request(f"{FACONE}facone-{key}.ics", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                text = r.read().decode("utf-8", errors="replace")
        except OSError as e:
            problems.append(f"could not read FACONE dates for {key!r}: {e}")
            continue
        events = text.split("BEGIN:VEVENT")[1:]
        dates = sorted({f"{m[0]}-{m[1]}-{m[2]}" for e in events
                        for m in re.findall(r"(?m)^DTSTART[^:\r\n]*:(\d{4})(\d\d)(\d\d)", e)})
        out[key] = [d for d in dates if d >= today]
    return out


def main():
    problems = []
    OUT.mkdir(exist_ok=True)
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    regions = sorted((ROOT / "data").glob("*.py"))
    all_venues = set()
    loaded = []
    for path in regions:
        mod = load(path)
        dances = build_region(mod, problems)
        own_dates(dances, problems)
        loaded.append((path, mod, dances))
        all_venues |= set(mod.VENUES.values())
    coords = geocode.locate(sorted(all_venues))
    fac = facone_dates({s["feed"] for _, _, ds in loaded for d in ds for s in d["sessions"] if s["feed"]}, problems)
    for path, mod, dances in loaded:
        places = {}
        for d in dances:
            c = coords.get(d["venue"])
            if c:
                places[d["venue"]] = {"lat": c["lat"], "lon": c["lon"]}
            elif d["venue"] in all_venues:
                problems.append(f"no map location for {d['venue']!r}; see geocache.json")
        data = {
            "region": mod.REGION, "styles": mod.STYLES, "dances": dances, "places": places,
            "facone": FACONE, "facDates": {k: v for k, v in fac.items() if any(
                s["feed"] == k for d in dances for s in d["sessions"])}, "updated": dt.date.today().isoformat(),
        }
        page = template.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
        page = page.replace("__TITLE__", mod.REGION["title"])
        (OUT / mod.REGION["page"]).write_text(page, encoding="utf-8")
        n = sum(len(d["sessions"]) for d in dances)
        print(f"{path.name}: {len(dances)} dances, {n} sessions -> site/{mod.REGION['page']}")
    shutil.copytree(ROOT / "leaflet", OUT / "leaflet", dirs_exist_ok=True)
    for icon in (ROOT / "icons").iterdir():
        shutil.copy2(icon, OUT / icon.name)
    for p in problems:
        print("WARNING:", p)
    return 1 if any("unknown" in p or "can't" in p or "bad" in p for p in problems) else 0


if __name__ == "__main__":
    sys.exit(main())
