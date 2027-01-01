"""Build the Golapada website from the app pages in this folder.

Reads every app page, adds a shared navigation bar, turns links between the
apps into relative links, and writes the result to ./site/. The app files
themselves are left untouched, so each can still be published on its own.

Run:  py build_site.py
"""
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
OUT = HERE / "site"
import sys as _sys
_sys.path.insert(0, str(HERE / "tools"))
from merges import MERGES, PART_OF, HUBS, HINDI_GONE, slug, href_for  # noqa: E402

# page file -> (nav label, published artifact id that other pages link to)
PAGES = [
    ("index.html", "Home", "VEHMzzQ5FUTWq6JxoK3tf3"),
    ("me.html", "My Space", None),
    ("weather.html", "Weather", None),
    ("born.html", "Astrology", None),
    ("tonight.html", "Tonight", "3aUGRPdpk6vgQBkzKSAZWb"),
    ("stars.html", "Connect the stars", None),
    ("my-sky.html", "My constellation", None),
    ("postcard.html", "Postcard", None),
    ("sky-music.html", "Sky music", None),
    ("riddle.html", "Riddle", None),
    ("moon-diary.html", "Moon Diary", None),
    ("light-mail.html", "Light Mail", None),
    ("my-year.html", "My year", None),
    ("sky-games.html", "Sky games", None),
    ("star-party.html", "Star Party Kit", None),
    ("sky-guide.html", "Sky Guide", None),
    ("sky-year.html", "Sky Year", None),
    ("cosmic-calendar.html", "Cosmic Calendar", None),
    ("time-capsule.html", "Time capsule", None),
    ("sundial.html", "Sundial", None),
    ("see-a-launch.html", "See a Launch", None),
    ("line-up.html", "Moon Behind a Landmark", None),
    ("solar-walk.html", "Solar Walk", None),
    ("science-mission.html", "Science Mission", None),
    ("pulsar.html", "Find the Pulsar", None),
    ("window.html", "Astronaut's Window", None),
    ("earth-from-above.html", "Earth", "DgLUJmgCAWUQ5pQsEG9Afj"),
    ("satellite-watch.html", "Live satellites", "HRrym68cV7YcEbuycixy2p"),
    ("space-weather.html", "Space weather", "JPono7cjiSTiPThfrCKzXm"),
    ("meteor-showers.html", "Meteors", "B9gJ3NAKrKPaDJoWTrXMDj"),
    ("asteroid-watch.html", "Asteroids", "GWeaBcDHjRt3WGzY3vBMwH"),
    ("eclipse-lab.html", "Eclipses", "LvmyiUbgkuDqYbgSpd2UcW"),
    ("isro-launches.html", "ISRO launches", "1JsMBgZn6sVaugdKpqyuWz"),
    ("launch-watch.html", "Launches now", "DXjz74y1pXCSzx7CQ1DmWy"),
    ("starship-catch.html", "Catch", "D2UgmPBXpzcKUxY7qnzQdB"),
    ("rocket-lab.html", "Rockets", "4ZaBFQRVW2jUmBzCpVSHiU"),
    ("navic-lab.html", "NavIC", "DTgnmQzwPso42LJYg5ZR7w"),
    ("satnav-lab.html", "Find me", None),
    ("space-debris-lab.html", "Debris", "QNYG3ukJSGU1rWvASCXXJx"),
    ("gaganyaan-lab.html", "Gaganyaan", "6wABpadDbgD2bTpGxGxfFW"),
    ("chandrayaan-3.html", "Moon", "XUK9zxrq87WJyK17kfWNLF"),
    ("chandrayaan-4.html", "Chandrayaan-4", None),
    ("mangalyaan.html", "Mangalyaan", "Q5T2DFByz6EPAzpzHmgXSE"),
    ("mars-landing-lab.html", "Landing", "7DJKbEScJuDeNiYbadxjZ9"),
    ("mars-campaign.html", "Mars", "T7vLYNDGc7GY4DEWtM2hwF"),
    ("solar-system-lab.html", "Planets", "D6UzQQEY6ngBZNt9xur2q2"),
    ("orbit-art.html", "Orbit Art", None),
    ("gravity-assist-lab.html", "Flybys", "PrNazFz9h9iZwcTgoZufjY"),
    ("ion-engine-lab.html", "Ion engines", "3fbbRqFRksvudZPdzmVq4w"),
    ("touch-the-sun.html", "Sun", "PnkK14ys8Py76PPtzFJqjn"),
    ("aditya-l1.html", "Aditya-L1", None),
    ("lagrange-lab.html", "L-points", "21WDJwTNzvBc2rM3Ajv5aH"),
    ("voyager-now.html", "Voyager", "WrQw7GKArg2WtZNMSwZjc8"),
    ("milky-way-atlas.html", "Galaxy", "2z13hH9Do9mCvREK8BHAhz"),
    ("telescope-lab.html", "Telescopes", "WLHTz37drfmw38LnwAXFX9"),
    ("exoplanet-explorer.html", "Exoplanets", "TYsrHB7Nchm1y7yuMq6BfG"),
    ("black-hole-lab.html", "Black holes", "4cEbohQeaFS4ezqs2R8Ahb"),
    ("spacecraft-archive.html", "Missions", "RDxM4WQDNdVSRngpy9R218"),
    ("reentry-lab.html", "Re-entry", "NjXosYNX9sCeCWVThB7VhT"),
    ("one-sky-lab.html", "One Sky", "8wnKFX4tTwV3Sbd2jBAzWD"),
    ("space-startups.html", "Startups", "HhFgwUCGEZ5j2hX9fxbfUw"),
    ("mars-now.html", "Mars Now", "TNHJm7P3s6KexxvzuzMmvC"),
    ("mars-colony.html", "Mars Colony", "7EGmfterTeg3v4BUyabPFb"),
    ("iss-life.html", "ISS life", "NmwH9bRA3aKx2z3ne6ML9a"),
    ("eht-lab.html", "EHT image", "8QPXVMdauJm4FsNHS1E3mJ"),
    ("comets.html", "Comets", "KrfT2qHJ9aqVXTdYxaHVtW"),
    ("moon-sites.html", "Moon sites", "JFxeoytjsLMCNWioRN5c37"),
    ("planetary-defense-lab.html", "Defense", "UtRh4Wahi2S7pytfcBcXBc"),
    ("schools.html", "For schools", "7nffqBM7LHBTznHTZ5fA5M"),
    ("space-day.html", "Space Day", "XFqC8strPfM51DbXvPesFT"),
    ("worksheets.html", "Worksheets", "WL3LspZGoLK2qfmncyT82E"),
    ("kundli.html", "Kundli", "C8ntFThDwqkmPm57vvf5AV"),
    ("know-yourself.html", "Know yourself", "BiWch6C6JQdo3dK5HbAZ2J"),
    ("reading-test.html", "Reading test", "K6rUB5qQc5PdkKot6hzHoQ"),
    ("aryabhata-lab.html", "Aryabhata", "LaFFtHTwWZh7EiU6gL9F8Z"),
    ("eratosthenes.html", "Eratosthenes", None),
    ("jupiter-moons.html", "Galileo", None),
    ("bhaskara.html", "Bhaskara", None),
    ("newton.html", "Newton", None),
    ("einstein.html", "Einstein", None),
    ("passport.html", "Passport", None),
    ("saha.html", "Saha", None),
    ("chandrasekhar.html", "Chandrasekhar", None),
    ("sky-colour.html", "Sky colour", None),
    ("hubble.html", "Hubble", None),
    ("precession.html", "Precession", None),
    ("quakes.html", "Quakes", None),
    ("outdoors.html", "Outdoors", None),
    ("fires.html", "Fires", None),
    ("rivers.html", "Rivers", None),
    ("sea.html", "Sea", None),
    ("indian-astronomy.html", "Indian astronomy", "Ud4noTfngQSDCp9kByDHYY"),
    ("vedas.html", "Vedas map", None),
    ("nalanda.html", "Nalanda", "9GzdyyvJ8zRcBAznWXM37B"),
    ("starship-through-time.html", "Through time", "4jbD63EEZBxcEbE7WXseMN"),
    ("clues-in-old-books.html", "Old books", "RHr7yep3A95fUrPY78nS57"),
    ("weekly.html", "This week", "9ac5wSwHMBS4HUMmdwtM4a"),
    ("facts.html", "Numbers", None),
    ("about.html", "About", "Sr4HjpkwPpx5d1mojsoH2v"),
]

# Bigger touch targets on every page (found by the 24 Nov 2026 audit: sliders 16 px, quiz taps 21 px, ticks 13 px)
TOUCH_CSS = ("<style>input[type=range]{min-height:32px}"
             "input[type=checkbox],input[type=radio]{min-width:22px;min-height:22px}"
             ".gq details summary{padding:7px 0}details.gx>summary{padding:6px 0}"
             "@media (pointer:coarse){summary{min-height:32px}}</style>")
# The menu: every page sits in exactly one group (the build stops if a page is missing or doubled).
# Desktop shows the group names; each opens its own list. Phones get one Menu button with every group
# and a "Find a lab" box. Labels here are the menu's words; PAGES keeps the short names used elsewhere.
NAV_GROUPS = [
    ("Today", [("me.html", "My Space"), ("weather-outdoors.html", "Weather and outdoors"), ("weekly.html", "This week"),
               ("facts.html", "Space in numbers"), ("passport.html", "Sky Passport"), ("riddle.html", "Sky Riddle"), ("sky-games.html", "Sky Games"),
               ("postcard.html", "Sky Postcard"), ("moon-diary.html", "Moon Diary"), ("sky-music.html", "Sky Music"), ("light-mail.html", "Light Mail"), ("sundial.html", "Make a sundial"), ("time-capsule.html", "Sky Time Capsule"), ("cosmic-calendar.html", "The Cosmic Calendar"), ("sky-year.html", "Your Sky Year")]),
    ("Night sky", [("tonight.html", "Tonight's sky"), ("sky-guide.html", "Sky Guide"), ("science-mission.html", "Science Mission"), ("line-up.html", "Moon behind a landmark"), ("window.html", "Astronaut's Window"), ("stars.html", "Connect the stars"), ("my-sky.html", "Draw your own constellation"),
                   ("satellite-watch.html", "Live satellites"), ("meteor-showers.html", "Meteor showers"),
                   ("eclipse-lab.html", "Eclipses"), ("comets.html", "Comets"), ("telescope-lab.html", "Telescopes")]),
    ("Live Earth", [("earth-from-above.html", "Earth from above"), ("live-earth.html", "Quakes, fires, rivers, sea"),
                    ("space-weather.html", "Space weather"), ("asteroid-watch.html", "Asteroid watch")]),
    ("India", [("launches.html", "Launches"), ("gaganyaan-lab.html", "Gaganyaan"), ("moon.html", "The Moon"),
               ("mangalyaan.html", "Mangalyaan"), ("aditya-l1-lagrange.html", "Aditya-L1 and L-points"),
               ("navic.html", "NavIC"), ("space-startups.html", "Space startups")]),
    ("Rockets", [("see-a-launch.html", "See a launch"), ("rocket-lab.html", "Rocket lab"), ("starship-catch.html", "Starship catch"),
                 ("reentry-lab.html", "Re-entry"), ("iss-life.html", "Life on the ISS"), ("space-debris-lab.html", "Space debris"),
                 ("planetary-defense-lab.html", "Planetary defense"), ("ion-engine-lab.html", "Ion engines"),
                 ("gravity-assist-lab.html", "Gravity assists"), ("mars.html", "Mars"), ("one-sky-lab.html", "One Sky")]),
    ("Planets", [("solar-system-lab.html", "Solar system"), ("solar-walk.html", "Solar walk"), ("orbit-art.html", "Orbit Art"), ("touch-the-sun.html", "Touch the Sun"),
                 ("voyager-now.html", "Voyager now"), ("milky-way-atlas.html", "Milky Way atlas"),
                 ("exoplanet-explorer.html", "Exoplanets"), ("black-holes.html", "Black holes"),
                 ("spacecraft-archive.html", "Every mission")]),
    ("Discoveries", [("aryabhata-lab.html", "Aryabhata"), ("discoveries.html", "Do what they did"), ("pulsar.html", "Find the Pulsar"),
                     ("indian-astronomy-vedas.html", "Indian astronomy and the Vedas"), ("nalanda.html", "Nalanda"),
                     ("old-records.html", "Old books, ancient numbers")]),
    ("You", [("my-year.html", "Your Year in the Sky"), ("astrology.html", "Space birthday and kundli"), ("personality.html", "Know yourself")]),
    ("Teachers", [("teachers.html", "For teachers"), ("star-party.html", "Star Party Kit"), ("about.html", "About Golapada")]),
]

NAV_CSS = """<style>
.sa-nav{position:sticky;top:env(safe-area-inset-top,0px);z-index:50;background:rgba(4,6,11,.95);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-bottom:1px solid #1f2a38}
.sa-nav .sa-bar{max-width:1200px;margin:0 auto;display:flex;align-items:center;gap:2px;padding-block:6px;padding-left:max(12px,env(safe-area-inset-left,0px));padding-right:max(12px,env(safe-area-inset-right,0px))}
.sa-nav a,.sa-nav button{font-family:"Saira Condensed","Arial Narrow",sans-serif;font-weight:600;font-size:14px;letter-spacing:.07em;text-transform:uppercase;line-height:1.2;white-space:nowrap}
.sa-nav a{color:#a9b4c2;text-decoration:none;padding:6px 9px;border-radius:4px}
.sa-nav a:hover{color:#e7edf3;background:#121a25}
.sa-nav a:focus-visible,.sa-nav button:focus-visible,.sa-nav input:focus-visible{outline:2px solid #e8c46a;outline-offset:1px}
.sa-nav a.sa-brand{color:#ffa24a;font-weight:700;font-size:15px;margin-right:6px;flex:none}
.sa-nav a.sa-brand[aria-current="page"]{color:#0a0d12;background:#ffa24a}
.sa-nav .sa-g{display:flex;gap:2px;flex:1 1 auto;min-width:0}
.sa-nav button{flex:none;color:#a9b4c2;background:none;border:1px solid transparent;border-radius:4px;cursor:pointer;padding:6px 9px}
.sa-nav button:hover{color:#e7edf3;background:#121a25}
.sa-nav .sa-g button::after{content:"";display:inline-block;margin-left:5px;vertical-align:2px;border:4px solid transparent;border-top-color:currentColor;border-bottom:0}
.sa-nav .sa-g button.on{color:#e7edf3;border-color:#2c3a4d}
.sa-nav button[aria-expanded="true"]{background:#e8c46a;color:#1b1404;border-color:#e8c46a}
.sa-nav .sa-menu{display:none;color:#e7edf3;border-color:#2c3a4d;background:#121a25}
.sa-nav .sa-here{display:none;flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;color:#e7edf3;font:600 14px "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.07em;text-transform:uppercase;white-space:nowrap}
.sa-nav .sa-panel{max-width:1200px;margin:0 auto;padding:4px max(12px,env(safe-area-inset-right,0px)) 14px max(12px,env(safe-area-inset-left,0px));max-height:min(75vh,640px);overflow:auto;overscroll-behavior:contain}
.sa-nav .sa-panel[hidden],.sa-nav [hidden]{display:none!important}
.sa-nav .sa-find{width:100%;max-width:420px;box-sizing:border-box;margin:4px 0 10px;padding:8px 11px;font:15px system-ui,sans-serif;color:#e7edf3;background:#0b1017;border:1px solid #2c3a4d;border-radius:6px}
.sa-nav .sa-cols{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:6px 18px}
.sa-nav .sa-panel[data-one] .sa-cols{grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}
.sa-nav section{min-width:0}
.sa-nav .sa-panel[data-one] section{display:contents}
.sa-nav .sa-panel[data-one] h2{display:none}
.sa-nav h2{margin:6px 0 4px;font:700 12px "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#e8c46a}
.sa-nav section a{display:block;text-transform:none;letter-spacing:.02em;font-size:15.5px;padding:6px 9px;color:#c3ccd6;white-space:normal}
.sa-nav section a[aria-current="page"]{background:#e7edf3;color:#0a0d12}
.sa-nav .sa-none{color:#8f9cad;font:14px system-ui,sans-serif;margin:4px 0}
@media (max-width:1060px){.sa-nav .sa-g{display:none}.sa-nav .sa-menu,.sa-nav .sa-here{display:block}.sa-nav .sa-here{order:1}.sa-nav .sa-menu{order:2}}
@media (max-width:560px){.sa-nav .sa-cols{grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 10px}.sa-nav section a{font-size:15px;padding:6px 6px}.sa-nav .sa-find{max-width:none}}
@media print{.sa-nav{display:none}}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:60;background:#04060b}
</style>
"""

NAV_JS = """<script>
(()=>{const n=document.currentScript.previousElementSibling,p=n.querySelector('.sa-panel'),f=p.querySelector('.sa-find'),
secs=[...p.querySelectorAll('section')],none=p.querySelector('.sa-none'),btns=[...n.querySelectorAll('.sa-bar button')];let opener=null;
const filter=()=>{const q=f.value.trim().toLowerCase();let any=0;secs.forEach(s=>{let k=0;s.querySelectorAll('a').forEach(a=>{const m=!q||(a.textContent+' '+(a.dataset.k||'')).toLowerCase().includes(q)||s.dataset.n.includes(q);a.hidden=!m;k+=m});s.hidden=(p.dataset.one&&!q?s.dataset.g!==p.dataset.one:!k);any+=k&&!s.hidden});none.hidden=!!any};
const close=()=>{p.hidden=true;btns.forEach(b=>b.setAttribute('aria-expanded','false'))};
const open=(b,g)=>{if(!p.hidden&&opener===b){close();b.focus();return}opener=b;f.value='';if(g)p.dataset.one=g;else delete p.dataset.one;filter();
p.hidden=false;btns.forEach(x=>x.setAttribute('aria-expanded',String(x===b)));(g?p.querySelector('section[data-g="'+g+'"] a'):f).focus({preventScroll:true})};
btns.forEach(b=>b.onclick=()=>open(b,b.dataset.g));
f.addEventListener('input',()=>{if(f.value)delete p.dataset.one;filter()});
f.addEventListener('keydown',e=>{if(e.key==='Enter'){const a=[...p.querySelectorAll('a')].find(a=>!a.hidden&&!a.closest('[hidden]'));if(a)location.href=a.href}});
addEventListener('keydown',e=>{if(e.key==='Escape'&&!p.hidden){close();if(opener)opener.focus()}});
addEventListener('click',e=>{if(!p.hidden&&!n.contains(e.target))close()})})();
</script>
"""


_NAV_TITLES: dict = {}


_LINK = re.compile(r'(href=")([a-z0-9\-]+\.html)(#[^"]*)?(")')


def relink(src: str) -> str:
    """Links to a lab that now lives in a tab point straight at that tab (old links still forward)."""
    def sub(m):
        f = m.group(2)
        if f not in PART_OF:
            return m.group(0)
        inner = m.group(3)[1:] if m.group(3) else ""
        return f'{m.group(1)}{PART_OF[f]}#{slug(f)}{"/" + inner if inner else ""}{m.group(4)}'
    return _LINK.sub(sub, src)


def part_head(fname: str) -> str:
    """For a lab shown as a tab: opened on its own it forwards to its tab (add ?stay to stop that);
    inside the tab, links to other pages open in the whole window."""
    hub = PART_OF[fname]
    return ("<script>(()=>{if(window.top===window.self){if(!/[?&]stay\\b/.test(location.search))"
            f"location.replace('{hub}#{slug(fname)}'+(location.hash.length>1?'/'+location.hash.slice(1):''));return}}"
            "document.documentElement.classList.add('in-tab');"
            "document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href]');if(!a||a.target)return;"
            "const h=a.getAttribute('href');if(h.startsWith('#')||h.startsWith('javascript:'))return;a.target='_top'},true)})()</script>"
            "<style>html.in-tab .gcv{display:none}html.in-tab body{min-height:0!important}</style>")


def forward_page(to: str) -> str:
    return (f'<!doctype html>\n<html lang="en"><meta charset="utf-8"><title>Moved · Golapada</title>'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={to}">'
            f'<link rel="canonical" href="{SITE_URL}{to.split("#")[0]}">'
            f'<style>html,body{{background:#04060b;color:#e7edf3;font-family:system-ui,sans-serif}}a{{color:#74c7ff}}</style>'
            f'<script>location.replace({json.dumps(to)})</script>'
            f'<p style="margin:15vh auto;max-width:640px;padding:0 16px">This page has moved: <a href="{to}">continue</a>.</p></html>\n')


HUB_CSS = """<style>
:root{color-scheme:dark}html,body{background:#04060b;color:#e7edf3;margin:0}
body{font-family:"IBM Plex Sans",system-ui,sans-serif}
.hub{max-width:1200px;margin:0 auto;padding:18px max(16px,env(safe-area-inset-left,0px)) 0}
.hub .ey{font:700 12px "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#e8c46a;margin:6px 0 4px}
.hub h1{font:700 clamp(28px,5vw,44px)/1.05 "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.02em;text-transform:uppercase;margin:0 0 8px}
.hub p.ln{color:#c3ccd6;max-width:75ch;margin:0 0 14px;line-height:1.5}
.hub-tabs{position:sticky;top:calc(env(safe-area-inset-top,0px) + 45px);z-index:40;background:rgba(4,6,11,.96);display:flex;flex-wrap:wrap;gap:6px;padding:8px 0 10px;border-bottom:1px solid #1f2a38}
.hub-tabs button{font:600 15px "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#c3ccd6;background:#0b1017;border:1px solid #2c3a4d;border-radius:999px;padding:7px 14px;cursor:pointer}
.hub-tabs button:hover{color:#e7edf3;border-color:#4a5d75}
.hub-tabs button[aria-selected="true"]{background:#e8c46a;color:#1b1404;border-color:#e8c46a}
.hub-tabs button:focus-visible{outline:2px solid #74c7ff;outline-offset:2px}
.hub-frame{display:block;width:100%;border:0;min-height:70vh;background:#04060b}
.hub-alone{max-width:1200px;margin:6px auto 30px;padding:0 max(16px,env(safe-area-inset-left,0px));color:#8f9cad;font-size:13px}
.hub-alone a{color:#74c7ff}
@media (max-width:1060px){.hub-tabs{top:calc(env(safe-area-inset-top,0px) + 47px)}}
@media (max-width:560px){.hub-tabs{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:0 -16px;padding:8px 16px 10px}.hub-tabs::-webkit-scrollbar{display:none}.hub-tabs button{flex:none}}
</style>"""

HUB_JS = """<script>
(()=>{const tabs=[...document.querySelectorAll('.hub-tabs button')],f=document.getElementById('hubFrame'),alone=document.getElementById('hubAlone');
let cur='',ro=null,last=0,grow=0;
const fit=()=>{let d;try{d=f.contentDocument}catch(e){}if(!d||!d.documentElement){f.style.height='85vh';return}
  const h=Math.max(d.documentElement.scrollHeight,d.body?d.body.scrollHeight:0);
  // a page sized to the window would grow with its frame forever: stop following it after a few rounds
  if(h>last){grow=h-last<=4||h-last===grow?grow+1:0}if(grow>6)return;last=h;f.style.height=h+'px'};
const show=(id,sub,scroll)=>{const b=tabs.find(t=>t.dataset.p===id)||tabs[0];id=b.dataset.p;
  tabs.forEach(t=>{const on=t===b;t.setAttribute('aria-selected',String(on));t.tabIndex=on?0:-1});
  {const st=b.parentNode;if(st.scrollWidth>st.clientWidth)st.scrollLeft=b.offsetLeft-st.offsetLeft-(st.clientWidth-b.offsetWidth)/2}
  if(id!==cur){cur=id;last=0;grow=0;if(ro){ro.disconnect();ro=null}f.style.height='';f.title=b.textContent;
    f.src=id+'.html'+(sub?'#'+sub:'');alone.href=id+'.html?stay'}
  else if(sub){try{const el=f.contentDocument.getElementById(sub);if(el)window.scrollTo(0,f.getBoundingClientRect().top+scrollY+el.getBoundingClientRect().top-110)}catch(e){}}
  if(scroll){const t=document.querySelector('.hub-tabs');if(t.getBoundingClientRect().top<0||scroll==='top')window.scrollTo(0,document.querySelector('.hub').offsetTop+t.offsetTop-50)}};
f.addEventListener('load',()=>{fit();try{const d=f.contentDocument;ro=new ResizeObserver(fit);ro.observe(d.documentElement);if(d.body)ro.observe(d.body);
  const sub=(location.hash.split('/')[1]||'');if(sub){const el=d.getElementById(decodeURIComponent(sub));if(el)window.scrollTo(0,f.getBoundingClientRect().top+scrollY+el.getBoundingClientRect().top-110)}}catch(e){}});
const fromHash=()=>{const [id,sub]=location.hash.slice(1).split('/');show(decodeURIComponent(id||''),sub&&decodeURIComponent(sub),!!id)};
tabs.forEach((t,i)=>{t.onclick=()=>{history.replaceState(null,'','#'+t.dataset.p);show(t.dataset.p,'', 'tabs')};
  t.onkeydown=e=>{const k={ArrowRight:1,ArrowLeft:-1}[e.key];if(!k)return;const n=tabs[(i+k+tabs.length)%tabs.length];n.focus();n.click()}});
addEventListener('hashchange',fromHash);fromHash()})();
</script>"""


def hub_page(hub: str, title: str, line: str, parts: list) -> str:
    """A merged lab: a short header, one tab per original lab, and the chosen lab in a frame sized to fit."""
    import html as h
    group = next((g for g, items in NAV_GROUPS if any(f == hub for f, _ in items)), "")
    tabs = "".join(f'<button type="button" role="tab" data-p="{slug(f)}" aria-selected="false" aria-controls="hubFrame">{h.escape(t)}</button>'
                   for f, t in parts)
    return ("<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap\">\n"
            f"<title>{h.escape(title)}</title>\n{HUB_CSS}\n"
            + NAV_CSS + TOUCH_CSS + nav_html(hub)
            + f'<div class="hub"><p class="ey">{h.escape(group)} · {len(parts)} labs in one</p><h1>{h.escape(title)}</h1>'
            f'<p class="ln">{h.escape(line)}</p><div class="hub-tabs" role="tablist" aria-label="{h.escape(title)}">{tabs}</div></div>'
            '<iframe class="hub-frame" id="hubFrame" title="" loading="eager"></iframe>'
            '<p class="hub-alone">Want this part on its own page, to share or print? <a id="hubAlone" href="#">Open it alone</a>.</p>'
            + HUB_JS + "\n")


def _check_nav_groups():
    grouped = [f for _, items in NAV_GROUPS for f, _ in items]
    dup = {f for f in grouped if grouped.count(f) > 1}
    missing = [f for f, _, _ in PAGES[1:] if f not in grouped and f not in PART_OF]
    missing += [h for h in HUBS if h not in grouped]
    extra = [f for f in grouped if f not in {p[0] for p in PAGES} | HUBS] + [f for f in grouped if f in PART_OF]
    if dup or missing or extra:
        raise SystemExit(f"NAV_GROUPS out of step with PAGES: doubled {sorted(dup)}, missing {missing}, unknown {extra}")


def nav_html(current: str) -> str:
    current = PART_OF.get(current, current)
    brand_cur = ' aria-current="page"' if current == PAGES[0][0] else ""
    here, here_g, buttons, secs = "", "", [], []
    import html as _h
    titles = _NAV_TITLES or _NAV_TITLES.update({k: v[0] for k, v in lab_cards().items()}) or _NAV_TITLES
    for gi, (gname, items) in enumerate(NAV_GROUPS):
        links = []
        for fname, label in items:
            cur = ""
            if fname == current:
                cur, here, here_g = ' aria-current="page"', label, str(gi)
            full = titles.get(fname, "")
            k = f' data-k="{_h.escape(full, quote=True)}"' if full and full.lower() != label.lower() else ""
            links.append(f'<a href="{fname}"{cur}{k}>{label}</a>')
        on = ' class="on"' if here_g == str(gi) else ""
        buttons.append(f'<button type="button" data-g="{gi}"{on} aria-expanded="false" aria-controls="sa-panel">{gname}</button>')
        secs.append(f'<section data-g="{gi}" data-n="{gname.lower()}"><h2>{gname}</h2>{"".join(links)}</section>')
    return ('<nav class="sa-nav" aria-label="Golapada">'
            f'<div class="sa-bar"><a href="{PAGES[0][0]}" class="sa-brand"{brand_cur}>Golapada</a>'
            f'<div class="sa-g">{"".join(buttons)}</div>'
            f'<span class="sa-here">{here}</span>'
            '<button type="button" class="sa-menu" aria-expanded="false" aria-controls="sa-panel">Menu</button></div>'
            '<div class="sa-panel" id="sa-panel" hidden>'
            '<input class="sa-find" type="search" placeholder="Find a lab: try moon, rocket, quiz…" aria-label="Find a lab" autocomplete="off">'
            f'<div class="sa-cols">{"".join(secs)}</div><p class="sa-none" hidden>No lab matches that. Try a shorter word.</p></div></nav>\n' + NAV_JS)


# Hindi versions: <page>.hi.html, built when present, reached from a switch on the English page
# (not in the navigation bar). Machine-assisted translations; each says so at the top.
HINDI = ["gaganyaan-lab", "chandrayaan-3", "launch-watch", "eclipse-lab", "tonight", "rocket-lab", "isro-launches", "mangalyaan",
         "navic-lab", "moon-sites", "asteroid-watch", "iss-life", "solar-system-lab", "kundli", "meteor-showers"]
LANG_SWITCH = ('<p style="max-width:1200px;margin:10px auto 0;padding:0 max(16px,env(safe-area-inset-left,0px));'
               'font:500 14px/1.4 \'IBM Plex Sans\',system-ui,sans-serif;text-align:right">'
               '<a href="{href}" lang="hi" style="color:#74c7ff">हिन्दी में पढ़ें</a></p>')


# "Keep exploring": three related labs at the foot of every lab, so no page is a dead end.
# Titles and one-line descriptions come from the home page's list in tools/make_index.py.
RELATED = {
    "riddle.html": ["tonight.html", "passport.html", "stars.html"],
    "postcard.html": ["tonight.html", "stars.html", "passport.html"],
    "moon-diary.html": ["tonight.html", "postcard.html", "passport.html"],
    "sky-music.html": ["postcard.html", "stars.html", "tonight.html"],
    "my-sky.html": ["stars.html", "postcard.html", "tonight.html"],
    "orbit-art.html": ["solar-system-lab.html", "aryabhata-lab.html", "postcard.html"],
    "light-mail.html": ["voyager-now.html", "stars.html", "tonight.html"],
    "my-year.html": ["moon-diary.html", "passport.html", "time-capsule.html"],
    "sky-games.html": ["stars.html", "tonight.html", "passport.html"],
    "star-party.html": ["tonight.html", "stars.html", "moon-diary.html"],
    "sky-guide.html": ["tonight.html", "stars.html", "postcard.html"],
    "sky-year.html": ["eclipse-lab.html", "meteor-showers.html", "moon-diary.html"],
    "cosmic-calendar.html": ["light-mail.html", "asteroid-watch.html", "aryabhata-lab.html"],
    "time-capsule.html": ["moon-diary.html", "meteor-showers.html", "eclipse-lab.html"],
    "science-mission.html": ["meteor-showers.html", "tonight.html", "sky-guide.html"],
    "pulsar.html": ["eht-lab.html", "discoveries.html", "sky-music.html"],
    "window.html": ["sky-guide.html", "satellite-watch.html", "iss-life.html"],
    "see-a-launch.html": ["launches.html", "window.html", "rocket-lab.html"],
    "line-up.html": ["moon-diary.html", "postcard.html", "tonight.html"],
    "solar-walk.html": ["solar-system-lab.html", "light-mail.html", "orbit-art.html"],
    "sundial.html": ["eratosthenes.html", "indian-astronomy.html", "tonight.html"],
    "tonight.html": ["stars.html", "satellite-watch.html", "meteor-showers.html"],
    "stars.html": ["tonight.html", "indian-astronomy.html", "meteor-showers.html"],
    "earth-from-above.html": ["satellite-watch.html", "space-weather.html", "iss-life.html"],
    "satellite-watch.html": ["iss-life.html", "navic-lab.html", "space-debris-lab.html"],
    "space-weather.html": ["aditya-l1.html", "touch-the-sun.html", "earth-from-above.html"],
    "meteor-showers.html": ["comets.html", "tonight.html", "asteroid-watch.html"],
    "asteroid-watch.html": ["planetary-defense-lab.html", "comets.html", "meteor-showers.html"],
    "eclipse-lab.html": ["tonight.html", "indian-astronomy.html", "clues-in-old-books.html"],
    "isro-launches.html": ["launch-watch.html", "rocket-lab.html", "space-startups.html"],
    "launch-watch.html": ["isro-launches.html", "space-startups.html", "rocket-lab.html"],
    "starship-catch.html": ["rocket-lab.html", "reentry-lab.html", "mars-campaign.html"],
    "rocket-lab.html": ["isro-launches.html", "starship-catch.html", "ion-engine-lab.html"],
    "navic-lab.html": ["satnav-lab.html", "satellite-watch.html", "isro-launches.html"],
    "satnav-lab.html": ["navic-lab.html", "satellite-watch.html", "space-startups.html"],
    "chandrayaan-4.html": ["chandrayaan-3.html", "moon-sites.html", "rocket-lab.html"],
    "aditya-l1.html": ["lagrange-lab.html", "space-weather.html", "touch-the-sun.html"],
    "space-debris-lab.html": ["satellite-watch.html", "reentry-lab.html", "space-startups.html"],
    "gaganyaan-lab.html": ["iss-life.html", "reentry-lab.html", "isro-launches.html"],
    "chandrayaan-3.html": ["chandrayaan-4.html", "moon-sites.html", "mangalyaan.html"],
    "mangalyaan.html": ["mars-now.html", "gravity-assist-lab.html", "chandrayaan-3.html"],
    "mars-landing-lab.html": ["mars-colony.html", "mars-now.html", "reentry-lab.html"],
    "mars-campaign.html": ["mars-colony.html", "mars-now.html", "mars-landing-lab.html"],
    "solar-system-lab.html": ["gravity-assist-lab.html", "comets.html", "exoplanet-explorer.html"],
    "gravity-assist-lab.html": ["voyager-now.html", "touch-the-sun.html", "solar-system-lab.html"],
    "ion-engine-lab.html": ["rocket-lab.html", "gravity-assist-lab.html", "space-startups.html"],
    "touch-the-sun.html": ["space-weather.html", "lagrange-lab.html", "gravity-assist-lab.html"],
    "lagrange-lab.html": ["aditya-l1.html", "touch-the-sun.html", "telescope-lab.html"],
    "voyager-now.html": ["gravity-assist-lab.html", "spacecraft-archive.html", "milky-way-atlas.html"],
    "milky-way-atlas.html": ["exoplanet-explorer.html", "black-hole-lab.html", "telescope-lab.html"],
    "telescope-lab.html": ["eht-lab.html", "exoplanet-explorer.html", "lagrange-lab.html"],
    "exoplanet-explorer.html": ["telescope-lab.html", "milky-way-atlas.html", "solar-system-lab.html"],
    "black-hole-lab.html": ["eht-lab.html", "milky-way-atlas.html", "telescope-lab.html"],
    "spacecraft-archive.html": ["voyager-now.html", "isro-launches.html", "moon-sites.html"],
    "reentry-lab.html": ["gaganyaan-lab.html", "mars-landing-lab.html", "space-debris-lab.html"],
    "one-sky-lab.html": ["space-startups.html", "moon-sites.html", "navic-lab.html"],
    "space-startups.html": ["launch-watch.html", "isro-launches.html", "one-sky-lab.html"],
    "mars-now.html": ["mars-colony.html", "mars-landing-lab.html", "mangalyaan.html"],
    "mars-colony.html": ["mars-campaign.html", "mars-now.html", "mars-landing-lab.html"],
    "iss-life.html": ["gaganyaan-lab.html", "satellite-watch.html", "reentry-lab.html"],
    "eht-lab.html": ["black-hole-lab.html", "telescope-lab.html", "milky-way-atlas.html"],
    "comets.html": ["meteor-showers.html", "asteroid-watch.html", "solar-system-lab.html"],
    "moon-sites.html": ["chandrayaan-3.html", "one-sky-lab.html", "eclipse-lab.html"],
    "planetary-defense-lab.html": ["asteroid-watch.html", "comets.html", "space-debris-lab.html"],
    "kundli.html": ["tonight.html", "reading-test.html", "indian-astronomy.html"],
    "know-yourself.html": ["reading-test.html", "kundli.html", "tonight.html"],
    "reading-test.html": ["know-yourself.html", "kundli.html", "clues-in-old-books.html"],
    "aryabhata-lab.html": ["eratosthenes.html", "bhaskara.html", "indian-astronomy.html"],
    "eratosthenes.html": ["aryabhata-lab.html", "jupiter-moons.html", "tonight.html"],
    "jupiter-moons.html": ["eratosthenes.html", "newton.html", "tonight.html"],
    "bhaskara.html": ["aryabhata-lab.html", "jupiter-moons.html", "indian-astronomy.html"],
    "newton.html": ["jupiter-moons.html", "einstein.html", "satellite-watch.html"],
    "einstein.html": ["newton.html", "chandrasekhar.html", "eclipse-lab.html"],
    "passport.html": ["tonight.html", "stars.html", "jupiter-moons.html"],
    "saha.html": ["sky-colour.html", "chandrasekhar.html", "telescope-lab.html"],
    "chandrasekhar.html": ["saha.html", "black-hole-lab.html", "hubble.html"],
    "sky-colour.html": ["saha.html", "eratosthenes.html", "weather.html"],
    "hubble.html": ["chandrasekhar.html", "milky-way-atlas.html", "telescope-lab.html"],
    "precession.html": ["stars.html", "kundli.html", "clues-in-old-books.html"],
    "quakes.html": ["rivers.html", "weather.html", "earth-from-above.html"],
    "outdoors.html": ["weather.html", "fires.html", "sea.html"],
    "fires.html": ["outdoors.html", "earth-from-above.html", "weather.html"],
    "rivers.html": ["weather.html", "quakes.html", "sea.html"],
    "sea.html": ["rivers.html", "outdoors.html", "weather.html"],
    "indian-astronomy.html": ["aryabhata-lab.html", "clues-in-old-books.html", "eclipse-lab.html"],
    "nalanda.html": ["aryabhata-lab.html", "indian-astronomy.html", "clues-in-old-books.html"],
    "starship-through-time.html": ["aryabhata-lab.html", "mars-campaign.html", "indian-astronomy.html"],
    "clues-in-old-books.html": ["indian-astronomy.html", "precession.html", "eclipse-lab.html"],
    "vedas.html": ["indian-astronomy.html", "kundli.html", "me.html"],
    "weather.html": ["me.html", "space-weather.html", "earth-from-above.html"],
}
EXPLORE_CSS = ("<style>.gk{min-width:0;margin-top:8px}"
               ".gk h2{font:700 clamp(20px,3vw,26px) 'Saira Condensed','Arial Narrow',sans-serif;text-transform:uppercase;color:#e7edf3;margin:0 0 10px}"
               ".gk .gk-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}"
               ".gk a{display:flex;flex-direction:column;gap:4px;text-decoration:none;background:#0b1017;border:1px solid #1f2a38;border-left:4px solid var(--k,#74c7ff);border-radius:6px;padding:12px 14px;min-width:0}"
               ".gk a:hover,.gk a:focus-visible{border-color:var(--k,#74c7ff);outline:none}"
               ".gk b{font:700 20px 'Saira Condensed','Arial Narrow',sans-serif;text-transform:uppercase;color:#e7edf3}"
               ".gk span{font:400 13.5px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:#aeb9c6}"
               "@media print{.gk{display:none}}</style>")


def lab_cards() -> dict:
    """Title, description and colour of every lab, read from the home page's list."""
    src = (HERE / "tools" / "make_index.py").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'\(\s*"([a-z0-9\-]+\.html)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*"[^"]*"\s*,\s*"[^"]*"\s*,\s*\'(#[0-9a-fA-F]{3,6})\'\s*\)', src):
        out[m.group(1)] = (m.group(2).replace('\\"', '"'), m.group(3).replace('\\"', '"'), m.group(4))
    return out


def explore_html(fname: str, cards: dict) -> str:
    import html as h
    picks = [p for p in RELATED.get(fname, []) if p in cards and (HERE / p).exists()]
    if not picks:
        return ""
    items = "".join(f'<a href="{p}" style="--k:{cards[p][2]}"><b>{h.escape(cards[p][0])}</b><span>{h.escape(cards[p][1])}</span></a>'
                    for p in picks)
    return f'{EXPLORE_CSS}<section class="gk" aria-label="Keep exploring"><h2>Keep exploring</h2><div class="gk-g">{items}</div></section>\n'


# A thin strip at the very foot of every page: About, Privacy and a "Report a mistake" link that opens
# the GitHub issue form (.github/ISSUE_TEMPLATE/mistake.yml) with the page name filled in.
REPORT_URL = "https://github.com/jarvisss007/SPACE-PRODUCT/issues/new?template=mistake.yml&amp;page={page}&amp;title=Mistake%20on%20{page}"


def trust_strip(fname: str) -> str:
    hi = fname.endswith(".hi.html")
    about, priv, rep = ("परिचय", "निजता", "गलती बताएँ") if hi else ("About Golapada", "Privacy", "Report a mistake on this page")
    a = ' lang="hi"' if hi else ""
    return ('<p class="gt"' + a + ' style="max-width:1200px;margin:6px auto 0;padding:10px max(16px,env(safe-area-inset-left,0px)) 28px;'
            'border-top:1px solid #1f2a38;font:400 13px/1.6 \'IBM Plex Sans\',system-ui,sans-serif;color:#8a97a8">'
            f'<a href="about.html" style="color:#74c7ff">{about}</a> · <a href="about.html#privacy" style="color:#74c7ff">{priv}</a> · '
            f'<a href="{REPORT_URL.format(page=fname)}" rel="noopener" style="color:#74c7ff">{rep}</a></p>\n'
            # remember, in this browser only, that this lab was opened (ticks the guided paths on the home page)
            "<script>try{const k='golapada-seen',f=(location.pathname.split('/').pop()||'index.html').replace('.hi.html','.html'),"
            "a=JSON.parse(localStorage.getItem(k)||'[]');if(!a.includes(f)){a.push(f);localStorage.setItem(k,JSON.stringify(a.slice(-300)))}}catch(e){}</script>\n")


MONTHS = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                           "August", "September", "October", "November", "December"])}


def facts_data() -> dict:
    """Numbers for Space in Numbers (facts.html), counted at build time from data the labs already keep fresh."""
    import collections
    out = {}
    # 1. this year's launches, from Launch Watch's daily log
    lw = (HERE / "launch-watch.html").read_text(encoding="utf-8")
    Y = json.loads(re.search(r"^const YEAR=(\{.*?\});$", lw, re.M).group(1))
    L = Y["launches"]
    st = collections.Counter(r[4] for r in L)
    out["year"] = {
        "at": Y["at"], "year": Y["year"], "n": len(L),
        "status": st.most_common(),
        "country": collections.Counter(r[1] for r in L).most_common(8),
        "provider": collections.Counter(r[2] for r in L).most_common(6),
        "rocket": collections.Counter(r[3] for r in L).most_common(5),
        "month": [sum(1 for r in L if r[0][5:7] == f"{m:02d}") for m in range(1, 13)],
        "orbit": collections.Counter(r[7] or "?" for r in L).most_common(6),
        "india": [[r[0][:10], r[2], r[3], r[8], r[4]] for r in L if r[1] == "IND"],
        "last": L[-1][:5] + [L[-1][8]],
    }
    # 2. ISRO's rockets, all time, from ISRO Launches' table
    il = (HERE / "isro-launches.html").read_text(encoding="utf-8")
    rows = json.loads(re.search(r"^const L=(\[.*?\])\.map", il, re.M).group(1))
    flown = [r for r in rows if r[6] != "Planned"]
    veh = {}
    for r in flown:
        v = veh.setdefault(r[0], {"n": 0, "ok": 0, "part": 0, "fail": 0, "first": r[2], "last": r[2]})
        v["n"] += 1
        v["ok" if r[6] == "Success" else "part" if r[6] == "Partial failure" else "fail"] += 1
        v["first"] = min(v["first"], r[2]); v["last"] = max(v["last"], r[2])
    out["isro"] = {"veh": veh, "n": len(flown), "ok": sum(v["ok"] for v in veh.values()),
                   "next": sorted(([r[0], r[1], r[2], r[3]] for r in rows if r[6] == "Planned" and r[2][:1].isdigit()), key=lambda r: r[2])[:8],
                   "years": collections.Counter(r[2][:4] for r in flown).most_common(1)}
    # 3. exoplanets, from the NASA Exoplanet Archive copy used by Exoplanet Explorer
    E = json.loads((HERE / "data" / "exoplanets.json").read_text(encoding="utf-8"))
    P = E["p"]
    import subprocess
    try:
        exo_at = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "data/exoplanets.json"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except Exception:
        exo_at = ""
    hosts = collections.Counter(p[1] for p in P)
    near = min((p for p in P if p[2]), key=lambda p: p[2])
    yrs = collections.Counter(p[10] for p in P if p[10])
    out["exo"] = {"at": exo_at, "n": len(P), "stars": len(hosts),
                  "method": [[E["m"][k], c] for k, c in collections.Counter(p[9] for p in P).most_common(4)],
                  "nearest": [near[0], near[2]], "most": hosts.most_common(3),
                  "peak": yrs.most_common(1)[0], "first": min(yrs), "multi": sum(1 for h, c in hosts.items() if c > 1),
                  "earthsize": sum(1 for p in P if p[3] and 0.8 <= p[3] <= 1.25)}
    return out


def today_data() -> str:
    """Data for the home page's "Today in space", rebuilt every day:
    onthis: {"MM-DD": [[year, title, page], ...]} from every "Then and now" entry that names a full date;
    neo: the coming week's asteroid passes [name, ISO time, Moon distances, size km] from Asteroid Watch."""
    import html as h, json, math
    from datetime import datetime, timedelta, timezone
    onthis = {}
    item = re.compile(r'<li[^>]*>\s*<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', re.S)
    date = re.compile(r'\b(\d{1,2}) (' + "|".join(MONTHS) + r') (\d{4})\b')
    for fname, _, _ in PAGES:
        src = (HERE / fname).read_text(encoding="utf-8")
        k = src.find("<h2>Then and now</h2>")
        if k < 0:
            continue
        end = src.find("</section>", k)
        for m in item.finditer(src[k:end]):
            summary = m.group(1)
            ylab = re.search(r'<span class="y[^"]*">(.*?)</span>', summary, re.S)
            label = h.unescape(ylab.group(1)) if ylab else re.sub(r"<[^>]+>", " ", summary)[:12]
            # the entry's own year(s): "1978", "2023–24" -> 2023, 2024; only dates in those years count
            years = set(re.findall(r"\d{4}", label))
            for a, b in re.findall(r"(\d{4})\s*[–-]\s*(\d{2})\b", label):
                years.add(a[:2] + b)
            title = h.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'<span class="(y|tag)[^"]*">.*?</span>', "", summary, flags=re.S)))
            title = re.sub(r"\s+", " ", title).replace("+", "").strip()
            title = re.sub(r"^(\d{4}(\s*[–-]\s*\d{2,4})?|~?\d{3,4}s?)\s+", "", title)  # drop a repeated year
            title = re.sub(r"^(\d{1,2}\s+)?(" + "|".join(m[:3] for m in MONTHS) + r")[a-z]*\.?\s+\d{4}\s+", "", title)  # and a leading "Nov 2026"
            text = re.sub(r"<[^>]+>", " ", m.group(0))
            for d in date.finditer(text):
                day, mon, yr = int(d.group(1)), MONTHS[d.group(2)], d.group(3)
                before = text[max(0, d.start() - 12):d.start()].lower()
                if not 1 <= day <= 31 or (years and yr not in years) or "as of" in before or "until" in before:
                    continue
                row = [yr, title, fname]
                lst = onthis.setdefault(f"{mon:02d}-{day:02d}", [])
                if not any(r[1] == title for r in lst):
                    lst.append(row)
    for lst in onthis.values():
        lst.sort(key=lambda r: r[0])
    neo = []
    aw = (HERE / "asteroid-watch.html").read_text(encoding="utf-8")
    m = re.search(r"^const NEO=(\{.*?\});$", aw, re.M)
    if m:
        now = datetime.now(timezone.utc)
        for des, cd, dist, _v, hmag, diam in json.loads(m.group(1)).get("close", []):
            t = datetime.strptime(cd, "%Y-%b-%d %H:%M").replace(tzinfo=timezone.utc)
            if (now - timedelta(days=1) <= t <= now + timedelta(days=8)) or (now - timedelta(days=30) <= t < now and dist / 0.00256956 < 5):  # past close passes feed "since your last visit"
                size = diam if diam else (1329 / math.sqrt(0.14) * 10 ** (-hmag / 5) if hmag else None)
                neo.append([des, t.strftime("%Y-%m-%dT%H:%MZ"), round(dist / 0.00256956, 2), round(size, 3) if size else None])
    # question of the day: every English lab quiz question, with its answer and lab
    quiz = []
    for f in sorted((HERE / "quizzes").glob("*.json")):
        if f.stem.endswith(".hi") or not (HERE / f"{f.stem}.html").exists():
            continue
        for q in json.loads(f.read_text(encoding="utf-8")).get("questions", []):
            quiz.append([q["q"], q["a"], f"{f.stem}.html"])
    # coming up in the sky: meteor shower peaks (Meteor Showers' own list) and the total solar eclipses in the Eclipse Lab
    showers = []
    ms = (HERE / "meteor-showers.html").read_text(encoding="utf-8")
    for nm, mo, dy, zhr in re.findall(r"\['[A-Z]{3}','([^']+)',(\d+),(\d+),[^,]+,[^,]+,[^,]+,(null|\d+),", ms):
        showers.append([nm, int(mo), int(dy), None if zhr == "null" else int(zhr)])
    ecl = (HERE / "eclipse-lab.html").read_text(encoding="utf-8")
    mon3 = {m[:3]: i for m, i in MONTHS.items()}
    eclipses = sorted({(f"{y}-{mon3[mo]:02d}-{d}", label) for y, mo, d, label in
                       re.findall(r"'(\d{4})([A-Z][a-z]{2})(\d{2})T':'(\d{1,2} [A-Za-z]+ \d{4} · total · [^']+)'", ecl)})
    # the space station's orbit (two-line elements), refreshed daily inside Tonight's Sky by tools/refresh_tle.py
    iss = None
    m = re.search(r'\["ISS \(ZARYA\)",\s*"(1 25544[^"]+)",\s*"(2 25544[^"]+)"', (HERE / "tonight.html").read_text(encoding="utf-8"))
    if m:
        iss = [m.group(1), m.group(2)]
    # launches of the past 30 days, from Launch Watch's daily year log: [time, country, rocket, name, status]
    recent = []
    lw = (HERE / "launch-watch.html").read_text(encoding="utf-8")
    m = re.search(r"^const YEAR=(\{.*?\});$", lw, re.M)
    if m:
        now = datetime.now(timezone.utc)
        for r in json.loads(m.group(1)).get("launches", []):
            try:
                t = datetime.strptime(r[0][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            if now - timedelta(days=30) <= t <= now:
                recent.append([t.strftime("%Y-%m-%dT%H:%MZ"), r[1], r[3], r[8], r[4]])
    # labs added in the past 60 days (date of the commit that first added the file)
    import subprocess
    newlabs = []
    for fname, label, _ in PAGES:
        try:
            d = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cs", "--", fname], cwd=HERE, capture_output=True, text=True).stdout.split()
        except Exception:
            d = []
        if d and d[-1] >= (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d") and fname not in ("index.html", "about.html", "weekly.html", "aaj.html"):
            newlabs.append([d[-1], fname, label])
    newlabs.sort(reverse=True)
    return json.dumps({"onthis": onthis, "neo": neo, "quiz": quiz, "showers": showers, "eclipses": [list(e) for e in eclipses], "iss": iss,
                       "recent": recent, "newlabs": newlabs},
                      ensure_ascii=False, separators=(",", ":"))


# The "Today" line at the top of each lab: what each lab shows besides its own history anniversaries.
DAILY = {
    "tonight.html": {"moon": 1, "showers": 1, "eclipses": 1},
    "kundli.html": {"moon": 1}, "indian-astronomy.html": {"moon": 1}, "aryabhata-lab.html": {"moon": 1},
    "moon-sites.html": {"moon": 1}, "chandrayaan-3.html": {"moon": 1, "launch": "india"},
    "eclipse-lab.html": {"moon": 1, "eclipses": 1},
    "meteor-showers.html": {"moon": "glare", "showers": 1}, "comets.html": {"showers": 1, "neo": 1},
    "planetary-defense-lab.html": {"neo": 1}, "space-debris-lab.html": {"neo": 0},
    "isro-launches.html": {"launch": "india"}, "gaganyaan-lab.html": {"launch": "india"}, "space-startups.html": {"launch": "india"},
    "navic-lab.html": {"launch": "india"}, "mangalyaan.html": {"launch": "india"},
    "satnav-lab.html": {"launch": "india"}, "chandrayaan-4.html": {"moon": 1, "launch": "india"}, "aditya-l1.html": {"eclipses": 0},
    "rocket-lab.html": {"launch": 1}, "starship-catch.html": {"launch": 1}, "iss-life.html": {"launch": 1},
    "touch-the-sun.html": {"eclipses": 1}, "space-weather.html": {"eclipses": 0},
}
DAY_CSS = ("<style>.gday{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:baseline;background:#0b1017;border:1px solid #1f2a38;"
           "border-left:4px solid #74c7ff;border-radius:8px;padding:9px 14px;font:400 14px/1.5 'IBM Plex Sans',system-ui,sans-serif;color:#c3ccd6;min-width:0}"
           ".gday[hidden]{display:none}.gday .gd-k{font:700 12.5px 'Saira Condensed','Arial Narrow',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#74c7ff}"
           ".gday .gd-i{min-width:0}.gday b{color:#e7edf3;font-weight:600}@media print{.gday{display:none}}</style>")


def day_block(fname: str, data: dict, moon_js: str) -> str:
    """The Today line for one lab: a placeholder plus the shared script with this lab's data."""
    import json
    want = DAILY.get(fname, {})
    day = {"hist": [[md, r[0], r[1]] for md, rows in data["onthis"].items() for r in rows if r[2] == fname]}
    if want.get("moon"):
        day["moon"] = want["moon"]
    for k in ("showers", "eclipses", "neo"):
        if want.get(k):
            day[k] = data[k]
    if want.get("launch"):
        day["launch"] = want["launch"]
    if not (day["hist"] or len(day) > 1):
        return ""
    js = (HERE / "tools" / "daily.js").read_text(encoding="utf-8")
    js = js.replace("/*golapada-day*/null", json.dumps(day, ensure_ascii=False, separators=(",", ":")), 1)
    js = js.replace("/*golapada-moon*/", moon_js if day.get("moon") else "", 1)
    return DAY_CSS + '<div class="gday" id="gday" hidden aria-live="polite"></div>\n' + js


# Classroom: a "Classroom view" button on every lab (big text for a projector, extras hidden; ?classroom=1 opens
# straight into it) and, where lessons/<lab>.json exists, a "Teach this lab" fold with the NCERT link, a timed
# 40-minute plan and a printable worksheet whose answer key stays hidden until the teacher shows it.
CLASS_CSS = ("<style>.gcv{max-width:1200px;margin:8px auto 0;padding:0 max(16px,env(safe-area-inset-left,0px));display:flex;justify-content:flex-end}"
             ".gcv button{font:600 13px 'Saira Condensed','Arial Narrow',sans-serif;letter-spacing:.08em;text-transform:uppercase;background:#121a25;color:#e7edf3;"
             "border:1px solid #2c3a4d;border-radius:6px;padding:7px 12px;min-height:34px;cursor:pointer}.gcv button:focus-visible{outline:2px solid #74c7ff;outline-offset:2px}"
             "html.classroom body{font-size:20px}html.classroom .sa-nav,html.classroom .gs,html.classroom .gday,html.classroom .gk,html.classroom .gt,"
             "html.classroom footer,html.classroom .gq{display:none!important}html.classroom .wrap{max-width:1500px}"
             "html.classroom h1{font-size:clamp(40px,5vw,72px)}html.classroom p,html.classroom li,html.classroom td{font-size:1.1em}"
             "@media print{.gcv{display:none}}</style>")
CLASS_JS = ("<script>(()=>{const b=document.getElementById('gcvBtn');if(!b)return;const H=document.documentElement;"
            "const set=on=>{H.classList.toggle('classroom',on);b.textContent=on?'Leave classroom view':'Classroom view';b.setAttribute('aria-pressed',on)};"
            "b.onclick=()=>set(!H.classList.contains('classroom'));addEventListener('keydown',e=>{if(e.key==='Escape'&&H.classList.contains('classroom'))set(false)});"
            "if(/[?&]classroom=1/.test(location.search))set(true)})();</script>")
TEACH_CSS = ("<style>.gtch{background:#0b1017;border:1px solid #1f2a38;border-left:4px solid #5fd6a0;border-radius:8px;padding:14px 16px;min-width:0}"
             ".gtch>summary{cursor:pointer;list-style:none;font:700 19px 'Saira Condensed','Arial Narrow',sans-serif;text-transform:uppercase;color:#5fd6a0}"
             ".gtch>summary::-webkit-details-marker{display:none}.gtch>summary::before{content:'▸ ';color:#e8c46a}.gtch[open]>summary::before{content:'▾ '}"
             ".gtch>summary:focus-visible{outline:2px solid #74c7ff;outline-offset:2px}.gtch h3{font:700 17px 'Saira Condensed','Arial Narrow',sans-serif;text-transform:uppercase;color:#e7edf3;margin:14px 0 6px}"
             ".gtch li,.gtch p{font-size:14.5px;color:#d6dde5}.gtch ol{padding-left:22px}.gtch .tm{display:inline-block;min-width:3.2em;color:#e8c46a;font-weight:600}"
             ".gtch .ans{display:none;color:#5fd6a0}.gtch.showans .ans{display:block}.gtch .bar{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}"
             ".gtch button{font:600 13px 'Saira Condensed','Arial Narrow',sans-serif;letter-spacing:.06em;text-transform:uppercase;background:#121a25;color:#e7edf3;border:1px solid #2c3a4d;border-radius:6px;padding:7px 12px;min-height:34px;cursor:pointer}"
             "@media print{body.print-ws *{visibility:hidden}body.print-ws .gtch .ws,body.print-ws .gtch .ws *{visibility:visible}"
             "body.print-ws .gtch .ws{position:absolute;left:0;top:0;width:100%;color:#000}body.print-ws .gtch .ws li,body.print-ws .gtch .ws p,body.print-ws .gtch .ws h3{color:#000}}</style>")


def teach_block(fname: str) -> str:
    import html as h, json
    f = HERE / "lessons" / (fname[:-5] + ".json")
    if not f.exists():
        return ""
    try:
        L = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        print(f"note: {f.name} is not valid JSON; skipped")
        return ""
    e = h.escape
    nc = "".join(f"<li>Class {e(str(c.get('class','')))} · {e(c.get('subject',''))} · {e(c.get('chapter',''))}</li>" for c in L.get("ncert", []))
    ob = "".join(f"<li>{e(o)}</li>" for o in L.get("objectives", []))
    st = "".join(f"<li><span class=\"tm\">{int(x.get('min',0))} min</span> {e(x.get('do',''))}</li>" for x in L.get("steps", []))
    ws = "".join(f"<li>{e(q.get('q',''))}<span class=\"ans\">Answer: {e(q.get('a',''))}</span></li>" for q in L.get("worksheet", []))
    ex = L.get("exit") or {}
    mc = "".join(f"<li>{e(m)}</li>" for m in L.get("misconceptions", []))
    title = re.sub(r"\.html$", "", fname).replace("-", " ").title()
    return (TEACH_CSS + f'<details class="gtch"><summary>Teach this lab: a 40-minute lesson</summary>'
            f'<h3>Fits the NCERT books</h3><ul>{nc}</ul><h3>By the end, students can</h3><ul>{ob}</ul>'
            f'<h3>The lesson, minute by minute</h3><ol>{st}</ol>'
            f'<div class="ws"><h3>Worksheet: {e(title)}</h3><p>Name: ______________________ Class: ______</p><ol>{ws}</ol>'
            f'<h3>Exit ticket</h3><p>{e(ex.get("q",""))}<span class="ans">Answer: {e(ex.get("a",""))}</span></p></div>'
            f'<h3>Watch for these mix-ups</h3><ul>{mc}</ul>'
            '<div class="bar"><button type="button" onclick="this.closest(\'.gtch\').classList.toggle(\'showans\')">Show or hide the answer key</button>'
            '<button type="button" onclick="document.body.classList.add(\'print-ws\');print();setTimeout(()=>document.body.classList.remove(\'print-ws\'),500)">Print the worksheet</button></div>'
            '<p class="note" style="font-size:12.5px;color:#8a97a8;margin-top:8px">Free to print and use in class. The answer key prints only if it is showing.</p></details>\n')


def tonight_engine() -> str:
    """For the home page's Tonight hero: Tonight's Sky's Sun, Moon, horizon maths, bright stars, city list,
    night finder and its list of tonight's sights (buildList), cut from tonight.html so both pages agree."""
    t = (HERE / "tonight.html").read_text(encoding="utf-8")

    def cut(a: str, b: str, keep_b: bool) -> str:
        i = t.index(a)
        j = t.index(b, i)
        return t[i:j + (len(b) if keep_b else 0)]
    return "\n".join([cut("function sun(jd)", "\n// start on the place saved", False),
                      cut("function crossing(", "return {noon,end,sunAlt,set,dusk,dark,dawn,rise,t0,t1}}", True),
                      cut("const XS=", "slice(0,8).sort((a,b)=>a.t-b.t)}", True)])


# the satellites Sky Guide and Sky Games show: catalogue name -> (short name, description, rough
# magnitude at 1,000 km and half lit; the stations and Hubble from published standard magnitudes, the rest a guess of 3-4)
SAT_PICK = {
    "ISS (ZARYA)": ("ISS", "the International Space Station", -1.8),
    "CSS (TIANHE)": ("Tiangong", "China's Tiangong space station", -1.0),
    "HST": ("Hubble", "the Hubble Space Telescope", 2.2),
    "ENVISAT": ("Envisat", "the retired European satellite Envisat", 3.0),
    "SL-16 R/B": ("Zenit stage", "a spent Zenit rocket stage (one of the largest in orbit)", 3.0),
    "GSLV R/B": ("GSLV stage", "a spent upper stage of India's GSLV rocket", 4.0),
}


def build() -> None:
    import json
    cards = lab_cards()
    today = today_data()
    tdata = json.loads(today)
    _k = (HERE / "kundli.html").read_text(encoding="utf-8")
    _a = _k.index("const D2R=Math.PI/180,nrm=")
    _e = "return {lon:nrm(Lp+sl/1e6+dpsi),lat,meanNode,trueNode,dpsi}}"
    moon_js = _k[_a:_k.index(_e, _a) + len(_e)]
    missing = [f for f in RELATED if f not in cards] + [p for v in RELATED.values() for p in v if p not in cards]
    if missing:
        print(f"note: no home-page card for {sorted(set(missing))}")
    OUT.mkdir(exist_ok=True)
    _check_nav_groups()
    id_to_file = {aid: fname for fname, _, aid in PAGES}
    hindi = []  # Hindi pages were removed on 7 December 2026 (see HINDI_GONE in tools/merges.py)
    # Sky Guide and Sky Games: the orbits of a few bright satellites, cut from Satellite Watch's daily snapshot
    # (tools/refresh_tle.py rewrites its TLE line from CelesTrak), and its Sun-and-shadow test, so there is one copy
    _sw = (HERE / "satellite-watch.html").read_text(encoding="utf-8")
    _tl, _seen = json.loads(re.search(r"^const TLE=(\[.*?\]);\s*$", _sw, re.M).group(1)), set()
    _pick = []
    for _r in _tl:
        _n = _r[0].strip()
        if _n in SAT_PICK and _n not in _seen:
            _seen.add(_n)
            _pick.append(_r[:4] + list(SAT_PICK[_n]))
    _pick.sort(key=lambda r: list(SAT_PICK).index(r[0].strip()))
    sat_tle = json.dumps(_pick, ensure_ascii=False, separators=(",", ":"))
    _s0 = _sw.index("function sunECI(")
    sat_sun = _sw[_s0:_sw.index("\n", _sw.index("function sunlit(", _s0))]
    # Astronaut's Window: Satellite Watch's coastlines (Natural Earth 1:110m land), so there is one copy
    sat_land = re.search(r"^const LAND=(\[.*?\]);\s*$", _sw, re.M).group(1)
    for fname in [f for f, _, _ in PAGES] + hindi:
        src = (HERE / fname).read_text(encoding="utf-8")
        hi = fname.replace(".html", ".hi.html")
        if hi in hindi:
            # the English page offers its Hindi version just under the navigation
            src = src.replace('<div class="wrap">', LANG_SWITCH.format(href=hi) + '<div class="wrap">', 1)
        if fname.endswith(".hi.html"):
            # and every Hindi page offers its English original in the same place
            src = src.replace('<div class="wrap">', LANG_SWITCH.format(href=fname.replace(".hi.html", ".html"))
                              .replace(' lang="hi"', ' lang="en"').replace("हिन्दी में पढ़ें", "Read in English") + '<div class="wrap">', 1)
        src = inline_libs(src, fname)
        # links between apps become relative, so the site works as one unit
        src = re.sub(r"https://claude\.ai/artifact/([A-Za-z0-9]+)",
                     lambda m: id_to_file.get(m.group(1), m.group(0)), src)
        marker = '<div class="wrap">'
        if marker not in src:
            raise SystemExit(f"{fname}: no {marker} to place the navigation before")
        if fname in PART_OF:  # shown as a tab of a merged lab: no menu of its own
            src = src.replace(marker, TOUCH_CSS + part_head(fname) + marker, 1)
        else:
            src = src.replace(marker, NAV_CSS + TOUCH_CSS + nav_html(fname) + marker, 1)
        if fname in RELATED:  # labs: the Classroom view button sits just under the navigation
            src = src.replace(marker, CLASS_CSS + '<div class="gcv"><button type="button" id="gcvBtn" aria-pressed="false">Classroom view</button></div>' + CLASS_JS + marker, 1)
        if fname == "me.html":  # My Space: the Moon and planet maths, plus meteor peaks and eclipses
            _t = (HERE / "tonight.html").read_text(encoding="utf-8")
            _pl = (HERE / "tools" / "lib" / "planets.js").read_text(encoding="utf-8").strip() + "\n"  # the shared planet maths
            _g0 = _t.index("function gmst(jd)")
            _pl += _t[_g0:_t.index("\n", _t.index("function altaz(", _g0))]
            _me = {"showers": tdata.get("showers") or [], "eclipses": tdata.get("eclipses") or []}
            src = (src.replace("/*golapada-me*/null", json.dumps(_me, ensure_ascii=False, separators=(",", ":")), 1)
                   .replace("/*golapada-moon*/", moon_js, 1).replace("/*golapada-planets*/", _pl, 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1)
                   .replace("/*golapada-road*/", (HERE / "tools" / "road_rules.js").read_text(encoding="utf-8"), 1))
        if fname == "time-capsule.html":  # Sky Time Capsule: the Moon and panchang engine (full moons), the Eclipse Lab's list
            # and Besselian engine (eclipses anywhere and at your place), and Meteor Showers' peak dates
            _e = (HERE / "eclipse-lab.html").read_text(encoding="utf-8")
            _el = json.loads(re.search(r"^const EL=(\{.*?\});$", _e, re.M).group(1))
            _info = dict(re.findall(r"'(\d{4}[A-Z][a-z]{2}\d{2}[TA])':'([^']+)'", re.search(r"^const INFO=\{.*?\};$", _e, re.M).group(0)))
            _b0 = _e.index("// ---------- Besselian engine ----------")
            _eng = _e[_b0:_e.index("for(const k of KEYS)EL[k].k=k;", _b0)]
            _cap = {"ecl": {k: {**v, "info": _info.get(k, "")} for k, v in _el.items()}, "showers": tdata.get("showers") or []}
            src = (src.replace("/*golapada-capsule*/null", json.dumps(_cap, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), 1)
                   .replace("/*golapada-eclipse*/", _eng, 1).replace("/*golapada-moon*/", moon_js, 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1))
        if fname == "my-year.html":  # Your Year in the Sky: Moon Diary's and Time Capsule's own maths (copied from their pages),
            # the Moon and panchang engines, the Eclipse Lab's list and engine, and the Sky Passport's stamp names
            _md = (HERE / "moon-diary.html").read_text(encoding="utf-8")
            _m0 = _md.index("const MD=(()=>{")
            _md_js = _md[_m0:_md.index("checks}})();", _m0) + len("checks}})();")]
            _tc = (HERE / "time-capsule.html").read_text(encoding="utf-8")
            _t0 = _tc.index("const TC=(()=>{")
            _tc_js = inline_libs(_tc[_t0:_tc.index("\n})();", _t0) + len("\n})();")], fname)
            _e = (HERE / "eclipse-lab.html").read_text(encoding="utf-8")
            _el = json.loads(re.search(r"^const EL=(\{.*?\});$", _e, re.M).group(1))
            _info = dict(re.findall(r"'(\d{4}[A-Z][a-z]{2}\d{2}[TA])':'([^']+)'", re.search(r"^const INFO=\{.*?\};$", _e, re.M).group(0)))
            _b0 = _e.index("// ---------- Besselian engine ----------")
            _eng = _e[_b0:_e.index("for(const k of KEYS)EL[k].k=k;", _b0)]
            _cap = {"ecl": {k: {**v, "info": _info.get(k, "")} for k, v in _el.items()}, "showers": tdata.get("showers") or []}
            _tc_js = (_tc_js.replace("/*golapada-capsule*/null", json.dumps(_cap, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), 1)
                      .replace("/*golapada-eclipse*/", _eng, 1))
            _pp = (HERE / "passport.html").read_text(encoding="utf-8")
            _names = {m.group(1): (m.group(2) or m.group(3)) for m in re.finditer(r"^ \{id:'([a-z0-9-]+)',g:'[a-z]+',name:(?:'([^']*)'|\"([^\"]*)\")", _pp, re.M)}
            src = (src.replace("/*golapada-moon*/", moon_js, 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1)
                   .replace("/*golapada-moondiary*/", _md_js, 1).replace("/*golapada-timecapsule*/", _tc_js, 1)
                   .replace("/*golapada-myyear*/null", json.dumps({"stamps": _names}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), 1))
        if fname == "sky-year.html":  # Your Sky Year: the Kundli Lab's Moon and the panchang engine (phases, Purnima months)
            src = (src.replace("/*golapada-moon*/", moon_js, 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1))
        if fname == "star-party.html":  # Star Party Kit: the Kundli Lab's Moon and the panchang engine (phases, new Moons, the Sun's height)
            src = (src.replace("/*golapada-moon*/", moon_js, 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1))
        if fname in ("sky-guide.html", "sky-games.html", "window.html"):  # Sky Guide, Sky Games, Astronaut's Window: bright satellites from Satellite Watch
            src = src.replace("/*golapada-tle*/null", sat_tle, 1).replace("/*golapada-satsun*/", sat_sun, 1)
        if fname == "window.html":  # Astronaut's Window: and Satellite Watch's land outlines for its map
            src = src.replace("/*golapada-land*/null", sat_land, 1)
        if fname == "line-up.html":  # Moon Behind a Landmark: the Kundli Lab's Moon (longitude and nutation)
            src = src.replace("/*golapada-moon*/", moon_js, 1)
        if fname == "moon-diary.html":  # Moon Diary: the Kundli Lab's Moon and the panchang engine (new Moons, tithi, sunrise)
            src = (src.replace("/*golapada-moon*/", moon_js, 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1))
        if fname == "weather.html":  # Weather and Climate: the same city list as My Space, and the panchang engine for sunrise
            _m = (HERE / "me.html").read_text(encoding="utf-8")
            _c0 = _m.index("CITY=[") + 5
            _cities = json.loads(_m[_c0:_m.index("]];", _c0) + 2].replace(",IN]", ",'Asia/Kolkata']").replace("'", '"'))
            src = (src.replace("/*golapada-cities*/null", json.dumps(_cities, ensure_ascii=False, separators=(",", ":")), 1)
                   .replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1)
                   .replace("/*golapada-road*/", (HERE / "tools" / "road_rules.js").read_text(encoding="utf-8"), 1))
        if fname == "born.html":  # Your Space Birthday: history by date, plus the counts it compares a lifetime against
            _il = (HERE / "isro-launches.html").read_text(encoding="utf-8")
            _rows = json.loads(re.search(r"^const L=(\[.*?\])\.map", _il, re.M).group(1))
            _ex = json.loads((HERE / "data" / "exoplanets.json").read_text(encoding="utf-8"))["p"]
            _sc = HERE / "data" / "satcat.json"
            _sat = json.loads(_sc.read_text(encoding="utf-8")) if _sc.exists() else {}
            import collections as _co
            _b = {"onthis": tdata.get("onthis") or {},
                  "isro": [[r[2], f"{r[0]}-{r[1]}" if not r[1].startswith(r[0]) else r[1], r[3][:60], r[6]] for r in _rows if r[6] != "Planned" and len(r[2]) == 10],
                  "exo": sorted(_co.Counter(p[10] for p in _ex if p[10]).items()), "exoAt": "",
                  "sat": _sat.get("payAll") or [], "satAt": _sat.get("at", ""),
                  # each nakshatra's meaning, ruling planet, deity and symbol, as listed in the Kundli Lab
                  "nakt": json.loads(re.search(r"^const NAKT=(\[.*?\]);", (HERE / "kundli.html").read_text(encoding="utf-8"), re.M).group(1))}
            src = src.replace("/*golapada-born*/null", json.dumps(_b, ensure_ascii=False, separators=(",", ":")), 1).replace("/*golapada-moon*/", moon_js, 1).replace("/*golapada-panchang*/", (HERE / "tools" / "panchang_core.js").read_text(encoding="utf-8"), 1)
        if fname == "facts.html":  # Space in Numbers: counts from the labs' data, plus this week's asteroid passes
            _f = facts_data()
            _f["neo"] = tdata.get("neo") or []
            _sc = HERE / "data" / "satcat.json"
            _f["sat"] = json.loads(_sc.read_text(encoding="utf-8")) if _sc.exists() else None
            src = src.replace("/*golapada-facts*/null", json.dumps(_f, ensure_ascii=False, separators=(",", ":")), 1)
        if fname == "index.html":
            # the home page needs only the coming days' question of the day, not all of them (keeps the page light)
            import time as _time
            _d0 = int(_time.time() // 86400)
            _qz = tdata.get("quiz") or []
            _home = {k: v for k, v in tdata.items() if k != "quiz"}
            _home["qod"] = {str(d): _qz[(d * 7919) % len(_qz)] for d in range(_d0 - 2, _d0 + 9)} if _qz else {}
            src = src.replace("/*golapada-today*/null", json.dumps(_home, ensure_ascii=False, separators=(",", ":")), 1)
            # the Tonight hero: Tonight's Sky's own Sun, Moon, sky and list-of-sights code (one source of truth)
            src = src.replace("/*golapada-tonight*/", tonight_engine(), 1)
        elif fname == "weekly.html":  # the printable weekly sheet: same data, but only the two questions for this and nearby weeks
            import time as _time
            _qz = tdata.get("quiz") or []
            _w0 = int(_time.time() // (7 * 86400))
            _wk = {k: v for k, v in tdata.items() if k not in ("quiz", "iss")}
            _wk["qweek"] = {str(w): [_qz[(w * 31) % len(_qz)], _qz[(w * 31 + 97) % len(_qz)]] for w in range(_w0 - 2, _w0 + 3)} if _qz else {}
            src = src.replace("/*golapada-today*/null", json.dumps(_wk, ensure_ascii=False, separators=(",", ":")), 1).replace("/*golapada-moon*/", moon_js, 1)
        elif fname == "aaj.html":  # the Hindi daily page: same data, Moon and planet maths, and the Hindi lab quizzes
            quiz_hi = []
            for f in sorted((HERE / "quizzes").glob("*.hi.json")):
                for q in json.loads(f.read_text(encoding="utf-8")).get("questions", []):
                    quiz_hi.append([q["q"], q["a"], f"{f.stem}.html"])
            # only the questions for the days this build can be live (it is rebuilt daily), not the whole pool
            import time as _time
            _d0 = int(_time.time() // 86400)
            qhi_days = {str(d): quiz_hi[(d * 7919) % len(quiz_hi)] for d in range(_d0 - 2, _d0 + 9)} if quiz_hi else {}
            _t = (HERE / "tonight.html").read_text(encoding="utf-8")
            planets_js = (HERE / "tools" / "lib" / "planets.js").read_text(encoding="utf-8").strip() + "\n"  # the shared planet maths
            _g0 = _t.index("function gmst(jd)")
            planets_js += _t[_g0:_t.index("\n", _t.index("function altaz(", _g0))]
            _aj = json.dumps({k: v for k, v in tdata.items() if k not in ("quiz", "onthis")}, ensure_ascii=False, separators=(",", ":"))
            src = (src.replace("/*golapada-today*/null", _aj, 1).replace("/*golapada-moon*/", moon_js, 1)
                   .replace("/*golapada-quizhi*/null", json.dumps(qhi_days, ensure_ascii=False, separators=(",", ":")), 1)
                   .replace("/*golapada-planets*/", planets_js, 1))
        elif fname in RELATED:  # English labs: the Today line goes just under the simple-words card (or the header)
            block = day_block(fname, tdata, moon_js)
            end = "<!-- golapada-simple:end -->"
            if block and end in src:
                src = src.replace(end, end + "\n" + block, 1)
            elif block and "</header>" in src:
                src = src.replace("</header>", "</header>\n" + block, 1)
        if fname in RELATED:  # English labs only; the Hindi pages keep their own endings
            k = src.rfind("<footer")
            block = teach_block(fname) + explore_html(fname, cards)
            if k > 0 and block:
                src = src[:k] + block + src[k:]  # inside the page's own column, just above its sources
        # tables in side-scrolling boxes: reachable and scrollable with the keyboard (WCAG), named for screen readers
        src = re.sub(r'<div class="scroll"(?![^>]*tabindex)',
                     '<div class="scroll" tabindex="0" role="region" aria-label="Table (scrolls sideways on small screens)"', src)
        src = src.rstrip() + "\n" + trust_strip(fname)  # after the page's own column, at the very foot
        src = relink(src)
        if fname != "index.html" and not src.lstrip().lower().startswith("<!doctype"):
            # extra pages are served without the artifact skeleton, so they need their own doctype
            src = "<!doctype html>\n" + src
        # claude.ai copies cannot fetch side files, so their data goes back inside the page
        (OUT / fname).write_text(inline_data(src), encoding="utf-8")
        WEB.mkdir(exist_ok=True)
        (WEB / fname).write_text(web_page(src, fname), encoding="utf-8")
        print(f"built {fname}")
    for hub, title, line, parts in MERGES:
        page = relink(hub_page(hub, title, line, parts))
        (OUT / hub).write_text(page, encoding="utf-8")
        (WEB / hub).write_text(web_page(page, hub), encoding="utf-8")
        print(f"built {hub} ({len(parts)} tabs)")
    for old, new in HINDI_GONE.items():
        (OUT / old).unlink(missing_ok=True)
        (WEB / old).write_text(forward_page(href_for(new)), encoding="utf-8")
    # GitHub Pages: serve files as they are, without Jekyll processing
    (WEB / ".nojekyll").write_text("", encoding="utf-8")
    (WEB / "404.html").write_text(web_page(
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Not found · Golapada</title><style>html,body{background:#04060b;color:#e7edf3;font-family:system-ui,sans-serif}'
        '.wrap{max-width:640px;margin:15vh auto;padding:0 16px}a{color:#74c7ff}</style>'
        '<div class="wrap"><h1>Lost in orbit</h1><p>That page is not here. <a href="./">Go to the Golapada home page</a>.</p></div>',
        "404.html"), encoding="utf-8")
    copy_data()
    write_offline_zip()
    write_app()
    write_seo()


# ---- shared code: one copy in tools/lib/, written into every page that asks for it ----
# A page marks the spot with /*golapada-lib:NAME*/ (NAME = tools/lib/NAME.js). The same maths then
# runs identically on every page, and a fix in tools/lib/ reaches them all at the next build.
LIB = HERE / "tools" / "lib"
LIB_MARK = re.compile(r"/\*golapada-lib:([a-z0-9-]+)\*/")


def inline_libs(src: str, fname: str = "") -> str:
    def fill(m):
        f = LIB / f"{m.group(1)}.js"
        if not f.exists():
            raise SystemExit(f"{fname}: asks for tools/lib/{m.group(1)}.js, which does not exist")
        return f.read_text(encoding="utf-8").strip()
    return LIB_MARK.sub(fill, src)


# ---- big catalogues live in data/ and load after the page appears ----
# A page marks where its data goes with /*golapada-data:NAME*/null (NAME = data/NAME.json).
# The website (docs/) fetches data/NAME.json; claude.ai copies (site/) and the offline zip,
# which cannot fetch side files, get the data written straight into the page.
DATA = HERE / "data"
DATA_MARK = re.compile(r"/\*golapada-data:([a-z0-9-]+)\*/null")


def inline_data(src: str) -> str:
    import base64

    def fill(m):
        d = json.loads((DATA / f"{m.group(1)}.json").read_text(encoding="utf-8"))
        if isinstance(d, dict):  # image lists point at files in data/; embed them
            for v in d.values():
                if isinstance(v, dict) and str(v.get("src", "")).startswith("data/"):
                    f = HERE / v["src"]
                    mime = "image/jpeg" if f.suffix.lower() in (".jpg", ".jpeg") else f"image/{f.suffix[1:].lower()}"
                    v["src"] = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
        return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return DATA_MARK.sub(fill, src)


def copy_data() -> None:
    """Mirror data/ into docs/data/ (removing files that are gone from data/)."""
    import shutil
    dst = WEB / "data"
    if dst.exists():
        shutil.rmtree(dst)
    if DATA.exists():
        shutil.copytree(DATA, dst)
        n = sum(1 for p in dst.rglob("*") if p.is_file())
        print(f"copied data/ ({n} files)")


def data_files() -> list:
    d = WEB / "data"
    return sorted(p.relative_to(WEB).as_posix() for p in d.rglob("*") if p.is_file()) if d.exists() else []


def write_offline_zip() -> None:
    """docs/golapada-offline.zip: every web page, for schools without steady internet.
    Fixed timestamps keep the zip byte-identical unless a page changes."""
    import zipfile
    pages = sorted(p for p in WEB.glob("*.html") if p.name != "404.html" and p.name not in HINDI_GONE)
    readme = "\r\n".join([
        "Golapada offline", "",
        "Unzip this folder and open index.html in any web browser.",
        "Everything is calculated on your own computer. Fonts, the live Earth photographs",
        "and the satellite-tracking library need the internet; satellite positions are from",
        "the day this copy was made, so download a fresh one every week or two.", ""])
    with zipfile.ZipFile(WEB / "golapada-offline.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        info = zipfile.ZipInfo("golapada/README.txt", (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, readme)
        for p in pages:
            info = zipfile.ZipInfo("golapada/" + p.name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            # opened from a folder, a page cannot fetch data/; give it its data inline
            z.writestr(info, inline_data(p.read_text(encoding="utf-8")).encode("utf-8"))
    print(f"built golapada-offline.zip ({len(pages)} pages)")


# ---- the public website (docs/), for GitHub Pages or any static host ----
WEB = HERE / "docs"
ICON = ("data:image/svg+xml," "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
        "%3Crect width='64' height='64' rx='14' fill='%2304060b'/%3E"
        "%3Cellipse cx='32' cy='32' rx='26' ry='11' fill='none' stroke='%2374c7ff' stroke-width='3' transform='rotate(-25 32 32)'/%3E"
        "%3Ccircle cx='32' cy='32' r='9' fill='%23ffa24a'/%3E%3Ccircle cx='54' cy='22' r='4' fill='%23e7edf3'/%3E%3C/svg%3E")


SITE_URL = "https://jarvisss007.github.io/SPACE-PRODUCT/"
_DESC_CACHE = {}


def page_desc(fname: str, body: str) -> str:
    """A short, unique description for search results and link previews: the home-page card, else the
    simple-words summary, else the first paragraph."""
    import html as h, json
    if fname in HUBS:
        return next(line for hub, _, line, _ in MERGES if hub == fname)
    if fname == "index.html":  # its first header paragraph is only the Devanagari name
        return ("Space science you can play with: free interactive labs built on real mission data, from tonight's "
                "sky and India's Moon and Mars missions to the edge of the galaxy.")
    if not _DESC_CACHE:
        _DESC_CACHE.update({k: v[1] for k, v in lab_cards().items()})
    d = _DESC_CACHE.get(fname)
    if not d:
        sj = HERE / "simple" / (fname[:-5] + ".json")
        if sj.exists():
            d = json.loads(sj.read_text(encoding="utf-8")).get("lead", "")
    if not d:
        m = re.search(r"<header[^>]*>.*?<p[^>]*>(.*?)</p>", body, re.S)
        d = m.group(1) if m else ""
    d = re.sub(r"\s+", " ", h.unescape(re.sub(r"<[^>]+>", "", d))).strip()
    if len(d) > 200:
        d = d[:197].rsplit(" ", 1)[0] + "…"
    return d or ("Interactive space-science labs built on real mission data, each checked against what really happened.")


def web_page(src: str, fname: str) -> str:
    """A full standalone HTML document: doctype, language, icon, a unique description, link-preview tags
    and structured data for search engines."""
    import html as h, json
    body = re.sub(r"^\s*<!doctype html>\s*", "", src, flags=re.I)
    body = body.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    body = body.replace('<meta charset="utf-8">\n', "", 1)
    title = re.search(r"<title>(.*?)</title>", body, re.S)
    t = title.group(1).strip() if title else "Golapada"
    full = t if fname == "index.html" else t + " · Golapada"
    desc = page_desc(fname, body)
    hi = fname.endswith(".hi.html") or fname == "aaj.html"
    url = SITE_URL + ("" if fname == "index.html" else PART_OF.get(fname, fname))
    e = lambda x: h.escape(x, quote=True)
    ld = ({"@context": "https://schema.org", "@type": "WebSite", "name": "Golapada", "url": SITE_URL,
           "description": desc, "inLanguage": "en-IN"} if fname == "index.html" else
          {"@context": "https://schema.org", "@type": "LearningResource", "name": t, "url": url, "description": desc,
           "inLanguage": "hi" if hi else "en-IN", "isAccessibleForFree": True, "learningResourceType": "Interactive simulation",
           "educationalLevel": "Middle school, high school", "isPartOf": {"@type": "WebSite", "name": "Golapada", "url": SITE_URL}})
    head = (f'<link rel="icon" href="{ICON}">\n<link rel="manifest" href="manifest.webmanifest">\n'
            f'<link rel="apple-touch-icon" href="icon-192.png">\n<link rel="canonical" href="{url}">\n'
            f'<meta name="description" content="{e(desc)}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="Golapada">\n'
            f'<meta property="og:title" content="{e(full)}">\n<meta property="og:description" content="{e(desc)}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{SITE_URL}og-image.png">\n'
            f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="theme-color" content="#04060b">\n'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
    app = "" if fname in PART_OF else APP_JS
    return f'<!doctype html>\n<html lang="{"hi" if hi else "en"}">\n<meta charset="utf-8">\n' + head + body + app + "\n</html>\n"


def write_seo() -> None:
    """sitemap.xml (each page with the date its source last changed in git), robots.txt, and the shared
    link-preview picture og-image.png (drawn once with Pillow; kept as committed when Pillow is missing)."""
    import subprocess
    pages = sorted(p.name for p in WEB.glob("*.html") if p.name != "404.html" and p.name not in HINDI_GONE and p.name not in PART_OF)
    rows = []
    for name in pages:
        try:
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", name], cwd=HERE, capture_output=True, text=True).stdout.strip()
        except Exception:
            d = ""
        loc = SITE_URL + ("" if name == "index.html" else name)
        rows.append(f"  <url><loc>{loc}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>")
    (WEB / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    (WEB / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    og = WEB / "og-image.png"
    if og.exists():
        return
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Pillow not installed: no og-image.png drawn")
        return
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (4, 6, 11))
    d = ImageDraw.Draw(im)
    for y in range(H):  # deep-blue sky fading to black
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(16 - 12 * k), int(26 - 20 * k), int(53 - 42 * k)))
    import random
    rnd = random.Random(7)
    for _ in range(260):
        x, y, r = rnd.random() * W, rnd.random() * H, rnd.random() * 1.6 + 0.3
        c = int(140 + rnd.random() * 115)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c, min(255, c + 20)))
    icon = draw_icon(250)  # the logo without its dark square: background pixels made see-through
    px = icon.load()
    for yy in range(icon.height):
        for xx in range(icon.width):
            r, g, b_, a_ = px[xx, yy]
            if r < 12 and g < 14 and b_ < 20:
                px[xx, yy] = (0, 0, 0, 0)
    im.paste(icon, (W - 310, (H - 250) // 2), icon)
    def font(names, size):
        for n in names:
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                continue
        return ImageFont.load_default()
    big = font(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 112)
    mid = font(["arial.ttf", "DejaVuSans.ttf"], 40)
    d.text((80, 190), "GOLAPADA", font=big, fill=(232, 196, 106))
    d.text((84, 330), "Space science you can play with", font=mid, fill=(231, 237, 243))
    d.text((84, 390), "Free labs, checked against real missions", font=mid, fill=(138, 151, 168))
    im.save(og, optimize=True)
    print("drew og-image.png")


# ---- installable app: manifest, icons, offline service worker ----
APP_JS = """
<style>.ga-install{position:fixed;right:max(14px,env(safe-area-inset-right,0px));bottom:max(14px,env(safe-area-inset-bottom,0px));z-index:80;font:600 14px "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.08em;text-transform:uppercase;background:#e8c46a;color:#1b1404;border:0;border-radius:999px;padding:10px 16px;box-shadow:0 6px 20px rgba(0,0,0,.5);cursor:pointer}.ga-install[hidden]{display:none}.ga-install:focus-visible{outline:2px solid #74c7ff;outline-offset:2px}.ga-update{position:fixed;left:50%;transform:translateX(-50%);bottom:max(14px,env(safe-area-inset-bottom,0px));z-index:81;font:600 15px "Saira Condensed","Arial Narrow",sans-serif;letter-spacing:.06em;background:#74c7ff;color:#04121f;border:0;border-radius:999px;padding:11px 18px;box-shadow:0 6px 20px rgba(0,0,0,.55);cursor:pointer;max-width:calc(100vw - 28px)}.ga-update[hidden]{display:none}.ga-update:focus-visible{outline:2px solid #e8c46a;outline-offset:2px}@media print{.ga-install,.ga-update{display:none}}</style>
<button type="button" class="ga-install" id="gaInstall" hidden>Install Golapada</button>
<button type="button" class="ga-update" id="gaUpdate" hidden onclick="location.reload()">New version of Golapada · tap to refresh</button>
<script>
(()=>{if('serviceWorker' in navigator&&location.protocol==='https:'){
  // a new release: the new service worker takes over, and a bar offers to reload so the app never stays on an old page
  const had=!!navigator.serviceWorker.controller;let shown=false;
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(!had||shown)return;shown=true;const u=document.getElementById('gaUpdate');if(u)u.hidden=false});
  addEventListener('load',()=>navigator.serviceWorker.register('sw.js').then(r=>{document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')r.update().catch(()=>{})})}).catch(()=>{}))}
let ev=null;const b=document.getElementById('gaInstall');addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;b.hidden=false});
b.addEventListener('click',async()=>{if(!ev)return;b.hidden=true;ev.prompt();try{await ev.userChoice}catch(e){}ev=null});addEventListener('appinstalled',()=>{b.hidden=true})})();
</script>"""

SW = r"""// Golapada offline support. The version changes whenever any page changes.
const V='__V__',PAGES=__PAGES__;
const LIBS=/^https:\/\/(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(PAGES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V&&k.startsWith('golapada-')).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.origin===location.origin){ // pages: fresh from the network when online, the saved copy when offline
    e.respondWith(fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res}).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./'))));return}
  if(LIBS.test(r.url)){ // fonts and code libraries: keep a copy for offline use
    e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res})))}
  // live data (NOAA, NASA, CelesTrak) is never cached: it always comes from the network
});
"""


def draw_icon(size: int, maskable: bool = False):
    """The Golapada mark (a sun, a tilted orbit and a planet) as a PNG image."""
    import math
    from PIL import Image, ImageDraw
    S = size * 4  # draw large, then shrink for smooth edges
    im = Image.new("RGBA", (S, S), (4, 6, 11, 255))
    k = 0.78 if maskable else 1.0  # maskable icons keep the art inside the safe circle
    c = S / 2
    orbit = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rx, ry, w = 0.41 * S * k, 0.17 * S * k, max(2, int(0.045 * S * k))
    ImageDraw.Draw(orbit).ellipse([c - rx, c - ry, c + rx, c + ry], outline=(116, 199, 255, 255), width=w)
    im.alpha_composite(orbit.rotate(25, resample=Image.BICUBIC, center=(c, c)))
    d = ImageDraw.Draw(im)
    r = 0.15 * S * k
    d.ellipse([c - r, c - r, c + r, c + r], fill=(255, 162, 74, 255))
    t, rot = math.radians(-20), math.radians(-25)  # a point on the orbit, then the same tilt as the ellipse
    ex, ey = rx * math.cos(t), ry * math.sin(t)
    px, py = c + ex * math.cos(rot) - ey * math.sin(rot), c + ex * math.sin(rot) + ey * math.cos(rot)
    pr = 0.065 * S * k
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(231, 237, 243, 255))
    return im.resize((size, size), Image.LANCZOS)


def write_app() -> None:
    """Make docs/ an installable app that keeps working offline."""
    import hashlib, json
    icons = [(192, False), (512, False), (512, True)]
    try:
        import PIL  # noqa: F401  (drawing the icons needs Pillow)
        for n, m in icons:
            draw_icon(n, m).convert("RGB").save(WEB / (f"icon-maskable-{n}.png" if m else f"icon-{n}.png"), optimize=True)
    except ImportError:
        # The daily GitHub Action has no Pillow. The icons never change, so the committed ones are kept.
        missing = [f"icon-maskable-{n}.png" if m else f"icon-{n}.png" for n, m in icons
                   if not (WEB / (f"icon-maskable-{n}.png" if m else f"icon-{n}.png")).exists()]
        if missing:
            raise SystemExit(f"Pillow is needed to draw the missing app icons: {', '.join(missing)}")
        print("Pillow not installed: keeping the existing app icons")
    manifest = {
        "name": "Golapada: space science you can play with", "short_name": "Golapada",
        "description": "Interactive space-science labs built on real mission data.",
        "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": "#04060b", "theme_color": "#04060b", "lang": "en",
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        # long-press the app icon: straight to the most-used pages
        "shortcuts": [{"name": "My Space: today for my city and birthday", "short_name": "My Space", "url": "me.html",
                       "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]},
                      {"name": "Birthday, astrology and numerology", "short_name": "Astrology", "url": "astrology.html#born",
                       "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]},
                      {"name": "What's in my sky tonight", "short_name": "Tonight", "url": "tonight.html",
                       "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]},
                      {"name": "Space in Numbers", "short_name": "Numbers", "url": "facts.html",
                       "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]}]}
    (WEB / "manifest.webmanifest").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    pages = sorted(p.name for p in WEB.glob("*.html") if p.name != "404.html" and p.name not in HINDI_GONE)
    h = hashlib.sha256()
    data = data_files()
    for name in pages + data:
        h.update((WEB / name).read_bytes())
    # data/ catalogues (about 1.4 MB) are not downloaded on install: phones on mobile data fetch them
    # only when that lab is opened, and the fetch handler then keeps a copy for offline use
    files = ["./"] + pages + ["manifest.webmanifest", "icon-192.png", "icon-512.png"]
    (WEB / "sw.js").write_text(SW.replace("__V__", "golapada-" + h.hexdigest()[:12]).replace("__PAGES__", json.dumps(files)), encoding="utf-8")
    print(f"built app: manifest, 3 icons, sw.js caching {len(files)} files")


if __name__ == "__main__":
    build()
