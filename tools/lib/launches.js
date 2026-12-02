// Rocket launches, live: one shared copy of the Launch Library 2 code (The Space Devs, free public API,
// https://thespacedevs.com/llapi, https://ll.thespacedevs.com/docs/). The free tier allows only a few
// requests an hour per visitor, so every page shares one browser cache: localStorage 'gp-ll-<kind>'
// holding {t: ms when fetched, d: [launch rows]}, reused for 30 minutes. Launch Watch also keeps 'gp-ll-previous'.
// A row is {name, net (ms UTC), prec, status, rocket, prov, pad, site, lat, lon, cc (ISO alpha-3), orbit, desc}.
// Accuracy: times are Launch Library's NET ("no earlier than"); prec says how exact it is (SEC/MIN exact, HR/DAY/MON rough).
// Requests: exactly one GET per call to llFetch, to ll.thespacedevs.com/2.3.0/launches/<kind>/?<q>, with a timeout.
// Used by: launch-watch.html, isro-launches.html, isro-launches.hi.html, weekly.html, aaj.html, index.html (tools/today.js),
// and me.html (reads the cache only, through llList).
const LL_API='https://ll.thespacedevs.com/2.3.0/launches/',LL_UPCOMING='limit=25&mode=normal&hide_recent_previous=true',LL_MAX_AGE=30*60e3;
// one API result -> one cached row
function llMap(L){return {name:L.name,net:Date.parse(L.net),prec:(L.net_precision||{}).abbrev||'',status:(L.status||{}).abbrev||'',rocket:((L.rocket||{}).configuration||{}).full_name||'',prov:(L.launch_service_provider||{}).name||'',pad:(L.pad||{}).name||'',site:((L.pad||{}).location||{}).name||'',lat:+(L.pad||{}).latitude,lon:+(L.pad||{}).longitude,cc:(((L.pad||{}).country)||{}).alpha_3_code||'',orbit:(((L.mission||{}).orbit)||{}).name||'',desc:((L.mission||{}).description||'').slice(0,240)}}
// the saved cache {t,d} (or null); never throws
function llCacheRead(kind='upcoming'){try{return JSON.parse(localStorage.getItem('gp-ll-'+kind)||'null')}catch(e){return null}}
function llCacheWrite(kind,d){try{localStorage.setItem('gp-ll-'+kind,JSON.stringify({t:Date.now(),d}))}catch(e){}}
// tolerant reader: the rows in a saved cache, whether saved as rows or (an older layout) as Launch Library's raw reply {results:[…]}
function llRows(c){const d=c&&c.d;return Array.isArray(d)?d:d&&Array.isArray(d.results)?d.results.map(L=>L&&llMap(L)):null}
// the saved rows if under 30 minutes old, else null
function llFresh(kind='upcoming'){const c=llCacheRead(kind);return c&&Date.now()-c.t<LL_MAX_AGE?llRows(c):null}
// one request to Launch Library 2, rows mapped; gives up after ms (default 20 s)
async function llFetch(kind,q,ms=20000){const c=new AbortController(),t=setTimeout(()=>c.abort(),ms);try{const r=await fetch(LL_API+kind+'/?'+q,{signal:c.signal});if(!r.ok)throw new Error('HTTP '+r.status);return (await r.json()).results.map(llMap)}finally{clearTimeout(t)}}
// the rows: from the shared cache if fresh, else fetched and saved; throws if they cannot be fetched
async function llLive(kind='upcoming',q=LL_UPCOMING,ms){const d=llFresh(kind);if(d)return d;const n=await llFetch(kind,q,ms);llCacheWrite(kind,n);return n}
// for pages that only read the cache: [{name, net (ms), site}] with unusable rows dropped
function llList(c){return (llRows(c)||[]).map(r=>r&&({name:r.name,net:typeof r.net==='number'?r.net:Date.parse(r.net),site:r.site!=null?r.site:r.pad&&r.pad.location?r.pad.location.name:''})).filter(r=>r&&r.name&&isFinite(r.net))}
