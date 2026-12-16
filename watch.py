"""Notice when the Folk Arts Center changes a listings page this site is built from.

    python watch.py

Fetches each region's source page (REGION["source"] in data/*.py), reduces it to
its visible text, and compares it with the copy saved last time in watch/.
Lines that also appear on FAC's home page (the site's menus and footer) are left
out, so a menu change doesn't count as a change to the listings. When a page
changed, the new copy is saved and a readable report is written to
watch-report.md. Nothing in data/ is changed: a person reads the report and
updates the listings.

Exit status: 0 whether or not anything changed; 1 if no page could be fetched.
The nightly GitHub workflow (.github/workflows/publish.yml) commits the new
copies and opens or updates an issue with the report.
"""
import difflib
import html
import importlib.util
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
SNAP = ROOT / "watch"
REPORT = ROOT / "watch-report.md"
HOME = "https://www.facone.org/index.html"
MAX_REPORT = 60000  # GitHub issue bodies are limited to 65536 characters


def sources():
    out = {}
    for path in sorted((ROOT / "data").glob("*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out[path.stem] = (mod.REGION["source"], path.name)
    return out


def visible_text(page):
    """The words a visitor sees. Comments are dropped (FAC's pages keep old text
    hidden in them), and so are links' addresses, because Cloudflare rewrites the
    e-mail links on every visit."""
    s = re.sub(r"(?s)<!--.*?-->", "", page)
    s = re.sub(r"(?is)<(script|style|noscript|nav|header|footer|head)\b.*?</\1>", "", s)
    s = re.sub(r"(?i)<br\s*/?>|</(p|h\d|li|div|tr|td|th|section|article|a)>", "\n", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    lines = (re.sub(r"\s+", " ", line).strip() for line in s.splitlines())
    return [line for line in lines if line]


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; bostondances-watch; +https://github.com/erich666/bostondances)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def main():
    SNAP.mkdir(exist_ok=True)
    try:
        menus = set(visible_text(fetch(HOME)))
    except OSError as err:
        print(f"Could not fetch {HOME} ({err}); not checking today, so menu lines aren't mistaken for changes.")
        return 0
    changed, new, failed = [], [], []
    for name, (url, datafile) in sources().items():
        try:
            lines = [l for l in visible_text(fetch(url)) if l not in menus]
        except OSError as err:
            failed.append(f"- {url}: {err}")
            continue
        text = "".join(l + "\n" for l in lines)
        path = SNAP / f"{name}.txt"
        if not path.exists():
            new.append(url)
        else:
            old = path.read_text(encoding="utf-8")
            if old != text:
                diff = difflib.unified_diff(old.splitlines(), text.splitlines(), "before", "after", n=2, lineterm="")
                changed.append((url, datafile, "\n".join(list(diff)[2:])))
        path.write_text(text, encoding="utf-8", newline="\n")

    if changed:
        parts = ["The Folk Arts Center changed these listings pages. Lines starting with `-` were removed "
                 "and `+` were added. Update the data file to match, if needed, then close this issue.\n"]
        for url, datafile, diff in changed:
            parts.append(f"### [{url}]({url}) → `data/{datafile}`\n\n```diff\n{diff}\n```\n")
        if failed:
            parts.append("Could not fetch:\n" + "\n".join(failed) + "\n")
        report = "\n".join(parts)
        if len(report) > MAX_REPORT:
            report = report[:MAX_REPORT] + "\n```\n\n(Report cut short: see the commit's changes in `watch/` for the rest.)\n"
        REPORT.write_text(report, encoding="utf-8")
    elif REPORT.exists():
        REPORT.unlink()
    checked = len(sources()) - len(failed)
    print(f"{checked} pages checked, {len(changed)} changed, {len(new)} new, {len(failed)} failed")
    for line in failed:
        print(line)
    return 1 if not checked else 0


if __name__ == "__main__":
    sys.exit(main())
