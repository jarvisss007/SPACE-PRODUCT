/* ---- tools/lib/place.js: which city to start a page on (one shared copy) ----
   Reads the place saved in My Space (localStorage 'golapada-place', {n,lat,lon,tz}); never writes it.
   No network: the time-zone guess uses only the phone's own time-zone setting.
   Used by: tonight.html, eclipse-lab.html, meteor-showers.html, me.html.
   Gives: gpSavedPlace() the saved place {n,lat,lon,tz} or null ·
   gpPickIndex(list,saved) the list row matching the saved place by name, else within 0.05°, else -1 ·
   gpGuessByZone(list,tz) the first row in time zone tz (default: the phone's), else -1 ·
   gpOkTZ(tz) true if the browser knows that time zone ·
   gpStartPlace(list,saved,tz) where a page starts: {i,from:'saved'|'zone'|'',row} where row (only when the
   saved place is not in the list) is [name,lat,lon,tz] to add as "Your saved place" ·
   gpPlaceLine(name,from) the short line shown under the picker (HTML, name escaped) · gpEsc(s) HTML-escapes s.
   List rows are [name,lat,lon,tz,...]. */
function gpOkTZ(tz){if(typeof tz!=='string'||!tz)return false;try{new Intl.DateTimeFormat('en',{timeZone:tz});return true}catch(e){return false}}
function gpSavedPlace(){let p=null;try{p=JSON.parse(localStorage.getItem('golapada-place')||'null')}catch(e){return null}
  if(!p||typeof p!=='object')return null;const lat=+p.lat,lon=+p.lon;
  if(p.lat==null||p.lon==null||!isFinite(lat)||!isFinite(lon)||Math.abs(lat)>90||Math.abs(lon)>180)return null;
  return {n:String(p.n||'Your saved place').slice(0,60),lat,lon,tz:gpOkTZ(p.tz)?p.tz:''}}
function gpPickIndex(list,saved){if(!Array.isArray(list)||!saved)return -1;let i=list.findIndex(c=>c[0]===saved.n);
  if(i<0&&isFinite(+saved.lat)&&isFinite(+saved.lon))i=list.findIndex(c=>Math.abs(c[1]-saved.lat)<0.05&&Math.abs(c[2]-saved.lon)<0.05);return i}
function gpGuessByZone(list,tz){if(tz===undefined){try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone}catch(e){tz=''}}
  if(!Array.isArray(list)||typeof tz!=='string'||!tz)return -1;return list.findIndex(c=>c[3]===tz)}
function gpPhoneTZ(){try{const z=Intl.DateTimeFormat().resolvedOptions().timeZone;return gpOkTZ(z)?z:'UTC'}catch(e){return 'UTC'}}
function gpStartPlace(list,saved,tz){if(saved){const i=gpPickIndex(list,saved);return i>=0?{i,from:'saved'}:{i:-1,from:'saved',row:[saved.n,saved.lat,saved.lon,gpOkTZ(saved.tz)?saved.tz:gpPhoneTZ()]}}
  const g=gpGuessByZone(list,tz);return g>=0?{i:g,from:'zone'}:{i:-1,from:''}}
function gpEsc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function gpPlaceLine(name,from){const n=gpEsc(name);
  return from==='saved'?`Showing ${n}, your place from <a href="me.html">My Space</a>.`:from==='zone'?`Showing ${n}, a city in your time zone. Pick yours below, or save it in <a href="me.html">My Space</a>.`:''}
