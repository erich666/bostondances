"""Regular folk dances around Boston: the ONE file to edit for this page.

Source: the Folk Arts Center of New England's "Folk Dancing 'Round Boston" listings,
https://www.facone.org/about/about-folk-dancing-round-boston.html (read 2026-12-16).

Then run:  python build.py

Each dance has one or more SESSIONS (a group meeting Wednesdays and Saturdays has two).
A session's fields:

  "when":   the schedule in words, as shown on the page (FAC's wording, lightly tidied).
  "rule":   how it repeats, when it is regular enough for a calendar to repeat it:
              "WE"          every Wednesday
              "2FR 4FR"     2nd and 4th Fridays of the month
              "-1SA"        last Saturday of the month
            Day codes: MO TU WE TH FR SA SU.
            Leave it out when the dates vary ("monthly", "twice a month", "selected
            Sundays") and give "day" instead: those get a one-date calendar button only.
  "day":    the weekday, only needed when there is no "rule".
  "months": (first, last) month of the season, e.g. (9, 6) for September-June.
            Leave out for year-round.
  "start", "end": 24-hour "HH:MM". Leave "end" out if none is listed; calendars then get
            a two-hour event and the page says the end time is a guess.
  "feed":   key of the matching series on the FACONE events calendar
            (https://erich666.github.io/facone/), which has the exact dates: its feed is
            offered for subscribing.

Venues are listed once in VENUES so that the same hall is one dot on the map.
"""

REGION = {
    "title": "Folk Dancing ’Round Boston",
    "subtitle": "Regular dances",
    "page": "index.html",
    "source": "https://www.facone.org/about/about-folk-dancing-round-boston.html",
    # In "intro", [square brackets] mark the text that links to "source".
    "intro": ("The regularly scheduled social dance series of recreational folk dance groups in "
              "Greater Boston, mostly within Route 495, from [the Folk Arts Center of New England’s "
              "listings]."),
}

STYLES = {
    "balkan":   {"name": "Balkan & International", "color": "#c2185b"},
    "english":  {"name": "English Country", "color": "#1565c0"},
    "family":   {"name": "Family Dance", "color": "#9a7400"},
    "greek":    {"name": "Greek", "color": "#00838f"},
    "hungarian": {"name": "Hungarian", "color": "#b71c1c",
                  "empty": "There are no regularly scheduled Hungarian dances at this time."},
    "israeli":  {"name": "Israeli", "color": "#2e7d32"},
    "contra":   {"name": "Contras & Squares", "color": "#e65100"},
    "scandinavian": {"name": "Scandinavian", "color": "#546e7a"},
    "scottish": {"name": "Scottish Country", "color": "#6a1b9a"},
    "vintage":  {"name": "Swing, Vintage & Waltz", "color": "#6d4c41"},
}

# Where a group's own website gives its exact dates, a session names it as "source" (see
# sources.py). The page then shows those dates, not ones worked out from the "rule", and has
# no "+ Repeat on calendar" button for it. The rule is still the fallback if the site can't
# be read. A group's own site is more up to date than FAC's listing, so its wording and
# times win too.
CDS = {"kind": "tribe", "site": "https://www.cds-boston.org", "name": "CDS Boston’s calendar"}
CDS_CAL = "https://www.cds-boston.org/events/category/english-dance-programs/"
BIDA = {"kind": "ics", "url": "https://www.bidadance.org/events.ics", "name": "BIDA’s calendar",
        "link": "https://www.bidadance.org"}

VENUES = {
    "park-ave": "Park Avenue Congregational Church, 50 Paul Revere Road, Arlington Heights, MA",
    "payson": "Payson Park Church, 365 Belmont Street, Belmont, MA",
    "edwards": "Edwards Church UCC, 39 Edwards Street, Framingham, MA",
    "waltham-fp": "First Parish, 50 Church Street, Waltham, MA",
    "harvard-epworth": "Harvard-Epworth United Methodist Church, 1555 Massachusetts Avenue, Cambridge, MA",
    "jp-first": "First Church in Jamaica Plain, 6 Eliot Street, Jamaica Plain, MA",
    "baystate": "Baystate Cohousing, 368 Pleasant Street, Malden, MA",
    "fusn": "First Unitarian Society in Newton, 1326 Washington Street, West Newton, MA",
    "masonic": "Cambridge Masonic Hall, 1950 Massachusetts Avenue, Cambridge, MA",
    "st-johns-arlington": "St. John's Episcopal Church, 74 Pleasant Street, Arlington, MA",
    "gapc": "Greek American Political Center (2nd floor), 288 Green Street, Cambridge, MA",
    "temple-sinai": "Temple Sinai, 4 Community Road, Marblehead, MA",
    "windsor": "The Windsor Club, 1601 Beacon Street, Newton, MA",
    "osgood": "Osgood Landing (SE entrance, Building 30, upstairs), 1600 Osgood Street, North Andover, MA",
    "ner-tamid": "Temple Ner Tamid, 368 Lowell Street, Peabody, MA",
    "temple-israel": "Temple Israel, 125 Pond Street, Sharon, MA",
    "jcds": "Jewish Community Day School gym, 57 Stanley Avenue, Watertown, MA",
    "kofc-arlington": "Knights of Columbus, 15 Winslow Street, Arlington, MA",
    "carlisle-uu": "First Religious Society (Carlisle UU Church), 27 School Street, Carlisle, MA",
    "scout-house": "Concord Scout House, 74 Walden Street, Concord, MA",
    "gloucester-baptist": "First Baptist Church, 38 Gloucester Avenue, Gloucester, MA",
    "lexington-fp": "First Parish in Lexington, 7 Harrington Road, Lexington, MA",
    "our-saviour": "Church of Our Saviour, 21 Marathon Street, Arlington, MA",
    "chelmsford": "31 Princeton Street, North Chelmsford, MA",
    "salem-uu": "First Universalist Society of Salem, 211 Bridge Street, Salem, MA",
    "stow": "Old Stow Town Hall, 375 Great Road, Stow, MA",
    "can-am": "Canadian-American Club, 202 Arlington Street, Watertown, MA",
    "berlin": "1870 Town Hall, 12 Woodward Avenue, Berlin, MA",
    "groton-grange": "Groton Grange Hall, 80 Champney Street, Groton, MA",
}

DANCES = [
    # ---------------- Balkan and International ----------------
    {"name": "Friday Night Folk Dancing", "styles": ["balkan"], "sponsor": "Folk Arts Center",
     "url": "https://www.facone.org/programs/friday-dance.html", "town": "Arlington", "venue": "park-ave",
     "about": "For new and experienced dancers.", "updated": "2024",
     "sessions": [{"day": "FR", "when": "Fridays, twice a month, September–June", "months": (9, 6),
                   "start": "20:00", "end": "22:30", "feed": "friday"}]},
    {"name": "Thursday Night Folk Dancing", "styles": ["balkan"], "sponsor": "Folk Arts Center",
     "url": "https://www.facone.org/programs/thursday-dance.html", "town": "Arlington", "venue": "park-ave",
     "about": "For experienced dancers.", "updated": "2024",
     "sessions": [{"day": "TH", "when": "Thursdays, twice a month, year-round",
                   "start": "20:00", "end": "22:30", "feed": "thursday"}]},
    {"name": "Monthly Dance Party", "styles": ["balkan"], "sponsor": "Folk Arts Center",
     "url": "https://www.facone.org/programs/monthly-dance-parties.html", "town": "Belmont", "venue": "payson",
     "about": "Hybrid (in person and online), with live music.", "updated": "2024",
     "sessions": [{"day": "SA", "when": "Saturdays, monthly, September–May", "months": (9, 5),
                   "start": "20:00", "end": "23:00", "feed": "party"}]},
    {"name": "Framingham Folk Dancers", "styles": ["balkan"],
     "url": "http://www.duxburysystems.com/ffd/", "town": "Framingham", "venue": "edwards",
     "about": "All levels, no partner needed.", "updated": "2024",
     "sessions": [{"rule": "WE", "when": "Wednesdays, September–June", "months": (9, 6),
                   "start": "19:30", "end": "22:00"}]},
    {"name": "Tuesday Night Revival Balkan Dancing", "styles": ["balkan"],
     "url": "http://tuesdaynightrevival.com", "town": "Waltham", "venue": "waltham-fp",
     "about": "Experienced dancers.", "updated": "2024",
     "sessions": [{"day": "SA", "when": "Saturdays, monthly; occasionally outdoors on Sundays",
                   "start": "20:00", "end": "23:00",
                   "source": {"kind": "page", "parser": "tuesday_night_revival", "url": "http://tuesdaynightrevival.com",
                              "name": "Tuesday Night Revival’s schedule"}}]},
    {"name": "Zdravets: Boston’s Friendly Neighborhood Bulgarian Band", "styles": ["balkan"],
     "url": "http://zdravets.com", "town": "Waltham", "venue": "waltham-fp",
     "about": "Dance and music from Bulgaria and her neighbors.", "updated": "2024",
     "sessions": [{"day": "SA", "when": "Saturdays, monthly, September–May; some are afternoons", "months": (9, 5),
                   "start": "20:00", "end": "23:00",
                   "source": {"kind": "page", "parser": "zdravets", "url": "http://zdravets.com",
                              "name": "Zdravets’ schedule"}}]},

    # ---------------- English Country ----------------
    {"name": "Wednesday English Country Dancing", "styles": ["english"], "sponsor": "CDS Boston Centre",
     "url": "https://www.cds-boston.org/events-menu/english-dance-program/wednesday-english-dance-program/",
     "town": "Arlington", "venue": "park-ave",
     "about": "Music by Bare Necessities and friends.", "updated": "2024",
     "sessions": [{"rule": "WE", "when": "Wednesdays, September–June", "months": (9, 6),
                   "start": "19:30", "end": "22:30",
                   "source": {**CDS, "category": 10, "link": CDS_CAL + "wednesdays/"}}]},
    {"name": "Advanced/Challenging English Dance Series", "styles": ["english"], "sponsor": "CDS Boston Centre",
     "url": "https://www.cds-boston.org/events-menu/english-dance-program/advanced-challenging-english-dance-series/",
     "town": "Arlington, Brookline and Concord", "venue": None, "venue_text": "Various locations",
     "updated": "2024",
     "sessions": [{"day": "FR", "when": "A Friday or Saturday most months, October–May", "months": (10, 5),
                   "start": "19:30", "end": "22:30",
                   "source": {**CDS, "category": 11, "link": CDS_CAL + "ace/"}},
                  {"day": "SA", "when": "A Friday or Saturday most months, October–May, and occasional afternoon workshops",
                   "months": (10, 5), "start": "19:30", "end": "22:30",
                   "source": {**CDS, "category": 11, "link": CDS_CAL + "ace/"}}]},
    {"name": "Beginner-Friendly English Country Dancing", "styles": ["english"], "sponsor": "CDS Boston Centre",
     "url": "https://www.cds-boston.org/events-menu/english-dance-program/harvard-sq-english-dance/",
     "town": "Cambridge (Harvard Square)", "venue": "harvard-epworth", "updated": "2024",
     "sessions": [{"day": "FR", "when": "Two Fridays a month (occasionally three), September–June", "months": (9, 6),
                   "start": "19:30", "end": "21:30",
                   "source": {**CDS, "category": 9, "link": CDS_CAL + "harvard-square/"}}]},
    {"name": "Boston Gender Free English Country Dance", "styles": ["english"],
     "sponsor": "Lavender Country and Folk Dancers",
     "url": "http://www.lcfd.org/bgfe/", "town": "Jamaica Plain", "venue": "jp-first",
     "about": "Everybody welcome, beginners encouraged!", "updated": "2024",
     "sessions": [{"rule": "2TU 4TU", "when": "2nd and 4th Tuesdays", "start": "19:30", "end": "22:00"},
                  {"rule": "5TU", "when": "5th Tuesdays: experienced dancers", "start": "19:30", "end": "22:00"}]},
    {"name": "English Country Dance Series", "styles": ["english"],
     "town": "Malden", "venue": "baystate",
     "about": "For new and experienced dancers, Cammy Kaynor calling and playing. Voluntary donations welcome.",
     "updated": "January 2026",
     "sessions": [{"rule": "3SU", "when": "Sundays, once a month: usually 3rd Sundays (email Cammy to confirm)",
                   "start": "15:00", "end": "17:00"}]},
    {"name": "Wednesday Summer English Country Dance & Ice Cream Socials", "styles": ["english"],
     "sponsor": "CDS Boston Centre",
     "url": "https://www.cds-boston.org/events-menu/english-dance-program/summer-series/",
     "town": "West Newton", "venue": "fusn",
     "about": "All dances are taught; no experience necessary.", "updated": "March 2026",
     "sessions": [{"rule": "WE", "when": "Most Wednesdays in July and August", "months": (7, 8),
                   "start": "19:30", "end": "22:30",
                   "source": {**CDS, "category": 17, "link": CDS_CAL + "summer-wednesdays/"}}]},

    # ---------------- Family ----------------
    {"name": "BIDA Family Dance", "styles": ["family"], "sponsor": "Boston Intergenerational Dance Advocates",
     "url": "https://www.bidadance.org", "town": "Cambridge (Porter Square)", "venue": "masonic", "updated": "2024",
     "sessions": [{"rule": "3SU", "when": "3rd Sundays, September–June", "months": (9, 6),
                   "start": "17:30", "end": "18:30",
                   "source": {**BIDA, "match": r"^BIDA (Afternoon )?Family Dance"}}]},
    # Family Barn Dances at the PCA (Westford) were discontinued in 2026; FAC removed them too.

    {"name": "Arlington Community Barn Dance", "styles": ["family"],
     "url": "https://cdss.org/organizer/arlington-barn-dance/", "town": "Arlington", "venue": "st-johns-arlington",
     "updated": "December 2026",
     "sessions": [{"rule": "1SU", "when": "1st Sundays", "start": "15:00", "end": "17:00",
                   "source": {"kind": "tribe", "site": "https://cdss.org", "organizer": 154673,
                              "name": "the CDSS community calendar",
                              "link": "https://cdss.org/organizer/arlington-barn-dance/"}}]},

    # ---------------- Greek ----------------
    {"name": "Boston Lykeion Ellinidon", "styles": ["greek"],
     "url": "https://www.bostonlykeion.org/dance-classes/", "town": "Cambridge (Central Square)", "venue": "gapc",
     "updated": "2024",
     "sessions": [{"rule": "WE", "when": "Wednesdays", "start": "19:00", "end": "21:00"},
                  {"rule": "SA", "when": "Saturdays", "start": "12:00", "end": "14:00"}]},

    # ---------------- Israeli ----------------
    {"name": "Israeli Folk Dancing (JCC North Shore)", "styles": ["israeli"],
     "url": "https://jccns.org/series/israeli-folk-dancing/", "town": "Marblehead", "venue": "temple-sinai",
     "updated": "2024",
     "sessions": [{"rule": "TH", "when": "Thursdays", "start": "19:30", "end": "21:00"},
                  {"rule": "SU", "when": "Sunday mornings", "start": "08:00", "end": "09:50"}]},
    {"name": "Rikud Revi’i (Boston Wednesday Night Israeli Dancing)", "styles": ["israeli"],
     "url": "https://www.facebook.com/groups/wednesdaybostonisraeli/events/", "town": "Newton", "venue": "windsor",
     "updated": "2024",
     "sessions": [{"rule": "WE", "when": "Wednesdays", "start": "19:30", "end": "23:00"}]},
    {"name": "Israeli Folk Dancing (North Andover)", "styles": ["israeli"],
     "url": "http://www.horah.org/bostondance_sessions.shtml", "town": "North Andover", "venue": "osgood",
     "updated": "2024",
     "sessions": [{"rule": "SU", "when": "Sundays", "start": "19:00", "end": "20:15"}]},
    {"name": "Israeli Folk Dancing (Temple Ner Tamid)", "styles": ["israeli"],
     "url": "https://calendar.google.com/calendar/u/0/embed?src=peabodytemplenertamid@gmail.com&ctz=America/New_York",
     "town": "Peabody", "venue": "ner-tamid", "updated": "2024",
     "sessions": [{"rule": "TU", "when": "Most Tuesdays", "start": "20:00", "end": "22:00",
                   "source": {"kind": "ics", "match": r"^Israeli Dance Group", "name": "Temple Ner Tamid’s calendar",
                              "url": "https://calendar.google.com/calendar/ical/peabodytemplenertamid%40gmail.com/public/basic.ics",
                              "link": "https://calendar.google.com/calendar/u/0/embed?src=peabodytemplenertamid@gmail.com&ctz=America/New_York"}}]},
    {"name": "Israeli Folk Dancing (Temple Israel)", "styles": ["israeli"],
     "url": "https://www.tisharon.org/", "town": "Sharon", "venue": "temple-israel", "updated": "2024",
     "sessions": [{"rule": "TH", "when": "Most Thursdays", "start": "20:00", "end": "21:30"}]},
    {"name": "Boston Wednesday Night Israeli Dancing", "styles": ["israeli"],
     "url": "https://www.facebook.com/groups/wednesdaybostonisraeli/", "town": "Watertown", "venue": "jcds",
     "updated": "2024",
     "sessions": [{"rule": "WE", "when": "Most Wednesdays", "start": "19:30", "end": "23:00"}]},

    # ---------------- New England Contras and Squares ----------------
    {"name": "Contra Dance for a Cause", "styles": ["contra"],
     "url": "https://www.kofc109.com/contra", "town": "Arlington", "venue": "kofc-arlington",
     "about": "Monthly contra dance.", "updated": "August 2025",
     "sessions": [{"rule": "2SU", "when": "2nd Sundays", "start": "18:00", "end": "21:00"}]},
    {"name": "BIDA Sunday Contras", "styles": ["contra"], "sponsor": "Boston Intergenerational Dance Advocates",
     "url": "http://bidadance.org", "town": "Cambridge (Porter Square)", "venue": "masonic", "updated": "2024",
     "sessions": [{"rule": "1SU 3SU", "when": "1st and 3rd Sundays, and some 5th Sundays", "start": "19:00", "end": "22:30",
                   "source": {**BIDA, "match": r"^BIDA (?!Afternoon)[^:]*Contra Dance(?! Weekend)"}},
                  {"rule": "4SU", "when": "4th Sunday afternoons", "start": "16:00", "end": "19:30",
                   "source": {**BIDA, "match": r"^BIDA Afternoon Contra Dance"}}]},
    {"name": "Carlisle Contra Dance", "styles": ["contra"],
     "url": "http://www.configular.com/dance/carlisle/index.html", "town": "Carlisle", "venue": "carlisle-uu",
     "about": "Potluck 6:30–8pm, dancing 8–10pm.", "updated": "2024",
     "sessions": [{"rule": "2FR", "when": "2nd Fridays, October–June", "months": (10, 6),
                   "start": "18:30", "end": "22:00"}]},
    {"name": "Monday Contras", "styles": ["contra"],
     "url": "http://www.mondaycontras.com", "town": "Concord", "venue": "scout-house", "updated": "2026",
     "sessions": [{"rule": "2MO 4MO", "when": "2nd, 4th and 5th Mondays",
                   "start": "19:30", "end": "22:30",
                   "source": {"kind": "ics", "match": r"Monday ?Contras", "name": "Monday Contras’ calendar",
                              "url": "https://calendar.google.com/calendar/ical/mondaycontras.com_926irfb6qbpig87t0hvu5ga7gc%40group.calendar.google.com/public/basic.ics",
                              "link": "http://www.mondaycontras.com"}}]},
    {"name": "NEFFA Thursday Contras", "styles": ["contra"], "sponsor": "NEFFA",
     "url": "https://www.neffa.org/thursday-contras/", "town": "Concord", "venue": "scout-house", "updated": "2024",
     "about": "Introductory workshop at 7:10pm.",
     "sessions": [{"rule": "1TH 3TH", "when": "1st and 3rd Thursdays", "start": "19:30", "end": "22:00",
                   "source": {"kind": "ics", "url": "https://www.neffa.org/events.ics", "match": r"^Thursday Contra",
                              "name": "NEFFA’s calendar", "link": "https://www.neffa.org/events/"}}]},
    {"name": "Cape Ann Contra Dance", "styles": ["contra"],
     "url": "https://www.facebook.com/CapeAnnContraDance", "town": "Gloucester", "venue": "gloucester-baptist",
     "about": "Instruction at 6:30, dance at 7pm.", "updated": "2024",
     "sessions": [{"day": "SU", "when": "Selected Sundays", "start": "18:30"}]},
    {"name": "Boston Gender Free Contra Dance", "styles": ["contra"], "sponsor": "Lavender Country and Folk Dancers",
     "url": "http://lcfd.org/jp/", "town": "Jamaica Plain", "venue": "jp-first", "updated": "2024",
     "sessions": [{"rule": "2SA 4SA", "when": "Usually 2nd and 4th Saturdays, September–July", "months": (9, 7),
                   "start": "19:30", "end": "22:30"}]},
    {"name": "Roaring Jelly Contras", "styles": ["contra"],
     "url": "http://roaringjelly.org", "town": "Lexington", "venue": "lexington-fp", "updated": "2024",
     "sessions": [{"rule": "3FR", "when": "Most 3rd Fridays, September–May", "months": (9, 5),
                   "start": "19:30", "end": "22:30",
                   "source": {"kind": "page", "parser": "roaring_jelly", "url": "http://roaringjelly.org/index.cgi",
                              "name": "Roaring Jelly’s schedule"}}]},

    # ---------------- Scandinavian ----------------
    {"name": "Scandinavian Sundays", "styles": ["scandinavian"], "sponsor": "Folk Arts Center / Scandia Boston",
     "url": "https://www.facone.org/programs/scandinavian-sundays-dance.html", "town": "Arlington",
     "venue": "our-saviour",
     "about": "Couple turning dances to live music.", "updated": "October 2026",
     "sessions": [{"day": "SU", "when": "Sundays, once a month", "start": "15:30", "end": "18:30",
                   "feed": "scandia"}]},

    # ---------------- Scottish Country ----------------
    {"name": "RSCDS Boston: Nashua Class", "styles": ["scottish"],
     "url": "https://rscdsboston.org/class-massachusetts.html", "town": "North Chelmsford", "venue": "chelmsford",
     "updated": "2024",
     "sessions": [{"rule": "1FR", "when": "1st Fridays, year-round", "start": "19:00", "end": "21:00"}]},
    {"name": "RSCDS Boston: Salem Class", "styles": ["scottish"],
     "url": "https://rscdsboston.org/class-massachusetts.html", "town": "Salem", "venue": "salem-uu",
     "about": "Beginners at 7:30pm.", "updated": "2024",
     "sessions": [{"rule": "TH", "when": "Thursdays, year-round", "start": "20:00"}]},
    {"name": "RSCDS Boston: Stow Class", "styles": ["scottish"],
     "url": "https://rscdsboston.org/class-massachusetts.html", "town": "Stow", "venue": "stow",
     "about": "Children 7–7:30pm; adult beginners 7:30–8pm.", "updated": "2024",
     "sessions": [{"rule": "2FR 4FR", "when": "2nd and 4th Fridays, September–June", "months": (9, 6),
                   "start": "19:30", "end": "22:30"}]},
    {"name": "RSCDS Boston: Cambridge Class", "styles": ["scottish"],
     "url": "https://rscdsboston.org/class-cambridge.html", "town": "Watertown", "venue": "can-am",
     "updated": "2024",
     "sessions": [{"rule": "MO", "when": "Most Mondays", "start": "19:45", "end": "22:15"}]},

    # ---------------- Swing, Vintage, Waltz ----------------
    {"name": "Mostly Waltz for Boston", "styles": ["vintage"], "sponsor": "Folk Arts Center",
     "url": "https://www.facone.org/programs/mostly-waltz.html", "town": "Concord", "venue": "scout-house",
     "updated": "2024",
     "sessions": [{"day": "SU", "when": "Sundays, monthly, September–May", "months": (9, 5),
                   "start": "14:00", "end": "17:30", "feed": "waltz"}]},
    {"name": "The Footwork & Frolick Society", "styles": ["vintage"],
     "url": "https://www.footworkandfrolick.org/", "town": "Groton", "venue": "groton-grange",
     "about": "Monthly classes, and special events in central Massachusetts.", "updated": "2026",
     "sessions": [{"rule": "1SA", "when": "1st Saturdays", "start": "16:30"}]},
    # No regular schedule: listed under their style only, without calendar buttons.
    {"name": "Victorian Ball", "styles": ["vintage"], "sponsor": "Folk Arts Center",
     "url": "https://www.facone.org/programs/victorian-ball.html", "town": "Berlin", "venue": "berlin",
     "about": "Afternoon dance lesson and Victorian-era ball, usually in March.", "updated": "2026",
     "sessions": []},
    {"name": "Commonwealth Vintage Dancers", "styles": ["vintage"],
     "url": "http://www.vintagedancers.org", "town": "Eastern Massachusetts", "venue": None,
     "about": "Various classes and special events.", "updated": "2024", "sessions": []},
    {"name": "DanceNet: Swing Dancing in Boston and Beyond", "styles": ["vintage"],
     "url": "http://www.havetodance.com/index.html", "town": "Greater Boston and New England", "venue": None,
     "about": "Swing dance listings.", "updated": "2024", "sessions": []},
]
