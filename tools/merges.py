"""Labs that share one page: each merged lab is a page with tabs, one tab per original lab.

The original lab files keep their names and still work on their own (add ?stay to the address), but
opened directly they forward to their tab here, so every old link keeps working. Read by build_site.py
(builds the merged pages, forwards, menu) and tools/make_index.py (one home-page card per merged lab).

Each entry: (merged page, title, one line for the header and the home-page card, [(original lab, tab name)]).
"""

MERGES = [
    ("moon.html", "The Moon: India's landings and every other",
     "Fly Chandrayaan-3's 40 days and land it yourself, plan Chandrayaan-4's trip to bring Moon rock home, "
     "and turn a globe of every landing since 1966.",
     [("chandrayaan-3.html", "Chandrayaan-3"), ("chandrayaan-4.html", "Chandrayaan-4"), ("moon-sites.html", "Every landing site")]),
    ("mars.html", "Mars: get there, land, stay",
     "The time and season at the rovers right now, the seven minutes of landing, a real launch window there "
     "and back, and a colony that has to feed itself.",
     [("mars-now.html", "Mars now"), ("mars-landing-lab.html", "Landing"), ("mars-campaign.html", "There and back"),
      ("mars-colony.html", "Colony")]),
    ("launches.html", "Rocket launches: India's and the world's",
     "Every Indian orbital launch since 1979 with its failures and comebacks, and every launch on Earth live, "
     "with a countdown to the next.",
     [("isro-launches.html", "ISRO launches"), ("launch-watch.html", "Launches now")]),
    ("navic.html", "NavIC: India's own GPS",
     "How a receiver works out where you are, step by step, and the quality map of India's navigation "
     "satellites across the region.",
     [("satnav-lab.html", "How it finds you"), ("navic-lab.html", "The NavIC system")]),
    ("aditya-l1-lagrange.html", "Aditya-L1 and the balance points",
     "The five places where the Sun's and Earth's pulls balance, and why India parked its Sun observatory "
     "at one of them.",
     [("aditya-l1.html", "Aditya-L1"), ("lagrange-lab.html", "Lagrange points")]),
    ("black-holes.html", "Black holes",
     "A black hole drawn from general relativity, the real ones we know, and how eight radio dishes became "
     "one Earth-sized camera to photograph two of them.",
     [("black-hole-lab.html", "Black holes and wormholes"), ("eht-lab.html", "Photographing one")]),
    ("live-earth.html", "Live Earth: quakes, fires, rivers and sea",
     "Earthquakes near you, fire hot spots seen from space, your river's level today and the waves off "
     "your nearest beach, from public data.",
     [("quakes.html", "Earthquakes"), ("fires.html", "Fire and smoke"), ("rivers.html", "Rivers"), ("sea.html", "Coast and sea")]),
    ("weather-outdoors.html", "Weather and the best hour outside",
     "Your city's weather now and for 16 days, how today compares with the past, and the kindest hour to "
     "walk, run or play outside.",
     [("weather.html", "Weather and climate"), ("outdoors.html", "Best hour outdoors")]),
    ("discoveries.html", "Do what they did: ten great discoveries",
     "Redo ten discoveries yourself with a stick, binoculars and today's real sky, from Eratosthenes "
     "measuring the Earth to Einstein's clocks.",
     [("eratosthenes.html", "Eratosthenes"), ("jupiter-moons.html", "Galileo"), ("bhaskara.html", "Bhaskara"),
      ("newton.html", "Newton"), ("einstein.html", "Einstein"), ("saha.html", "Saha"),
      ("chandrasekhar.html", "Chandrasekhar"), ("sky-colour.html", "Sky colour"), ("hubble.html", "Galaxy distances"),
      ("precession.html", "Precession")]),
    ("indian-astronomy-vedas.html", "Indian astronomy, from the Vedas on",
     "3,000 years of Indian astronomy on one map and timeline, and the four Vedas with their six limbs, "
     "all connected.",
     [("indian-astronomy.html", "Through time"), ("vedas.html", "The Vedas mapped")]),
    ("old-records.html", "Old books, ancient numbers",
     "Old Indian and Chinese records tested against modern science, and a flight to Mars on the ancient "
     "astronomers' own planet numbers.",
     [("clues-in-old-books.html", "Clues in old books"), ("starship-through-time.html", "Starship through time")]),
    ("astrology.html", "Your space birthday and kundli",
     "A whole life in space terms from a date of birth, and a precise janma kundli checked against NASA.",
     [("born.html", "Space birthday"), ("kundli.html", "Kundli")]),
    ("personality.html", "Know yourself, and test the readings",
     "The Big Five personality questionnaire psychologists use, and Forer's 1948 experiment on why "
     "vague readings feel so right.",
     [("know-yourself.html", "Big Five"), ("reading-test.html", "The reading test")]),
    ("teachers.html", "For teachers",
     "Which lab fits which NCERT chapter with ready lesson plans, printable worksheets with answers, and a "
     "90-minute National Space Day event kit.",
     [("schools.html", "Lesson plans"), ("worksheets.html", "Worksheets"), ("space-day.html", "Space Day kit")]),
]

# Hindi pages were removed on 7 December 2026; their old addresses forward to the English page.
HINDI_GONE = {f"{p}.hi.html": f"{p}.html" for p in [
    "asteroid-watch", "chandrayaan-3", "eclipse-lab", "gaganyaan-lab", "isro-launches", "iss-life", "kundli",
    "launch-watch", "mangalyaan", "meteor-showers", "moon-sites", "navic-lab", "rocket-lab", "solar-system-lab", "tonight"]}
HINDI_GONE["aaj.html"] = "me.html"

PART_OF = {part: hub for hub, _, _, parts in MERGES for part, _ in parts}
HUBS = {hub for hub, *_ in MERGES}


def slug(part: str) -> str:
    return part[:-5]


def href_for(fname: str) -> str:
    """Where a link to this page should point now."""
    return f"{PART_OF[fname]}#{slug(fname)}" if fname in PART_OF else fname
