/* ---- tools/lib/sun.js: where the Sun is (one shared copy) ----
   The NOAA Solar Calculator equations (NOAA Global Monitoring Laboratory, after Jean Meeus,
   "Astronomical Algorithms", 2nd ed. 1998): https://gml.noaa.gov/grad/solcalc/calcdetails.html
   Accuracy: about 0.01° in the Sun's position and a few seconds in the equation of time between
   1800 and 2100; sunrise/sunset to about a minute (NOAA: between latitudes ±72°). Time is UT (ΔT ignored).
   sunAltAt is geometric (no refraction); sunRiseSet uses NOAA's 90.833° zenith (refraction + the Sun's radius).
   Used by: eratosthenes.html, sky-colour.html, precession.html.
   Gives: sunLam(jd) apparent ecliptic longitude (°) · sunAt(ms) {dec (°), eot (minutes)} ·
   noonOf(y,m,d,lon) local solar noon (ms, UTC) · sunAltAt(ms,lat,lon) geometric altitude (°) ·
   sunRiseSet(y,m,d,lat,lon,sgn) sunrise (sgn=+1) or sunset (-1) in ms, null if none.
   Longitudes east positive. Self-contained: needs nothing from the page. */
function sunNoaa(T){const R=Math.PI/180,L0=((280.46646+T*(36000.76983+T*0.0003032))%360+360)%360,M=357.52911+T*(35999.05029-0.0001537*T);
  const C=Math.sin(M*R)*(1.914602-T*(0.004817+0.000014*T))+Math.sin(2*M*R)*(0.019993-0.000101*T)+Math.sin(3*M*R)*0.000289,om=125.04-1934.136*T;
  return {L0,M,om,lam:L0+C-0.00569-0.00478*Math.sin(om*R)}}
function sunLam(jd){return sunNoaa((jd-2451545)/36525).lam}
function sunAt(ms){const R=Math.PI/180,T=(ms/864e5+2440587.5-2451545)/36525,{L0,M,om,lam}=sunNoaa(T),e=0.016708634-T*(0.000042037+0.0000001267*T);
  const eps0=23+(26+(21.448-T*(46.815+T*(0.00059-T*0.001813)))/60)/60,eps=eps0+0.00256*Math.cos(om*R),dec=Math.asin(Math.sin(eps*R)*Math.sin(lam*R))/R,y=Math.tan(eps*R/2)**2;
  const eot=4*(y*Math.sin(2*L0*R)-2*e*Math.sin(M*R)+4*e*y*Math.sin(M*R)*Math.cos(2*L0*R)-0.5*y*y*Math.sin(4*L0*R)-1.25*e*e*Math.sin(2*M*R))/R;return {dec,eot}}
function noonOf(y,m,d,lon){let t=Date.UTC(y,m-1,d,12)-lon/15*36e5;for(let i=0;i<3;i++){const s=sunAt(t);t=Date.UTC(y,m-1,d)+(720-4*lon-s.eot)*6e4}return t}
function sunAltAt(ms,lat,lon){const R=Math.PI/180,s=sunAt(ms),utcMin=((ms%864e5)+864e5)%864e5/6e4,ha=(utcMin+s.eot+4*lon)/4-180;
  return Math.asin(Math.sin(lat*R)*Math.sin(s.dec*R)+Math.cos(lat*R)*Math.cos(s.dec*R)*Math.cos(ha*R))/R}
function sunRiseSet(y,m,d,lat,lon,sgn){const R=Math.PI/180;let t=noonOf(y,m,d,lon);
  for(let i=0;i<4;i++){const s=sunAt(t),c=(Math.cos(90.833*R)-Math.sin(lat*R)*Math.sin(s.dec*R))/(Math.cos(lat*R)*Math.cos(s.dec*R));if(Math.abs(c)>1)return null;
    const H=Math.acos(c)/R;t=Date.UTC(y,m-1,d)+(720-4*(lon+sgn*H)-s.eot)*6e4}return t}
