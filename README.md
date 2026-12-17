# Regular folk dances around Boston

An unofficial one-page listing of the regular folk dance series around Boston, from the
Folk Arts Center of New England's
[Folk Dancing 'Round Boston](https://www.facone.org/about/about-folk-dancing-round-boston.html)
listings.

Live at **https://erich666.github.io/bostondances/**, short link for sharing: **https://bit.ly/bostondances**

Every listing has two kinds of button:

- **+ Add to calendar** adds one date to Google Calendar, Outlook.com, Outlook / Microsoft 365,
  Yahoo, or as an `.ics` file (Apple Calendar and anything else). A date picker starts at the
  next date the dance meets; for dances whose dates vary, pick the date from the group's own
  schedule.
- **+ Repeat on calendar**, for dances with a fixed pattern ("Thursdays", "2nd and 4th
  Fridays, September–June"), adds it as a repeating event: in Google Calendar (its new-event
  page takes a repeat rule), or as an `.ics` file with the repeat rule, which Apple Calendar,
  Outlook (desktop, and Outlook.com through Add calendar → Upload from file) and most others
  import. Outlook.com's and Yahoo's add-event links can't carry a repeat.

There are no subscription feeds.

**Exact dates.** Where a group's own website lists its dates, the page uses those rather than
working them out from the usual pattern, since the group's site is more up to date than FAC's
listing: holidays, skipped weeks, extra dates and changed times all show. Those listings link
"All dates on …" to the group's calendar, the one-date button offers a list of the real dates,
and there's no repeat button. Today that's CDS Boston (Wednesday, Harvard Square, ACE and
summer English), BIDA, NEFFA's Thursday Contras, Monday Contras, Temple Ner Tamid, Tuesday Night Revival, Zdravets and
Roaring Jelly; the Folk Arts Center's own series come from the
[FACONE events calendar](https://erich666.github.io/facone/). See `sources.py` for how each is
read, and the `source` entries in `data/boston.py`. `python sources.py` shows what each gives now.

**Holidays.** Dates worked out from a pattern ("4th Fridays", "Thursdays") skip Thanksgiving
and Christmas Day, since a dance is very unlikely then: they don't appear as "Next:" dates or
in the next-two-weeks view, the date picker warns if you choose one, and the repeating `.ics`
file leaves them out for the next 20 years (Google Calendar's repeat link can't, so delete them
there if they come up). A date a group's own calendar lists is always shown, holiday or not.
New Year's Day is not skipped, since some groups do dance then. The rule is `holiday()` in
`template.html`.

Views: by day of the week, by dance style, and the next two weeks. Style buttons filter, and
**Show map** shows the halls (same map code as the FACONE calendar).

## Files

| File | Purpose |
|------|---------|
| `data/boston.py` | **All the listings.** How to write a schedule is explained at the top. |
| `template.html` | The page's HTML, CSS and JavaScript (calendar links and `.ics` files are made in the browser). |
| `build.py` | Reads every `data/*.py`, writes one page each into `site/`. |
| `sources.py` | Reads exact dates from groups' own calendars (iCalendar feeds, CDS Boston's events, and a few pages that list dates as text). |
| `geocode.py`, `geocache.json`, `leaflet/` | The map, as in the FACONE calendar. |
| `icons/` | Tab icon. |
| `.github/workflows/publish.yml` | Rebuilds and publishes the page nightly and on every push to `main`; nightly, also runs `watch.py`. |
| `watch.py`, `watch/` | Nightly check of FAC's listings page; see below. |

## Updating

1. Edit `data/boston.py`.
2. Run `python build.py` (Python 3, nothing to install). It warns about unknown styles or
   venues, bad times and schedules it can't read. New venues are looked up on OpenStreetMap
   once and saved in `geocache.json`.
3. Check it through a web server (the map and FACONE dates need one):
   `python -m http.server -d site`, then http://localhost:8000/.
4. Commit and push. GitHub Actions rebuilds and publishes the page in a minute or two.
   You can also edit `data/boston.py` right on github.com: committing the edit publishes it.

## Nightly rebuild

GitHub Actions rebuilds and publishes the page:

- nightly at about 3–4am Boston time, and again at about 9–10am, since GitHub sometimes
  delays or skips scheduled runs when it's busy,
- on every push to `main`,
- and whenever you press **Run workflow** on the repository's Actions tab.

Each build re-reads the groups' own calendars, and the
[FACONE calendar](https://erich666.github.io/facone/)'s dates for the Folk Arts Center's own
series. If a group's calendar can't be read, that listing falls back to its usual pattern, and
the scheduled run opens an issue labelled `source-broken` (once; close it when fixed). The page itself works out "today" from the visitor's clock (in
Boston time), so it only ever shows today's and later dates, even if a night's rebuild is late:
"Next:" dates, the next-two-weeks view and the calendar buttons all start from today.

GitHub pauses scheduled workflows in a repository with no activity for 60 days, so each
scheduled run also re-enables the workflow (the `keepalive` job), which restarts that count.
If the page ever stops updating (the "Last updated" date at the bottom gets old), open the
Actions tab, select "Build and publish page", and enable it or press **Run workflow**.

## Noticing FAC changes

The listings are typed by hand in `data/boston.py`, since FAC's page describes schedules in
free-form words. Instead of reading them automatically, each scheduled run compares the visible
text of FAC's listings page (each region's `REGION["source"]`) with the copy saved in `watch/`,
leaving out the site's menus and footer. When it changed, the run saves the new copy and opens
an issue labelled `fac-changed` showing the lines that changed, or comments on the open one.
GitHub e-mails you about it. Update the data file to match (or decide nothing needs changing)
and close the issue. `python watch.py` runs the same check locally.

## More regions

Each file in `data/` makes its own page, named by its `REGION["page"]`. For another state,
copy `data/boston.py` to, say, `data/new-hampshire.py`, set `"page": "new-hampshire.html"`,
and fill in its listings from FAC's
[Folk dancing in New England](https://www.facone.org/about/about-folk-dancing-in-new-england.html)
pages.

## License

The code is under the [MIT License](LICENSE). Listings come from the Folk Arts Center of New
England; check each group's own site for cancellations and changes.
