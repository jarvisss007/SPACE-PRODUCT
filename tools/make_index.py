"""Generate Golapada's home page (index.html) from one list of labs.

Add a lab: add a line to LABS (file, title, one line, use cases, school topics, accent colour),
add it to PAGES and one NAV_GROUPS group in build_site.py,
then run  py tools/make_index.py  and  py build_site.py.
"""
from pathlib import Path
import html, sys, json

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "index.html"
# file, title, one line, use cases, school topics, accent
LABS = [
 ("tonight.html","Tonight's Sky","What you can see tonight with your own eyes: the planets and where to look, the Moon, the space station passing over, constellation lines on the sky map, and a stargazing score from the cloud forecast.","tonight","night",'#9db8ff'),
 ("passport.html","Sky Passport","A stamp book for the real sky: thirty sights, from tonight's Moon to Jupiter's moons, a meteor, an eclipse or the Milky Way. Tap \"I saw it\" to ink a stamp. On your honour, kept only on your phone.","tonight learn","night",'#ffd27a'),
 ("riddle.html","Sky Riddle","One sky riddle a day, the same for everyone: five true clues, hardest first, worked out from real star data and tonight's sky over your town. Keep a streak, share your score, then go and find it.","tonight learn","night",'#9ee7ff'),
 ("postcard.html","Sky Postcard","Tonight's real sky over your town as a keepsake, or A night to remember: the exact sky over a birth, a wedding or a first night home, any date from 1800 to 2200. Five styles, print-ready poster files.","tonight learn","night",'#e8c46a'),
 ("moon-diary.html","Moon Diary","Tonight's real Moon over your town, then one tap: I saw it. Your nights fill a ring of moons at their true phases, new Moon to new Moon, with streaks, a Moon year and a poster to keep. Kept only on your phone.","tonight learn","night",'#f6eed6'),
 ("sky-music.html","Sky Music","Hear tonight's real sky over your town: a line sweeps the sky and every star it crosses plays a note, high for hot blue stars, low for cool orange ones. Planets ring like bells, the Moon hums. Five scales, a constellation solo.","tonight explore","night light",'#9ee7ff'),
 ("my-sky.html","Draw Your Own Constellation","Join real stars into a picture of your own, name it and give it a story. See when it rises over your town and which way to look, learn what its stars are, and keep it as a card.","tonight learn","night",'#ffd979'),
 ("orbit-art.html","Orbit Art","Pick two planets and join them with a line every few days as they really move: Earth and Venus draw a five-petal rose, Jupiter and Saturn a slow triangle. Watch Mars loop in our sky, start from your birthday, save it as art. A new pattern every day.","learn explore","orbits",'#ffb347'),
 ("light-mail.html","Light Mail","Send a message at the speed of light and watch it pass the Moon, the Sun, Mars, Voyager 1 and the stars, with live countdowns. Your letters stay on your phone; come back to see how far they have gone. Plus your birthday stars: the light you see from them tonight set off the year you were born.","tonight learn","light",'#ffe9a8'),
 ("sundial.html","Make Your Own Sundial","A real sundial made for your own town: watch its shadow live, see why it runs minutes ahead of or behind your phone through the year, then print the dial, cut and fold the gnomon and set it in the Sun. Horizontal or a simpler equatorial one for kids; plus the giant stone sundial at Jaipur.","learn explore india","maths light",'#ffd27a'),
 ("time-capsule.html","Sky Time Capsule","Write a note to your future self and seal it until a real sky event: the next full moon, your birthday, a meteor peak, Mars at opposition, an eclipse from your town, Halley's return in 2061. Glowing jars count down; opening one shows the sky the night you wrote it beside the sky now. Kept only on your phone.","tonight learn","night",'#ffe9a8'),
 ("cosmic-calendar.html","The Cosmic Calendar","All 13.8 billion years squeezed into one calendar year: the Big Bang at midnight on 1 January, the Sun in September, dinosaurs at Christmas, people in the last minutes. Every real day shows a different moment of cosmic history, with a live cosmic clock. Zoom into the last second, see your life as a sliver of it, save a poster.","learn explore","maths",'#b9a7ff'),
 ("sky-year.html","Your Sky Year","The whole year's sky over your town on one wheel: every full Moon with its old names and Purnima, the eclipses you can see, meteor showers, planets at their best, solstices and the first sunrise. Tap any for where to look, count down to the next, save a poster, add them to your calendar.","tonight learn","night",'#9ee7ff'),
 ("sky-guide.html","Sky Guide","Hold up your phone and the real sky appears where you point: stars, planets, the Moon at its true phase, every one named. Or take a ten-minute spoken Sky Walk round tonight's sky, with heights in fists and hand spans.","tonight learn","night",'#9ee7ff'),
 ("star-party.html","Star Party Kit","Host a sky evening for a class, a family or a temple group: pick the best night by the Moon and the planets, then print a poster, a minute-by-minute plan for the host, a sky map, a Moon page, a kids' worksheet and a checklist, all worked out for your place.","tonight learn","night",'#ffb86b'),
 ("sky-games.html","Sky Games","Two games from the real night sky. Sky Bingo deals a card from what is really up over your town tonight: tap to stamp, five in a row wins, share the four-letter code so the family plays one card, or print four. Flashcards teach the constellations and bright stars a few minutes a day.","tonight learn","night",'#ff9ec4'),
 ("my-year.html","Your Year in the Sky","Your year with the sky as a story, card by card: the Moons you saw, your passport stamps, the constellations you drew, riddles, letters and capsules, then what the sky did over your town. Save each card or one poster. Made only from what this phone saved.","tonight learn","night",'#e8c46a'),
 ("science-mission.html","Tonight's Science Mission","One real observation a night, picked for your sky: count stars for light pollution like Globe at Night, count meteors like the International Meteor Organization, or judge a variable star like AAVSO observers. Your logbook stays on your phone; sharing with the real project is your choice.","tonight learn","night",'#9ee7ff'),
 ("pulsar.html","Find the Pulsar","Be Jocelyn Bell Burnell in 1967: spot the scruff on a scrolling paper chart, speed it up, measure the beat, then hear real pulsars tick and hum.","learn","light",'#c9b6ff'),
 ("window.html","Astronaut's Window","Where the Space Station is right now, what its window looks down on, day or night, and when it next flies over you. Ends with a zoom out to the Pale Blue Dot.","tonight learn","orbits",'#8fd3ff'),
 ("see-a-launch.html","See a Launch from Your Yard","Can I see it from here? The next launches for your place, from Vandenberg, Cape Canaveral or Sriharikota: where to look, how high, how long after lift-off, and whether the twilight jellyfish will glow.","mission tonight","motion",'#ffb36b'),
 ("line-up.html","Moon Behind a Landmark","Find the evening the full Moon rises right behind a hill, tower or temple, drawn to scale, and where to stand for the photo. Your spots stay on your phone; no maps are loaded.","tonight learn","light",'#f3e7b8'),
 ("solar-walk.html","The Solar System in Your Town","Shrink the Sun to a grapefruit and walk to every planet from your own front door, in today's true directions. Printable signs for a school or family walk.","learn explore","orbits",'#9fd6a8'),
 ("stars.html","Connect the Stars","Tap star to star on the real sky to draw Orion, the Great Bear or any of the 88 constellations, compare with the usual figure, see which are up tonight, and invent and save your own.","tonight learn","night",'#74c7ff'),
 ("earth-from-above.html","Earth from Above","Today's photographs of the whole sunlit Earth from NASA's camera 1.5 million km away. Spin the day and find India.","tonight explore","",'#6ec3ff'),
 ("space-weather.html","Space Weather Now","Live from NOAA and NASA: the Sun right now, solar flares, the solar wind and storm levels, plus a storm launcher that predicts when a solar cloud hits Earth.","tonight explore learn india","energy",'#ffb347'),
    ("meteor-showers.html","Meteor Showers","The next showers from your city, hour by hour with the Moon, and each shower's date worked out from its parent comet's orbit.","tonight learn","night orbits",'#9ee7ff'),
    ("asteroid-watch.html","Asteroid Watch","Asteroids passing Earth this month, fireballs over the planet and NASA's impact-risk list, refreshed daily from JPL, with Apophis 2029 and India's Lonar crater.","tonight explore learn india","energy motion",'#c9a27e'),
    ("eclipse-lab.html","Eclipse Lab","Solar eclipses from your city to the second, from NASA's own numbers: the 2027 total eclipse, the 18-year Saros family, and the story from Rahu and Aryabhata to Aditya-L1.","tonight learn india ancient","night light",'#ffe3a3'),
    ("isro-launches.html","ISRO Launches","Every Indian orbital launch since 1979 on one chart: the failures, the comebacks, what flies next, and the road from a church in Thumba to Gaganyaan.","india mission learn","motion orbits",'#ff9933'),
    ("launch-watch.html","Launch Watch","Every rocket launch on Earth, live: a countdown to the next one, what just flew, this year by country, and why the world's spaceports sit near the equator.","tonight mission india learn","motion orbits",'#ffa24a'),
 ("satellite-watch.html","Satellite Watch","The space stations, Hubble, NavIC and the brightest satellites live on a world map, and when each one passes over your city.","tonight india","orbits",'#7ee0c8'),
    ("gaganyaan-lab.html","Gaganyaan Lab","India's crew capsule: escape a failing rocket, orbit at 400 km and splash down under parachutes, checked against ISRO's 2018 and 2023 abort tests.","mission india learn","motion gravity orbits",'#ff9a3c'),
 ("chandrayaan-3.html","Chandrayaan-3 Moon Lab","India's 40-day road to the Moon flown again from ISRO's own orbit reports, then land Vikram yourself with four 800 N engines.","mission india","gravity orbits",'#ff9933'),
 ("mangalyaan.html","Mangalyaan Mars Lab","ISRO's Mars Orbiter Mission rebuilt from its burn log, with every engine burn's length predicted and a launch-window chart.","mission india","orbits",'#e0774a'),
 ("navic-lab.html","NavIC Lab","India's own GPS: how a receiver finds its position, the quality map across the region, and why three working satellites meant no fix.","india learn","orbits",'#ff9933'),
("satnav-lab.html","How NavIC Finds You","Step through how satellite distances pin down a place and why the clock needs a 4th satellite, then drag a phone across India while the page solves its position from NavIC's four working satellites.","learn india","orbits",'#ff9933'),
("chandrayaan-4.html","Chandrayaan-4: Bring the Moon Home","Plan ISRO's Moon sample return: pick a south-pole site, step through two launches and two dockings, balance the fuel with the rocket equation, and feel the 11 km/s ride home.","mission","orbits",'#ff9933'),
("aditya-l1.html","Aditya-L1: Watching the Sun","Why India's Sun observatory sits at L1: a Sun that never sets, about an hour's warning of solar storms, its halo orbit drawn to scale and its seven instruments.","mission learn india","orbits",'#ffb347'),
 ("lagrange-lab.html","Lagrange Point Lab","The five balance points of the Sun and Earth, which ones hold a spacecraft, and Aditya-L1's halo orbit computed to its real period.","india learn","gravity orbits",'#ffc24a'),
 ("space-debris-lab.html","Space Debris Lab","Break up a satellite and watch the pieces fall: Mission Shakti at 283 km against a collision at 789 km, where junk stays for decades.","india learn","energy orbits",'#ff8f6b'),
 ("rocket-lab.html","Rocket Lab","Build a rocket from real engines, from Raptor and the F-1 to ISRO's Vikas and CE-20, and see whether it reaches orbit, the Moon or Mars.","mission learn india","motion",'#ff7a5c'),
 ("starship-catch.html","Starship Catch","Fly a Starship launch and catch the booster on the tower arms, with hot staging, failure modes and a manual landing.","mission","motion",'#ffa24a'),
 ("mars-landing-lab.html","Mars Landing Lab","The seven minutes from 5.8 km/s to standing still on Mars: heat shield, supersonic parachute and a sky crane you fly.","mission learn","energy motion",'#e0774a'),
 ("mars-campaign.html","Mars Campaign","Refuel a ship in orbit with tanker flights, pick a real launch window and fly to the Moon or Mars and home again.","mission","orbits",'#e0774a'),
 ("reentry-lab.html","Re-entry Lab","Bring Apollo, Orion, Gaganyaan, Soyuz or Stardust home through the air without skipping off or burning up.","mission learn india","energy motion",'#ff7a3c'),
 ("gravity-assist-lab.html","Gravity Assist Lab","How Voyager borrowed speed from Jupiter and Saturn, re-derived from planet positions, and when the next grand tour is possible.","learn explore","motion orbits",'#e8c46a'),
 ("ion-engine-lab.html","Ion Engine Lab","How NASA's Dawn went further than any spacecraft before it on a push the weight of a sheet of paper.","learn","motion",'#7fb2ff'),
 ("touch-the-sun.html","Touch the Sun","Why the Sun is the hardest place to reach, and Parker Solar Probe's seven Venus flybys up to 192 km/s.","learn mission","gravity orbits",'#ffb347'),
 ("one-sky-lab.html","One Sky Lab","What if every space agency worked as one? Shared deep-space dishes, all six navigation systems live over your city, a Mars trip nearly five times lighter, and one Moon base instead of two.","explore india learn","orbits energy",'#7fe0ff'),
 ("planetary-defense-lab.html","Planetary Defense Lab","NASA's DART asteroid hit re-measured from its orbit, then plan the deflection of an asteroid headed for Earth.","learn explore","motion",'#c9a27e'),
 ("telescope-lab.html","Telescope Lab","How sharp Hubble, Webb, AstroSat and your eye can see, what each can make out on the Moon and Mars, and why Webb is kept so cold.","learn explore","light",'#d8b4ff'),
 ("voyager-now.html","Voyager Now","Where both Voyagers are as you read this, how long a message takes to reach them, and their fading power.","explore","orbits",'#e8c46a'),
 ("solar-system-lab.html","Solar System Lab","Every planet and big moon with NASA's numbers, an orrery from 499 CE to 2100, and landing trials on each world.","explore learn","night gravity",'#74c7ff'),
 ("milky-way-atlas.html","Milky Way Atlas","One zoom from the planets through the nearest stars to the whole galaxy and Andromeda, with travel times.","explore","night",'#b6a4ff'),
 ("exoplanet-explorer.html","Exoplanet Explorer","All of the confirmed planets around other stars, a transit you can watch, and the rocky worlds with Earth-like light.","explore","light",'#5fd6c4'),
 ("black-hole-lab.html","Black Hole and Wormhole Lab","A black hole drawn from general relativity, the real ones we know, and what a wormhole would need.","explore","gravity light",'#ffb347'),
 ("spacecraft-archive.html","Spacecraft Archive","Every solar system mission since Sputnik on a clickable timeline, with the firsts and NASA's own pictures.","explore india","",'#e8c46a'),
 ("me.html","My Space","Your own daily space page: sunrise and sunset for your city, the Moon, tonight's planets, today's panchang and Rahu kaal, your numerology day and dasha, and what's coming up for you.","tonight explore india","",'#74c7ff'),
 ("weather.html","Weather and Climate","Your city's weather now with the live satellite picture, 48 hours and 16 days with where the models disagree, the last 30 days against normal, this date since 1940, warming stripes, records, monsoon rain, projections to 2050, and the space weather that reaches GPS.","tonight explore india","",'#5aa9ff'),
 ("born.html","Your Space Birthday","Type in a date of birth and get a whole life in space terms: distance travelled round the Sun, age on every planet, the Moon and birthday star, satellites and planets known then and now, every ISRO launch and space first since, that date in space history, and what numerology and astrology traditionally say.","explore india","",'#e8c46a'),
 ("facts.html","Space in Numbers","The facts, counted fresh every day: this year's rocket launches by country and rocket, every ISRO launch since 1979, the planets found around other stars, and this week's asteroid passes.","explore india","",'#74c7ff'),
 ("space-day.html","National Space Day Kit","A ready-to-run 90-minute event for 23 August: run sheet, full-screen show mode with labs and quiz rounds, team scores and printable certificates.","learn india","",'#ff9933'),
 ("schools.html","Golapada for Schools","For teachers: which lab fits which NCERT chapter, ten ready 40-minute lesson plans with answers, and an offline download.","learn","",'#5fd6a0'),
 ("worksheets.html","Worksheets","Printable worksheets for ten school topics, from gravity and light to stars, the calendar and our living planet, each question tied to a lab, with a teacher answer key.","learn","",'#a8e6a1'),
    ("kundli.html","Kundli Lab","A precise janma kundli in North and South Indian styles, checked against NASA: lagna, rashis, nakshatras, panchang, dashas and the real sky at birth, with honest border warnings and no predictions.","india ancient learn","night maths",'#ff9933'),
    ("know-yourself.html","Know Yourself","The Big Five personality questionnaire psychologists use: fifty public-domain statements, scored privately in your browser.","learn","",'#5fd6c4'),
    ("reading-test.html","The Reading Test","Take Forer's famous 1948 experiment yourself: a personal reading that feels uncannily right, and why it does.","learn","",'#b6a4ff'),
    ("mars-colony.html","Mars Colony Simulator","Run a mission from lift-off, orbital refuelling and a Moon test to a Mars colony that makes its own air, water, food and fuel, using real published numbers.","mission learn india","orbits energy",'#e2683c'),
    ("mars-now.html","Mars Now","The time, season and sol at the Perseverance and Curiosity rover sites right now, plus how far away Mars is and how long a radio signal takes to get there.","explore learn","orbits",'#e2683c'),
    ("iss-life.html","Life on the ISS","Live through one day on the space station: 16 sunrises, 2½ hours of exercise, 98% recycled water, and the physics that keeps it up.","mission learn india","orbits",'#74c7ff'),
    ("eht-lab.html","Photographing a Black Hole","How eight radio dishes became one Earth-sized telescope to image M87* and Sgr A*: work out the sharpness, check the ring size with Einstein's formula, and see why the data flew on hard drives.","explore learn","light",'#ff9933'),
    ("comets.html","Comets","Play seven famous comets along their real orbits, from Halley to the interstellar 3I/ATLAS, and see why the tail grows near the Sun.","explore learn ancient","orbits",'#5fd0e8'),
    ("moon-sites.html","Moon Landing Sites","Every soft landing and crash on the Moon since 1966 on one globe you can turn, including the far side, with a tool to measure distances between sites.","india mission learn","maths",'#b4b6ba'),
    ("space-startups.html","India's Space Startups","Skyroot, Agnikul, Pixxel, Digantara, GalaxEye and more: who builds, launches and watches, what has really flown, the money going in, and the road to $44 billion by 2033.","india","",'#ff9933'),
 ("eratosthenes.html","Measure the Earth","Do what Eratosthenes did: your noon shadow today, your city's Zero Shadow Days, and the size of the whole Earth from two shadows in two cities. Just a stick and a ruler.","learn india","maths",'#ffd27a'),
 ("jupiter-moons.html","Jupiter's Moons","Redo three discoveries with Jupiter's moons: sketch them night by night like Galileo, time them to find Kepler's law and weigh Jupiter, then catch light running late like Rømer and work out its speed.","tonight learn","night",'#f0d7a8'),
 ("bhaskara.html","Bhāskarāchārya","Shrink the time step and watch Mars's measured speed close in on its speed at an instant, zero where it turns back in its real 2027 loop over Leo. Then solve six Līlāvatī puzzles from the 1817 translation.","ancient india learn","maths night",'#e8c46a'),
 ("newton.html","Newton's Cannonball","Fire a cannonball from a mountain until it orbits, check Newton's rule against the ISS and a geostationary satellite, prove the Moon is falling like an apple, and weigh the whole Earth with two numbers.","learn explore","maths",'#74c7ff'),
 ("einstein.html","Einstein in Your Pocket","Work out why GPS and NavIC satellite clocks gain 38 microseconds a day, find the height where relativity cancels, compute Mercury's extra 43″, and test the 1919 eclipse's bent starlight.","learn explore india","maths",'#b6a4ff'),
 ("saha.html","Saha's Star Thermometer","Slide a star's temperature to see its colour, then find the heat where hydrogen's lines blaze brightest, as Meghnad Saha's 1920 equation showed, and learn how Cecilia Payne used it to find stars are mostly hydrogen.","learn india","light",'#ffb36b'),
 ("chandrasekhar.html","Chandrasekhar's Limit","In 1930, aged 19, on a ship to England, Chandrasekhar found that dead stars have a weight limit. Rebuild his white-dwarf curve on your phone, watch the radius shrink to zero near 1.46 Suns, and check it against Sirius B.","learn india explore","gravity",'#b6c8ff'),
 ("sky-colour.html","Why the Sky Is Blue","Slide through the colours as Rayleigh did, see today's sunset colours for your city from real atmospheric physics, and follow C. V. Raman from a 1921 voyage to the Nobel-winning Raman effect.","learn india tonight","light",'#74c7ff'),
 ("hubble.html","How Far Is a Galaxy?","Fold a pulsing star's light curve to find its period, turn it into a distance as Henrietta Leavitt showed, redraw Hubble's 1929 plot with his own numbers and today's, then work out the universe's rough age.","learn explore","light maths",'#d8b4ff'),
 ("precession.html","The Wobbling Earth","Earth's axis wobbles once every 25,800 years. Watch the pole drift from Thuban to Polaris to Vega, redo Hipparchus's discovery, and see why Indian and Western zodiacs now differ by 24°.","ancient india learn","night",'#e8c46a'),
 ("quakes.html","Earthquake Watch","Earthquakes near your place in the last day, week or month: how strong, how deep, how far, and whether you might have felt them. Plus the world's biggest this month, magnitude made plain, and what to do when shaking starts.","explore india","",'#ff8f6b'),
 ("outdoors.html","Best Hour Outdoors","When are air, Sun and heat kindest today and tomorrow? Hourly scores for walking, running and children's play, with AQI, UV, wet-bulb heat stress and a clear rest-in-the-shade signal.","tonight explore india","",'#7ee0a0'),
 ("fires.html","Fire and Smoke from Space","See the fire hot spots NASA's VIIRS satellites found near you on their own photo of the newest pass and the day before, plus a three-day smoke, haze and dust outlook, and why a hot spot is not always a wildfire.","explore india","",'#ff7a3c'),
 ("rivers.html","Rivers and Floods","Is your river higher or lower than usual today? Live flow for the Ganga, Brahmaputra, Godavari and more, the next 30 days with honest forecast spread, and the monsoon's shape. A global model, not an official warning.","explore india","",'#5aa9ff'),
 ("sea.html","Coast and Sea","Waves off 15 beaches in India, California, Sydney and Brighton, now and for 7 days: swell and wind waves explained, sea temperature against recent years, a cautious swimming reading, and links to official warnings.","explore india","",'#5fd0e8'),
 ("aryabhata-lab.html","Aryabhata Lab","Aryabhata's spinning Earth, value of π and table of sines, implemented from his verses and put to work on space problems.","ancient india learn","maths night",'#e8c46a'),
 ("vedas.html","The Vedas, Mapped","All four Vedas on one connected map: every Samhita, Brahmana, Aranyaka and Upanishad, the six limbs, the teachers, the great sayings, and the sky and calendar passages you can check in the labs.","ancient india learn","",'#ff9f5a'),
 ("indian-astronomy.html","Indian Astronomy Through Time","3,000 years on one map: Lagadha's calendar, Aryabhata, Brahmagupta's zero, the Kerala school, Jai Singh's stone sundials, Kodaikanal and today's missions, with how close the old numbers came.","ancient india learn","maths night",'#e8c46a'),
 ("nalanda.html","Nalanda","A working rebuild of Nalanda's water clock from an eyewitness account, and the manuscripts that survived.","ancient india","maths",'#c4623f'),
 ("starship-through-time.html","Starship Through Time","Hand a spacecraft to Aryabhata or Brahmagupta and fly to Mars on their own planetary numbers.","ancient india","orbits",'#e8c46a'),
 ("clues-in-old-books.html","Clues in Old Books","Old Indian and Chinese records tested against modern science: planet gatherings, ancient eclipses and a supernova.","ancient india","night",'#e8c46a'),
]
USES = [("all","Everything"),("tonight","Look up tonight"),("learn","Learn a topic"),("mission","Fly a mission"),("india","India in space"),("explore","Explore the universe"),("ancient","Ancient astronomy")]
TOPICS = [
 ("gravity","Gravitation","Why things fall, why the Moon stays up, and how far a planet's pull reaches. A core topic in Class 11 physics (the new Class 9 book, Exploration, leaves it out)."),
 ("orbits","Satellites and orbits","Orbital speed, escape speed, geostationary orbits and how satellites find your position."),
 ("motion","Laws of motion and momentum","Newton's laws in action: rockets, collisions with asteroids, and stealing speed from a planet. Class 9 and Class 11 physics."),
 ("energy","Energy, drag and heat","Where a spacecraft's energy goes when air slows it down, and why re-entry is so hot."),
 ("light","Light and telescopes","Diffraction, how sharp a telescope can see, and the glow of warm objects."),
 ("night","The night sky and the solar system","The planets, the Moon's phases and finding your way around the sky."),
 ("maths","Mathematics from history","π, the sine and big numbers from Aryabhata's and Nalanda's India."),
]
# Labs that share one page with tabs (tools/merges.py) get one card: the merged lab's own line, every
# use and school topic of its tabs, the first tab's colour. TITLE_ALL keeps each tab's own title for the paths.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from merges import MERGES, PART_OF
TITLE_ALL = {f: t for f, t, *_ in LABS}
_merged, _done = [], set()
for _f, _t, _d, _u, _tp, _c in LABS:
    if _f not in PART_OF:
        _merged.append((_f, _t, _d, _u, _tp, _c)); continue
    _hub = PART_OF[_f]
    if _hub in _done:
        continue
    _done.add(_hub)
    _, _ht, _hl, _parts = next(m for m in MERGES if m[0] == _hub)
    _rows = [r for r in LABS if r[0] in {pf for pf, _ in _parts}]
    _uses = " ".join(dict.fromkeys(w for r in _rows for w in r[3].split()))
    _tops = " ".join(dict.fromkeys(w for r in _rows for w in r[4].split()))
    _merged.append((_hub, _ht, _hl, _uses, _tops, _c))
LABS = _merged
WS = {'gravity':'gravity','orbits':'gravity','motion':'motion','energy':'energy','light':'light','night':'sky'}
# Guided paths: a few labs in a sensible order, each with one line on why it comes next.
# Progress is ticked from the labs you have opened, remembered only in your own browser.
PATHS = [
 ("sky","Your first night under the stars","For anyone: go outside tonight knowing what you are looking at.",'#9db8ff',[
   ("tonight.html","Find the planets and the Moon from your own city."),
   ("stars.html","Learn the constellations by drawing them yourself."),
   ("postcard.html","Keep tonight's sky as a poster of your own."),
   ("satellite-watch.html","Catch the space station gliding over."),
   ("meteor-showers.html","Learn when shooting stars come, and why on those nights."),
   ("comets.html","See where the dust for those shooting stars comes from."),
   ("eclipse-lab.html","Plan for the next eclipse you can see."),
 ]),
 ("india","How India reached the Moon and Mars","From the first small rocket to landing near the Moon's south pole.",'#ff9933',[
   ("rocket-lab.html","Why rockets need so much fuel, and how stages help."),
   ("isro-launches.html","Every ISRO launch since 1979: the failures and the comebacks."),
   ("mangalyaan.html","Reach Mars on the first try with a small budget."),
   ("chandrayaan-3.html","Fly Chandrayaan-3's 40-day trip and land it yourself."),
   ("moon-sites.html","See where Vikram landed among every Moon landing."),
   ("gaganyaan-lab.html","What comes next: Indian astronauts on an Indian rocket."),
   ("chandrayaan-4.html","And after that: plan the trip that brings Moon rock home."),
   ("mars-colony.html","Now run your own mission: from lift-off to a colony on Mars."),
 ]),
 ("gravity","Gravity and orbits, step by step","For Class 9 and Class 11 physics: from falling to orbiting.",'#74c7ff',[
   ("iss-life.html","Why the space station goes round Earth every 92 minutes."),
   ("satellite-watch.html","Real satellites at different heights, moving at different speeds."),
   ("lagrange-lab.html","Where the Sun's and Earth's pulls balance."),
   ("aditya-l1.html","Park a spacecraft at that balance point to watch the Sun."),
   ("gravity-assist-lab.html","Steal speed from a planet as you fly past."),
   ("touch-the-sun.html","Why falling into the Sun is harder than escaping it."),
 ]),
 ("earth","Live Earth","The ground, air, rivers and sea around you today, from public data. Not official warnings: each page links the agency that issues them.",'#5aa9ff',[
   ("weather.html","Your weather now, and how today compares with the past."),
   ("outdoors.html","The best hour today to walk, run or play outside."),
   ("fires.html","Fire hot spots seen from space, and the smoke they make."),
   ("rivers.html","Is your river higher or lower than usual?"),
   ("sea.html","Waves and sea temperature off your nearest beach."),
   ("quakes.html","Earthquakes near you this week."),
 ]),
 ("safe","Is Earth safe?","Asteroids, space junk and storms from the Sun, and what people do about them.",'#ff6b5e',[
   ("asteroid-watch.html","The asteroids flying past Earth this month."),
   ("planetary-defense-lab.html","How NASA pushed an asteroid off course in 2022."),
   ("space-debris-lab.html","The junk around Earth and how long it stays."),
   ("space-weather.html","The Sun's storms, live, and what they can knock out."),
 ]),
 ("ancient","3,000 years of Indian astronomy","From the Vedanga Jyotisha to Aryabhata, Nalanda and today.",'#e8c46a',[
   ("vedas.html","Where it starts: the Vedas and their six limbs, all connected."),
   ("indian-astronomy.html","The whole story on one map and timeline."),
   ("aryabhata-lab.html","Aryabhata's spinning Earth and his value of π."),
   ("nalanda.html","The water clock that ran a great university's day."),
   ("clues-in-old-books.html","Old records tested against modern science."),
   ("starship-through-time.html","Fly to Mars on the ancient astronomers' own numbers."),
 ]),
 ("giants","Do what they did","Redo great discoveries yourself, with a stick, binoculars and today's real sky.",'#ffd27a',[
   ("aryabhata-lab.html","Aryabhata (499): the Earth spins, not the sky."),
   ("eratosthenes.html","Eratosthenes (240 BC): measure the Earth with a shadow."),
   ("jupiter-moons.html","Galileo, Kepler and Rømer (1610–1676): Jupiter's moons, its mass and the speed of light."),
   ("bhaskara.html","Bhāskarāchārya (1150): speed at an instant, and Mars going backwards."),
   ("newton.html","Newton (1687): the cannonball that never lands, and the falling Moon."),
   ("einstein.html","Einstein (1905–1919): relativity in your phone's GPS."),
   ("sky-colour.html","Rayleigh and Raman (1871–1928): why the sky is blue, and light that changes colour."),
   ("saha.html","Meghnad Saha (1920): read a star's temperature from its light."),
   ("chandrasekhar.html","Chandrasekhar (1930): the heaviest a dead star can be."),
   ("hubble.html","Leavitt and Hubble (1912–1929): how far a galaxy is, and the growing universe."),
   ("precession.html","Hipparchus and Varāhamihira: the wobbling Earth and the drifting zodiac."),
 ]),
 ("deep","Beyond the Solar System","Telescopes, other worlds, our galaxy and black holes.",'#b6a4ff',[
   ("telescope-lab.html","Why bigger telescopes see sharper."),
   ("exoplanet-explorer.html","The planets found around other stars."),
   ("milky-way-atlas.html","Our place in the galaxy."),
   ("black-hole-lab.html","What a black hole does to space and time."),
   ("eht-lab.html","How an Earth-sized telescope photographed one."),
 ]),
]

# "Today in space": a strip that changes every day, from data the site already has.
# The next launch is read live (sharing Launch Watch's 30-minute cache; the code is tools/lib/launches.js, which
# build_site.py writes in at today.js's golapada-lib marker); the Moon and tonight's
# nakshatra are worked out in the browser (Moon code shared with the Kundli Lab); "on this day" and
# this week's asteroids are written in daily by build_site.py at the golapada-today marker.
_k = (Path(__file__).resolve().parent.parent / "kundli.html").read_text(encoding="utf-8")
_a = _k.index("const D2R=Math.PI/180,nrm=")
_e = "return {lon:nrm(Lp+sl/1e6+dpsi),lat,meanNode,trueNode,dpsi}}"
_b = _k.index(_e, _a) + len(_e)
_t = (Path(__file__).resolve().parent.parent / "tonight.html").read_text(encoding="utf-8")  # gmst/altaz shared with Tonight's Sky
_g0 = _t.index("function gmst(jd)")
_g1 = _t.index("\n", _t.index("function altaz(", _g0))
# planet maths: the one shared copy in tools/lib/planets.js
PLANETS_JS = (Path(__file__).resolve().parent / "lib" / "planets.js").read_text(encoding="utf-8").strip() + "\n" + _t[_g0:_g1]
TODAY_JS = (Path(__file__).resolve().parent / "today.js").read_text(encoding="utf-8").replace("@@MOON@@", _k[_a:_b]).replace("@@PLANETS@@", PLANETS_JS)
e = html.escape
# The labs, tidied: six favourites to start with, then every lab in one of a few topic groups (closed until
# opened, or opened by the search). A lab not named in GROUP_OF goes to the group of its first use.
START = [
 ("sky-guide.html","Point your phone at the sky and it names what you see.","guide"),
 ("tonight.html","The planets, the Moon and the space station from your town.","tonight"),
 ("riddle.html","One riddle a day from the real sky. Keep your streak.","riddle"),
 ("postcard.html","Tonight's sky, or the night someone was born, as a poster.","postcard"),
 ("moon-diary.html","Look up each night and watch a whole Moon cycle fill in.","diary"),
 ("cosmic-calendar.html","All 13.8 billion years squeezed into one calendar year.","calendar"),
]
ICONS = {  # small line drawings for the Start here tiles (24 x 24, stroke only)
 "guide": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
 "tonight": '<path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"/><path d="M17 3v3M15.5 4.5h3"/>',
 "riddle": '<path d="M9 9a3 3 0 1 1 4.2 2.7c-.8.4-1.2 1-1.2 1.8V15"/><circle cx="12" cy="18.5" r=".6"/><circle cx="12" cy="12" r="10"/>',
 "postcard": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M14 9h4M14 12h4M6 15l3-4 2 2 2-3"/>',
 "diary": '<path d="M15 4a8 8 0 1 0 0 16 6.5 8 0 0 1 0-16z"/><path d="M19 6v.01M21 11v.01M19 17v.01"/>',
 "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><circle cx="12" cy="15.5" r="2.2"/>',
}
GROUPS = [
 ("sky","Tonight’s sky","Find it, learn it and keep it: the real sky over your town.",'#9db8ff'),
 ("make","Make and play","Music, art and letters from the sky, a sundial, and the universe in one year.",'#e8c46a'),
 ("missions","Missions and rockets","Fly India’s and the world’s spacecraft, from lift-off to landing.",'#ffa24a'),
 ("earth","Live Earth and the Sun","Weather, fires, quakes, storms on the Sun and asteroids passing, from public data.",'#5aa9ff'),
 ("universe","The universe","Telescopes, other worlds, black holes and the great discoveries.",'#b6a4ff'),
 ("heritage","India’s sky heritage, and you","Aryabhata, the Vedas and Nalanda, astrology and numerology, and pages for teachers.",'#ff9933'),
]
GROUP_OF = {
 "see-a-launch.html": "missions",
 **{f: "sky" for f in ("tonight.html passport.html riddle.html postcard.html moon-diary.html my-sky.html time-capsule.html sky-year.html "
                      "sky-guide.html science-mission.html window.html line-up.html star-party.html sky-games.html stars.html meteor-showers.html eclipse-lab.html satellite-watch.html").split()},
 **{f: "make" for f in "sky-music.html orbit-art.html light-mail.html sundial.html cosmic-calendar.html".split()},
 **{f: "earth" for f in "earth-from-above.html space-weather.html asteroid-watch.html planetary-defense-lab.html me.html weather-outdoors.html live-earth.html facts.html".split()},
 **{f: "universe" for f in "solar-walk.html one-sky-lab.html telescope-lab.html voyager-now.html solar-system-lab.html milky-way-atlas.html exoplanet-explorer.html black-holes.html comets.html discoveries.html pulsar.html".split()},
 **{f: "heritage" for f in "astrology.html aryabhata-lab.html indian-astronomy-vedas.html nalanda.html old-records.html personality.html teachers.html".split()},
}
FIRST_USE = {"tonight": "sky", "learn": "universe", "explore": "universe", "mission": "missions", "india": "missions", "ancient": "heritage"}
group_of = lambda f, u: GROUP_OF.get(f) or FIRST_USE.get(u.split()[0], "universe")
CARD = {f: (t, d, c) for f, t, d, u, tp, c in LABS}
for f, *_ in START:
    assert f in CARD, f"Start here: {f} has no card"
card = lambda f,t,d,u,tp,c: (f'<a class="lab" href="{f}" data-use="{u}" data-topic="{tp}" data-text="{e((t+" "+d).lower())}" style="--acc:{c}">'
                             f'<b>{e(t)}</b><span>{e(d)}</span><em>{" · ".join(dict(USES)[x] for x in u.split())}</em></a>')
groups_html = "\n".join(
  f'      <details class="grp" data-g="{k}" style="--acc:{c}"><summary><b>{e(n)}</b><span>{e(d)}</span><em class="gn">{sum(1 for r in LABS if group_of(r[0], r[3]) == k)} labs</em></summary>'
  f'<div class="grid">' + "".join(card(*r) for r in LABS if group_of(r[0], r[3]) == k) + '</div></details>'
  for k, n, d, c in GROUPS)
assert sum(groups_html.count(f'href="{f}"') for f, *_ in LABS) >= len(LABS)
starts_html = "".join(
  f'<a class="st" href="{f}" style="--acc:{CARD[f][2]}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[ic]}</svg><b>{e(CARD[f][0])}</b><span>{e(why)}</span></a>'
  for f, why, ic in START)
TITLE = TITLE_ALL
for _k, _n, _d, _c, steps in PATHS:
    for f, _ in steps:
        assert f in TITLE, f"path {_k}: {f} is not on the home page list"
paths_html = "\n".join(
  f'      <details class="path" data-path="{k}" style="--acc:{c}"><summary><b>{e(n)}</b><span>{e(d)}</span><em class="pp">{len(steps)} labs</em></summary><ol>'
  + "".join(f'<li data-f="{f}"><a href="{f}"><b>{e(TITLE[f])}</b><span>{e(why)}</span></a></li>' for f, why in steps)
  + '</ol></details>'
  for k, n, d, c, steps in PATHS)
topics = "\n".join(
  f'      <div class="topic"><h4>{e(n)}</h4><p>{e(d)}</p><div class="tl">' + "".join(f'<a href="{f}">{e(t)}</a>' for f,t,_,_,tp,_ in LABS if k in tp.split()) + (f'<a class="ws" href="worksheets.html?topic={WS[k]}">Printable worksheet</a>' if k in WS else '') + '</div></div>'
  for k,n,d in TOPICS)
# the daily ring: five circles that read other pages' own records on this phone (never written here)
RING = [("rcRiddle","riddle.html","Sky Riddle","Today’s riddle"),("rcDiary","moon-diary.html","Moon Diary","Look up tonight"),
        ("rcCards","sky-games.html","Flashcards","Learn a few"),("rcCosmic","cosmic-calendar.html","Cosmic day","Collect today"),
        ("rcPass","passport.html","Passport","Ink a stamp")]
ring_html = "".join(
  f'<li><a class="rc" id="{i}" href="{f}"><span class="rw"><svg viewBox="0 0 48 48" aria-hidden="true"><circle class="rt" cx="24" cy="24" r="20"/><circle class="rv" cx="24" cy="24" r="20" pathLength="100" stroke-dasharray="0 100" style="opacity:0"/></svg><i aria-hidden="true">+</i></span>'
  f'<b>{e(n)}</b><span class="rs">{e(s)}</span></a></li>' for i, f, n, s in RING)
HOME_JS = (Path(__file__).resolve().parent / "home.js").read_text(encoding="utf-8")
HOME_CSS = r'''
/* the Tonight hero */
.hx{position:relative;overflow:hidden;border:1px solid #18243a;border-radius:18px;padding:20px 18px 16px;margin-top:14px;background:#050913;isolation:isolate}
#sky{position:absolute;inset:0;width:100%;height:100%;z-index:-1}
.hx-top{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 16px}
.brand{display:flex;align-items:baseline;gap:10px}.brand .deva{font-family:var(--deva);color:var(--gold);font-size:20px;line-height:1}
.brand h1{font-family:var(--display);font-weight:700;font-size:22px;letter-spacing:.2em;text-transform:uppercase;margin:0;color:#dfe6ee}
.hx-place{margin:0;font-size:13.5px;color:#aab6c4}.hx-place b{color:var(--ink);font-weight:600}.hx-place a{color:var(--lox)}
.hx-kick{margin:22px 0 6px;font:700 13px var(--display);letter-spacing:.2em;text-transform:uppercase;color:var(--gold)}
.hx-line{font-family:var(--display);font-weight:700;font-size:clamp(32px,6.4vw,62px);line-height:.98;margin:0;text-transform:uppercase;letter-spacing:.005em;max-width:20ch;text-wrap:balance}
.hx-line i{font-style:normal;color:var(--gold);padding:0 .18em;opacity:.8}
.hx-src{margin:8px 0 0;font-size:12.5px;color:var(--dim)}
.hx-grid{display:grid;grid-template-columns:200px minmax(0,1fr);gap:22px;align-items:center;margin-top:20px}
.hx-moon{margin:0;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center}
#hxMoon{width:168px;height:168px;display:block}
.hx-moon figcaption{font-size:13.5px;color:#c3ccd6;line-height:1.4}.hx-moon figcaption b{display:block;font:700 17px var(--display);letter-spacing:.06em;text-transform:uppercase;color:var(--ink)}
.hx-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.hx-list a{display:grid;grid-template-columns:40px minmax(0,1fr) auto;gap:2px 12px;align-items:center;text-decoration:none;color:var(--ink);background:rgba(11,16,23,.66);backdrop-filter:blur(4px);border:1px solid #1f2c3f;border-radius:12px;padding:10px 14px;transition:border-color .15s,transform .15s}
.hx-list a:hover{border-color:#3a5070;transform:translateX(2px)}
.hx-list svg{grid-row:1/3;width:40px;height:40px}.hx-list .cmp{fill:none;stroke:#2b3b52;stroke-width:1.5}.hx-list .arw{fill:var(--gold)}
.hx-list b{font:700 21px var(--display);text-transform:uppercase;line-height:1.05;letter-spacing:.02em}
.hx-list time{grid-column:3;grid-row:1;font:700 16px var(--display);color:var(--gold);letter-spacing:.04em;white-space:nowrap}
.hx-list span{grid-column:2/4;font-size:13.5px;color:#b9c4d0}.hx-list em{font-style:normal;color:#8f9bab}
.hx-list .empty{color:#c3ccd6;font-size:14.5px;background:rgba(11,16,23,.66);border:1px dashed #2b3b52;border-radius:12px;padding:12px 14px}
.hx-foot{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:16px}
.hx-next{display:inline-flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;text-decoration:none;color:var(--ink);background:rgba(182,164,255,.10);border:1px solid rgba(182,164,255,.45);border-radius:999px;padding:8px 16px}
.hx-next small{font:700 12px var(--display);letter-spacing:.16em;text-transform:uppercase;color:var(--violet)}.hx-next b{font:700 17px var(--display);text-transform:uppercase;letter-spacing:.03em}.hx-next span{font-size:13.5px;color:#c3ccd6}
.hx-next:hover{border-color:var(--violet)}
.cta{display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border-radius:999px;font-family:var(--display);font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:15px;text-decoration:none;min-height:40px}
.cta.main{background:var(--gold);color:#1b1404}.cta.alt{border:1px solid #3a4a60;color:var(--ink);background:rgba(11,16,23,.6)}
/* the daily ring */
.ring{margin:18px 0 0;padding:14px 0 0;border-top:1px solid #1a2637}
.ring h3{margin:0 0 10px;font:700 12.5px var(--display);letter-spacing:.2em;text-transform:uppercase;color:var(--dim)}
.ring h3 span{letter-spacing:.02em;text-transform:none;font:400 12.5px var(--body);margin-left:6px}
.ring ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;max-width:640px}
.rc{display:flex;flex-direction:column;align-items:center;text-align:center;gap:3px;text-decoration:none;color:var(--ink);padding:6px 2px;border-radius:12px;min-width:0}
.rc:hover{background:rgba(255,255,255,.04)}
.rw{position:relative;width:52px;height:52px;margin-bottom:2px}.rw i{position:absolute;inset:0;display:grid;place-items:center;font:700 17px var(--display);font-style:normal;color:#9fb0c4}
.rc svg{width:100%;height:100%;transform:rotate(-90deg);display:block}.rc.done .rw i{color:#8fe3b8}.rc .rt{fill:rgba(11,16,23,.6);stroke:#24324a;stroke-width:4}
.rc .rv{fill:none;stroke:var(--rk,#74c7ff);stroke-width:4;stroke-linecap:round;transition:stroke-dasharray .8s ease}
.rc b{font:700 14px var(--display);text-transform:uppercase;letter-spacing:.03em;line-height:1.1}.rc .rs{font-size:12px;color:#9aa7b8;line-height:1.25}
.rc.done .rs{color:#8fe3b8}
/* the labs, tidied */
.st-row{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px;margin:0 0 18px}
.st{position:relative;display:flex;flex-direction:column;gap:4px;text-decoration:none;color:var(--ink);background:linear-gradient(160deg,color-mix(in srgb,var(--acc) 16%,var(--panel2)),var(--panel) 70%);border:1px solid var(--line);border-radius:14px;padding:14px;min-width:0;transition:transform .15s,border-color .15s}
.st:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--acc) 60%,var(--line))}
.st svg{width:28px;height:28px;fill:none;stroke:var(--acc);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;margin-bottom:4px}
.st b{font:700 20px var(--display);text-transform:uppercase;line-height:1.05}.st span{font-size:13.5px;color:#c3ccd6}
.groups{display:flex;flex-direction:column;gap:8px}
.grp{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--acc);border-radius:12px;min-width:0}
.grp>summary{cursor:pointer;list-style:none;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:13px 16px;align-items:center}
.grp>summary::-webkit-details-marker{display:none}.grp>summary:focus-visible{outline:2px solid var(--lox);outline-offset:2px}
.grp>summary b{font:700 21px var(--display);text-transform:uppercase;line-height:1.1}
.grp>summary span{grid-column:1;font-size:13.5px;color:#aeb9c6}
.grp>summary .gn{grid-column:2;grid-row:1/3;font-style:normal;font-size:12.5px;font-weight:600;color:var(--acc);white-space:nowrap}
.grp>summary .gn::after{content:"  ▸";color:var(--dim)}.grp[open]>summary .gn::after{content:"  ▾"}
.grp>.grid,.grp>.paths,.grp>.topics,.grp>.gi{padding:0 14px 14px}
.grp.alt{border-left-color:#3a4a60}
.about{border-top:1px solid var(--line);padding-top:8px}.about>summary{cursor:pointer;color:var(--lox);font-weight:600;padding:8px 0}
.about>summary:focus-visible{outline:2px solid var(--lox);outline-offset:2px}.about p{color:#c3ccd6;max-width:75ch}
table.chk{border-collapse:collapse;font-size:13.5px;width:100%;margin-top:10px}table.chk td,table.chk th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
table.chk th{color:var(--dim);font-weight:600}td.ok{color:#8fe3b8}td.bad{color:#ff8a7a}
.doors{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin:0 0 14px}
@media (max-width:640px){
 .hx{padding:16px 14px 12px;border-radius:14px}.hx-kick{margin-top:16px}
 .hx-grid{grid-template-columns:minmax(0,1fr);gap:14px}
 .hx-moon{flex-direction:row;text-align:left;gap:14px}#hxMoon{width:96px;height:96px;flex:none}
 .hx-list em{display:none}.hx-line{font-size:clamp(30px,8.6vw,40px)}
 .hx-list a{padding:9px 12px;grid-template-columns:34px minmax(0,1fr) auto}.hx-list svg{width:34px;height:34px}.hx-list b{font-size:19px}
 .rw{width:46px;height:46px}.rc b{font-size:12.5px}.rc .rs{font-size:11px}.ring ul{gap:2px}
 .st-row{grid-template-columns:repeat(2,minmax(0,1fr))}.st b{font-size:18px}.st span{font-size:13px}
}
@media (prefers-reduced-motion:reduce){.hx-list a,.st,.lab,.rc .rv{transition:none}.hx-list a:hover,.st:hover,.lab:hover{transform:none}}
@media print{html,body{background:#fff!important;color:#000}.hx,.ring,#today,.groups,.st-row,#sky{display:none}}
'''
page = f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>Golapada</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=Tiro+Devanagari+Sanskrit&display=swap">
<style>
/* Layout: three things. Tonight over your place (with your daily ring), today in space, and the labs: six to start with,
   the rest in closed topic groups. What the site is and the home page's checks sit in one closed box at the foot. Single dark look. */
:root{{color-scheme:dark;--void:#04060b;--panel:#0b1017;--panel2:#121a25;--line:#1f2a38;--ink:#e7edf3;--dim:#8a97a8;--flame:#ffa24a;--lox:#74c7ff;--gold:#e8c46a;--violet:#b6a4ff;--mars:#e0774a;--saffron:#ff9933;
  --display:"Saira Condensed","Arial Narrow","Helvetica Neue",sans-serif;--body:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;--deva:"Tiro Devanagari Sanskrit","Noto Serif Devanagari",serif}}
html,body{{background:var(--void)}}body{{color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.55;margin:0}}*{{box-sizing:border-box}}
.wrap{{max-width:1180px;margin:0 auto;padding-block:0 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:34px}}
.cta:focus-visible,.lab:focus-visible,.st:focus-visible,.rc:focus-visible,.hx-list a:focus-visible,.hx-next:focus-visible,#q:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}
h2{{font-family:var(--display);font-weight:700;font-size:clamp(24px,3.4vw,34px);margin:0 0 6px;text-transform:uppercase}}
.sub{{color:var(--dim);margin:0 0 14px;max-width:70ch}}
.bar{{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin-bottom:12px}}
#q{{font:inherit;flex:1 1 220px;min-width:0;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:9px 16px}}
#qn{{font-size:13px;color:var(--dim)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
.lab{{display:flex;flex-direction:column;gap:6px;text-decoration:none;color:var(--ink);background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-top:3px solid var(--acc);border-radius:10px;padding:16px;min-width:0;transition:transform .15s,border-color .15s,box-shadow .15s}}
.lab:hover{{transform:translateY(-3px);box-shadow:0 10px 28px rgba(0,0,0,.45);border-color:#2c3a4d;border-top-color:var(--acc)}}
.lab b{{font-family:var(--display);font-weight:700;font-size:22px;line-height:1.05;text-transform:uppercase}}.lab span{{font-size:14px;color:#c3ccd6}}.lab em{{font-style:normal;font-size:12px;color:var(--dim);margin-top:auto;padding-top:6px}}
.lab[hidden],.grp[hidden]{{display:none}}
#none{{color:var(--dim)}}
.topics{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}
.topic{{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:16px}}.topic h4{{margin:0 0 4px;font-family:var(--display);font-size:20px;text-transform:uppercase}}.topic p{{margin:0 0 10px;font-size:13.5px;color:#c3ccd6}}
.tl{{display:flex;flex-wrap:wrap;gap:6px}}.tl a{{font-size:13px;color:var(--ink);text-decoration:none;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:4px 10px}}.tl a:hover{{border-color:var(--lox)}}.tl a.ws{{background:rgba(168,230,161,.12);border-color:#3f6b3a;color:#cdeec8}}
.trust{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}}.trust div{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px}}.trust b{{font-family:var(--display);font-size:20px;text-transform:uppercase;display:block;margin-bottom:4px}}.trust span{{font-size:13.5px;color:#c3ccd6}}
.paths{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;align-items:start}}
.path{{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-left:4px solid var(--acc);border-radius:10px;padding:14px 16px;min-width:0}}
.path summary{{cursor:pointer;list-style:none;display:flex;flex-direction:column;gap:4px}}.path summary::-webkit-details-marker{{display:none}}
.path summary b{{font-family:var(--display);font-weight:700;font-size:21px;line-height:1.05;text-transform:uppercase}}.path summary span{{font-size:14px;color:#c3ccd6}}
.path .pp{{font-style:normal;font-size:12.5px;color:var(--acc);font-weight:600}}.path summary:focus-visible{{outline:2px solid var(--lox);outline-offset:3px}}
.path ol{{list-style:none;margin:12px 0 0;padding:0;counter-reset:st}}
.path li{{counter-increment:st;position:relative;padding:0 0 10px 36px}}
.path li::before{{content:counter(st);position:absolute;left:0;top:2px;width:24px;height:24px;border-radius:50%;border:1.5px solid var(--acc);color:var(--acc);font:700 13px/21px var(--display);text-align:center}}
.path li.done::before{{content:"✓";background:var(--acc);color:#0a0d12}}
.path li.next a b::after{{content:"  ← next";font-size:12px;color:var(--acc);letter-spacing:.06em}}
.path li a{{display:block;text-decoration:none;color:var(--ink)}}.path li a b{{font-family:var(--display);font-size:18px;text-transform:uppercase}}.path li a span{{display:block;font-size:13.5px;color:#aeb9c6}}
.path li a:hover b,.path li a:focus-visible b{{color:var(--acc)}}.path li a:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}
.today{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
.td{{display:flex;flex-direction:column;gap:6px;background:var(--panel);border:1px solid var(--line);border-top:3px solid var(--acc);border-radius:10px;padding:14px 16px;min-width:0;color:var(--ink)}}
.td .k{{font:700 12.5px var(--display);letter-spacing:.14em;text-transform:uppercase;color:var(--acc)}}
.td b{{display:block;font-family:var(--display);font-size:21px;line-height:1.1;text-transform:uppercase;margin-bottom:4px}}.td span{{display:block;font-size:14px;color:#c3ccd6}}.td strong{{color:var(--ink)}}
.td .tin{{font-size:13px;color:var(--saffron);margin-top:4px}}.td a{{color:var(--ink);text-decoration:none;font-size:14px;display:block;padding:3px 0}}.td a:hover{{color:var(--acc)}}
.td .ty{{display:inline;font-family:var(--display);font-weight:700;color:var(--acc);margin-right:4px;font-size:15px}}.td .more{{margin-top:auto;font-size:13px;color:var(--acc)}}
.td[hidden]{{display:none}}
.tdmore{{margin-top:12px}}.tdmore>summary{{cursor:pointer;list-style:none;color:var(--lox);font-weight:600;font-size:15px;padding:8px 0}}
.tdmore>summary::-webkit-details-marker{{display:none}}.tdmore>summary::before{{content:"▸ ";color:var(--gold)}}
.tdmore[open]>summary::before{{content:"▾ "}}.tdmore>summary:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}
.tdmore .today{{margin-top:6px}}
.td .tq{{font-size:15px;color:var(--ink);margin-bottom:6px}}.td details{{margin:2px 0 6px}}.td details summary{{cursor:pointer;color:var(--acc);font-size:13.5px;font-weight:600}}
.td details summary:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}.td details span{{margin-top:6px;background:var(--panel2);border-radius:6px;padding:8px 10px}}
.td #tdSky a b,.td a b{{display:inline;font-size:16px;margin-right:4px}}.td a em{{display:block;font-style:normal;font-size:12.5px;color:var(--dim)}}
#tdStreak{{font-size:13.5px;color:var(--dim);margin:10px 0 0}}
.since{{background:#10202a;border:1px solid #1e4a5e;border-left:4px solid var(--lox);border-radius:8px;padding:10px 14px;font-size:14.5px;color:#d6dde5;max-width:none;margin:0 0 12px}}.since b{{color:var(--ink)}}.since a{{color:var(--lox)}}
.skych{{margin-top:8px;padding-top:8px;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:4px}}.skych b{{font-size:16px!important}}.skych .ok{{color:#5fd6a0}}
.skych button,.qs button{{font:700 14px var(--display);letter-spacing:.05em;text-transform:uppercase;background:var(--gold);color:#1b1404;border:0;border-radius:6px;padding:8px 14px;min-height:36px;cursor:pointer;align-self:flex-start}}
.qs b{{display:inline!important;font:inherit!important;text-transform:none!important;margin:0!important;color:var(--ink)}}.qs{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}}.qs button+button{{background:none;color:var(--dim);border:1px solid var(--line)}}.qs .note{{flex-basis:100%}}
.skych button:focus-visible,.qs button:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}
.shr{{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin:0 0 12px}}.shb{{font:700 15px var(--display);letter-spacing:.06em;text-transform:uppercase;background:#25d366;color:#04160d;border:0;border-radius:999px;padding:9px 16px;cursor:pointer}}.shb:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}.shb:disabled{{opacity:.6}}.shr .note{{font-size:13px;color:var(--dim)}}
.td.bd{{grid-column:1/-1}}.bd-l{{display:flex;flex-direction:column;gap:4px;font-size:13px;color:var(--dim);margin:8px 0}}
.bd-l input{{font:inherit;background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:7px 9px;max-width:220px;color-scheme:dark}}
.bd-b,.bd-x{{font:600 14px var(--display);letter-spacing:.06em;text-transform:uppercase;border-radius:6px;padding:8px 12px;cursor:pointer;align-self:flex-start}}
.bd-b{{background:var(--violet);color:#120a24;border:0}}.bd-x{{background:none;color:var(--dim);border:1px solid var(--line);margin-top:6px}}
.bd-b:focus-visible,.bd-x:focus-visible,.bd-l input:focus-visible{{outline:2px solid var(--lox);outline-offset:2px}}
#tdBday span{{margin-top:4px}}#tdIss span{{margin-top:4px}}#tdPlan span{{margin-top:4px}}.bd-l select{{font:inherit;background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:7px 9px;max-width:240px;color-scheme:dark}}#tdBday a{{display:inline;color:var(--violet);text-decoration:underline}}
.td .tq b,.td details b,.td .tq i{{display:inline;font-family:inherit;font-size:inherit;text-transform:none;line-height:inherit;margin:0;color:var(--ink)}}
footer{{color:var(--dim);font-size:12.5px;max-width:100ch;line-height:1.6}}
.astro{{display:flex;flex-direction:column;gap:2px;padding:12px 16px;border-radius:10px;text-decoration:none;background:linear-gradient(90deg,#2a1f45,#1b2433);border:1px solid #b6a4ff;color:#e7edf3;min-width:0}}
.astro b{{font:700 18px 'Saira Condensed','Arial Narrow',sans-serif;letter-spacing:.04em;text-transform:uppercase;color:#e8d9ff}}
.astro span{{font-size:13.5px;color:#c3ccd6}}
.astro:hover,.astro:focus-visible{{border-color:#e8c46a;outline:none}}
{HOME_CSS}
</style>

<div class="wrap">
  <section class="hx" id="tonight" aria-labelledby="hxLine">
    <canvas id="sky" aria-hidden="true"></canvas>
    <div class="hx-top">
      <div class="brand"><span class="deva" lang="sa">गोलपाद</span><h1>Golapada</h1></div>
      <p class="hx-place" id="hxPlace">Tonight over your sky · <a href="me.html">set your place</a></p>
    </div>
    <p class="hx-kick" id="hxKick">Tonight</p>
    <h2 class="hx-line" id="hxLine">What’s up tonight</h2>
    <p class="hx-src" id="hxSrc">Worked out on this phone for tonight, from the same sky maths as Tonight’s Sky.</p>
    <div class="hx-grid">
      <figure class="hx-moon"><canvas id="hxMoon" width="168" height="168" role="img" aria-label="Tonight’s Moon"></canvas><figcaption id="hxMoonTxt"><b>Tonight’s Moon</b></figcaption></figure>
      <ol class="hx-list" id="hxList" aria-label="The best sights tonight"><li class="empty">Working out the best sights tonight…</li></ol>
    </div>
    <div class="hx-foot">
      <a class="hx-next" id="hxNext" href="sky-year.html" hidden><small>Next in the sky</small><b>…</b><span></span></a>
      <a class="cta main" href="tonight.html">Tonight’s sky map</a>
      <a class="cta alt" href="sky-guide.html">Point your phone up</a>
      <a class="cta alt" href="sky-year.html">Your sky year</a>
    </div>
    <div class="ring" id="ring">
      <h3>Your day <span id="ringSum">five small things, kept only on this phone</span></h3>
      <ul>{ring_html}</ul>
    </div>
  </section>

  <section id="today">
    <h2>Today in space</h2>
    <p class="sub">Changes every day, from the same live data the labs use. <a href="facts.html" style="color:var(--lox)">Space in Numbers</a></p>
    <div class="doors">
      <a class="astro" href="me.html" style="border-color:#74c7ff;background:linear-gradient(90deg,#14304a,#1b2433)"><b style="color:#cfeaff">☀ My Space: your day in space</b><span>Sunrise, Moon, planets, panchang, Rahu kaal and what’s coming up, for your city →</span></a>
      <a class="astro" href="born.html"><b>✦ Your birthday: astrology and numerology</b><span>A date of birth (and a name) for the Moon sign, nakshatra, dasha periods, numbers and more →</span></a>
    </div>
    <p class="since" id="tdSince" hidden></p>
    <div class="today">
      <div class="td" style="--acc:var(--flame)"><div class="k">Next launch</div><div id="tdLaunch" aria-live="polite"><b>Rocket launches</b><span>Loading the launch list…</span></div><a class="more" href="launch-watch.html">All launches →</a></div>
      <div class="td" style="--acc:var(--lox)"><div class="k">Space station over you</div><div id="tdIss" aria-live="polite"></div><a class="more" href="satellite-watch.html">Every satellite, live →</a></div>
      <div class="td" style="--acc:var(--violet)"><div class="k">From history</div><div id="tdHist"></div></div>
    </div>
    <details class="tdmore"><summary>More for today: the Moon and planets, asteroids, a question, what’s coming, your birthday</summary>
    <p class="shr"><button type="button" id="tdShare" class="shb">Share today’s sky</button> <span class="note" id="tdShareNote">Makes a picture on your phone for WhatsApp or any app. Nothing is uploaded.</span></p>
    <div class="today">
      <div class="td" style="--acc:var(--gold)"><div class="k">Tonight's Moon</div><div id="tdMoon"></div><a class="more" href="tonight.html">What else is up tonight →</a></div>
      <div class="td" style="--acc:var(--gold)"><div class="k">Planets tonight</div><div id="tdPlan"></div><a class="more" href="tonight.html">Full sky map →</a></div>
      <div class="td" style="--acc:var(--mars)"><div class="k">Asteroid this week</div><div id="tdRock"></div><a class="more" href="asteroid-watch.html">Every close pass →</a></div>
      <div class="td" style="--acc:var(--lox)"><div class="k">Question of the day</div><div id="tdQuiz"></div></div>
      <div class="td" style="--acc:var(--saffron)"><div class="k">Coming up in the sky</div><div id="tdSky"></div></div>
      <div class="td bd" style="--acc:var(--violet)"><div class="k">Your birthday in space</div><div id="tdBday"></div></div>
    </div>
    <p class="note" style="font-size:14px;margin:12px 0 0">🖨️ For teachers: <a href="weekly.html" style="color:var(--lox)">this week on one printable page</a>, fresh every day.</p>
    </details>
    <p class="note" id="tdChal" style="font-size:14px;margin:12px 0 0"></p>
    <p class="note" id="tdStreak" hidden></p>
  </section>

  <section id="labs" data-n="{len(LABS)}">
    <h2>Explore</h2>
    <p class="sub">Space science you can play with: {len(LABS)} labs built on real mission data, from tonight’s sky to the edge of the galaxy. Each runs in the browser, with nothing to install.</p>
    <h3 class="sr" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Start here</h3>
    <div class="st-row">{starts_html}</div>
    <div class="bar"><input id="q" type="search" placeholder="Search all {len(LABS)} labs: Moon, ISRO, rockets, black holes…" aria-label="Search the labs"><span id="qn" aria-live="polite"></span></div>
    <div class="groups" id="groups">
{groups_html}
      <details class="grp alt" id="paths" style="--acc:#e8c46a"><summary><b>Guided paths</b><span>Not sure where to begin? Follow a few labs in order; the ticks fill in as you go, kept only in this browser.</span><em class="gn" id="pathsN">{len(PATHS)} paths</em></summary>
      <div class="paths">
{paths_html}
      </div></details>
      <details class="grp alt" style="--acc:#74c7ff"><summary><b>Learn by topic</b><span>For students and teachers: the labs grouped by the science they teach, with printable worksheets, and Kakshya’s nine short lessons.</span><em class="gn">{len(TOPICS)} topics</em></summary>
      <div class="topics">
{topics}
        <div class="topic"><h4>Kakshya: nine short lessons</h4><p>India’s space programme step by step: orbits, rocket stages, the PSLV, cryogenic engines, Chandrayaan-3, Mangalyaan, Aditya-L1, Gaganyaan and India’s space start-ups. Each has a small simulation, and every fact is sourced.</p><div class="tl"><a href="kakshya/">Open Kakshya →</a></div></div>
      </div></details>
    </div>
    <p id="none" hidden>No lab matches that yet. Try another word.</p>
  </section>

  <details class="about"><summary>About Golapada, why you can trust it, and this page’s checks</summary>
    <p><i>Golapada</i>, “the chapter on the sphere”, is the part of Aryabhata’s <i>Aryabhatiya</i> (499 CE) where he explained the turning Earth, the sky and eclipses.</p>
    <div class="trust">
      <div><b>Real numbers</b><span>Mission figures come from ISRO, NASA, ESA and JPL, cited at the bottom of every lab.</span></div>
      <div><b>Checked against reality</b><span>Each lab ends with a table comparing the model with what really happened, including where it falls short.</span></div>
      <div><b>Live where it matters</b><span>Satellite orbits refresh every day from public tracking data; the planets and Moon are worked out for the moment you open the page.</span></div>
      <div><b>Free and open</b><span>No account, no ads, no tracking. It works on any phone with a browser.</span></div>
    </div>
    <p><b>Tonight, at the top.</b> The planets come from JPL’s approximate planet positions (Standish and Williams), the Sun and Moon from short standard series, bright stars from the Hipparcos catalogue: the same code as <a href="tonight.html" style="color:var(--lox)">Tonight’s Sky</a>, good to well under a degree, which is far finer than the eye needs. Times are the best moment to look, between sunset and sunrise. This page asks no weather service: a cloud word appears only if Tonight’s Sky fetched a forecast (Open-Meteo) for your place in the last 12 hours, and it says so. “Next in the sky” is the soonest of the next full or new Moon (worked out here), a meteor shower peak (Meteor Showers’ list) and a total solar eclipse (Eclipse Lab’s list).</p>
    <p><b>Your day.</b> The five circles read what the Sky Riddle, Moon Diary, Sky Games, Cosmic Calendar and Sky Passport pages keep on this phone. This page only reads them; it never writes or sends them.</p>
    <table class="chk" id="homechk"><thead><tr><th scope="col">Check</th><th scope="col">Result</th><th scope="col">Verdict</th></tr></thead><tbody></tbody></table>
  </details>

  <footer>Golapada is an independent project, not affiliated with ISRO, NASA, ESA, JPL, SpaceX or CelesTrak. Mission data from their public reports and from the sources cited on each page. Satellite orbits from CelesTrak; orbit library satellite.js (MIT).</footer>
</div>
<script>
{HOME_JS}
</script>
{TODAY_JS}
'''
OUT.write_text(page, encoding="utf-8")
print("labs", len(LABS))
