/* Panchang core for Golapada: one copy of the maths, used by My Space and by tools/test_panchang.mjs.
   Needs the Moon code from the Kundli Lab (moonApparent, nrm) to be loaded first; build_site.py injects both.
   Conventions (as on drikpanchang.com's defaults):
   - the day runs from local sunrise to the next sunrise; sunrise and sunset are when the top of the Sun's disc,
     raised by average refraction, meets a flat horizon (the Sun's centre 0.833° below it);
   - ayanamsa: Lahiri (Chitrapaksha), the Indian government's standard: 23°51'25.5" at J2000 plus precession,
     with today's nutation added ("true" Lahiri), the same formula in the Kundli Lab and Your Space Birthday;
   - lunar months are amanta (new Moon to new Moon) and take the name of the solar sign the Sun enters during them;
     a month with no such entry is adhika (extra) and takes the next month's name.
   Times are absolute milliseconds (UTC); local wall-clock conversions use the browser's time-zone database (Intl),
   so daylight saving outside India is handled. */
const GP=(()=>{
const D=Math.PI/180,norm=a=>((a%360)+360)%360;
const dT=y=>{const T=[[1900,-2.8],[1920,21.2],[1940,24.3],[1950,29.1],[1960,33.2],[1970,40.2],[1980,50.5],[1990,56.9],[2000,63.8],[2010,66.1],[2020,69.4],[2030,71]];if(y<=1900){const u=(y-1820)/100;return -20+32*u*u}if(y>=2030)return 71+0.3*(y-2030);let i=0;while(T[i+1][0]<y)i++;const [a,va]=T[i],[b,vb]=T[i+1];return va+(vb-va)*(y-a)/(b-a)};
const jdUT=t=>t/864e5+2440587.5,jdTT=t=>jdUT(t)+dT(new Date(t).getUTCFullYear())/86400;
// Lahiri (Chitrapaksha) ayanamsa, "true": the mean value (23°51'25.5" at J2000, IAU 1976 precession) plus today's nutation in longitude.
// This is how drikpanchang and the Swiss Ephemeris give it; it is also what moonApparent's longitude includes, so the two match.
const dpsi=jd=>{const T=(jd-2451545)/36525,O=(125.04452-1934.136261*T)*D,L=(280.4665+36000.7698*T)*D,Lm=(218.3165+481267.8813*T)*D;return (-17.20*Math.sin(O)-1.32*Math.sin(2*L)-0.23*Math.sin(2*Lm)+0.21*Math.sin(2*O))/3600};
const ayan=jd=>{const T=(jd-2451545)/36525;return 23.857092+(5029.0966*T+1.11113*T*T)/3600+dpsi(jd)};
// the Sun's apparent ecliptic longitude (degrees), Meeus ch. 25 low-precision, with nutation and aberration
const sunLon=jd=>{const T=(jd-2451545)/36525,L=norm(280.46646+36000.76983*T+0.0003032*T*T),M=norm(357.52911+35999.05029*T-0.0001537*T*T)*D,
  C=(1.914602-0.004817*T-0.000014*T*T)*Math.sin(M)+(0.019993-0.000101*T)*Math.sin(2*M)+0.000289*Math.sin(3*M),O=(125.04-1934.136*T)*D;
  return norm(L+C-0.00569-0.00478*Math.sin(O))};
const obliq=jd=>{const T=(jd-2451545)/36525;return (23.4392911-0.0130042*T+0.00256*Math.cos((125.04-1934.136*T)*D))*D};
const gmst=jd=>norm(280.46061837+360.98564736629*(jd-2451545))*D;
const sunAlt=(t,lat,lon)=>{const jd=jdUT(t),e=obliq(jd),l=sunLon(jdTT(t))*D,ra=Math.atan2(Math.cos(e)*Math.sin(l),Math.cos(l)),dec=Math.asin(Math.sin(e)*Math.sin(l)),H=gmst(jd)+lon*D-ra;
  return Math.asin(Math.sin(lat*D)*Math.sin(dec)+Math.cos(lat*D)*Math.cos(dec)*Math.cos(H))/D};
// first moment in [a,b] when the Sun's centre crosses -0.833°, rising or setting; minute steps then interpolation
const cross=(a,b,lat,lon,up)=>{let p=sunAlt(a,lat,lon);for(let t=a+6e4;t<=b;t+=6e4){const q=sunAlt(t,lat,lon);if(up?(p<-0.833&&q>=-0.833):(p>=-0.833&&q<-0.833))return t-6e4+6e4*(-0.833-p)/(q-p);p=q}return null};
// wall-clock helpers for any IANA time zone
const parts=(tz,t)=>{const o={};new Intl.DateTimeFormat('en-US',{timeZone:tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',second:'numeric',weekday:'short'}).formatToParts(new Date(t)).forEach(p=>o[p.type]=p.value);
  return {y:+o.year,m:+o.month,d:+o.day,h:+o.hour%24,mi:+o.minute,s:+o.second,wd:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(o.weekday)}};
const offsetMin=(tz,t)=>{const p=parts(tz,t);return Math.round((Date.UTC(p.y,p.m-1,p.d,p.h,p.mi,p.s)-Math.floor(t/1000)*1000)/6e4)};
// the UTC moment of a local wall-clock time (handles daylight saving: tries the offset before and after)
const fromLocal=(tz,y,m,d,h=0,mi=0)=>{const g=Date.UTC(y,m-1,d,h,mi);let t=g-offsetMin(tz,g)*6e4;t=g-offsetMin(tz,t)*6e4;return t};
// the Moon and Sun on the sidereal (Lahiri) zodiac, and their difference
const moonLon=t=>moonApparent(jdTT(t)).lon;
const elong=t=>norm(moonLon(t)-sunLon(jdTT(t)));
const sid=(lonTrop,t)=>norm(lonTrop-ayan(jdTT(t)));
const tithiAt=t=>Math.floor(elong(t)/12);                                  // 0..29
const nakAt=t=>Math.floor(sid(moonLon(t),t)/(40/3));                       // 0..26
const yogaAt=t=>Math.floor(norm(sid(moonLon(t),t)+sid(sunLon(jdTT(t)),t))/(40/3)); // 0..26
const rashiSunAt=t=>Math.floor(sid(sunLon(jdTT(t)),t)/30);                 // 0..11
// when f(t) next changes from its value at a: 20-minute steps, then halving to the second
const nextChange=(f,a,limit=40*36e5)=>{const v=f(a);let lo=a,hi=null;for(let t=a+12e5;t<=a+limit;t+=12e5){if(f(t)!==v){hi=t;break}lo=t}if(hi==null)return null;while(hi-lo>1000){const md=(lo+hi)/2;f(md)===v?lo=md:hi=md}return hi};
// all values of f that hold during [a,b), with their end times
const spans=(f,a,b)=>{const out=[];let t=a;for(let k=0;k<6&&t<b;k++){const v=f(t),e=nextChange(f,t);out.push([v,e]);if(!e)break;t=e}return out};
// the new Moon at or before t (elongation crossing 0)
const prevNewMoon=t=>{let x=t;const e0=elong(t);x=t-e0/12.19*864e5-2*864e5;let hi=null,lo=null;for(let s=x;s<x+8*864e5;s+=36e5){if(elong(s)>300&&elong(s+36e5)<60){lo=s;hi=s+36e5;break}}if(lo==null)return null;while(hi-lo>1000){const md=(lo+hi)/2;elong(md)>180?lo=md:hi=md}return hi};
const MONTH=['Chaitra','Vaishakha','Jyeshtha','Ashadha','Shravana','Bhadrapada','Ashwin','Kartika','Margashirsha','Pausha','Magha','Phalguna'];
// amanta month containing t: named for the sign the Sun enters during it; adhika if it enters none
const monthAt=t=>{const nm0=prevNewMoon(t),nm1=nm0&&prevNewMoon(nm0+31*864e5);if(!nm0||!nm1||nm1<=nm0)return null;const r0=rashiSunAt(nm0),r1=rashiSunAt(nm1);
  if(r0===r1)return {name:MONTH[(r1+1)%12],adhika:true,start:nm0,end:nm1};return {name:MONTH[(r0+1)%12],adhika:false,start:nm0,end:nm1}};
const RAHU=[8,2,7,5,6,4,3]; // which eighth of daylight, Sunday..Saturday
// the panchang for a civil date at a place: the day runs from that date's sunrise to the next sunrise
const day=(lat,lon,tz,y,m,d)=>{const mid=fromLocal(tz,y,m,d,0,0),nmid=fromLocal(tz,y,m,d+1,0,0),nnmid=fromLocal(tz,y,m,d+2,0,0);
  const rise=cross(mid,nmid,lat,lon,true),set=rise&&cross(rise,nmid+6*36e5,lat,lon,false),next=cross(nmid,nnmid,lat,lon,true);
  if(!rise||!set||!next)return {rise,set,next,polar:true};
  const wd=new Date(Date.UTC(y,m-1,d)).getUTCDay(),seg=(set-rise)/8,rk=RAHU[wd];
  const ti=spans(tithiAt,rise,next),nk=spans(nakAt,rise,next),yg=spans(yogaAt,rise,next);
  // a tithi that starts after sunrise and ends before the next sunrise is kshaya (skipped); one that covers two sunrises is vriddhi
  const kshaya=ti.filter((x,i)=>i>0&&x[1]&&x[1]<next).map(x=>x[0]);
  return {rise,set,next,wd,rahu:[rise+(rk-1)*seg,rise+rk*seg],tithi:ti,nak:nk,yoga:yg,kshaya,month:monthAt(rise),ayan:ayan(jdTT(rise))}};
return {D,norm,dT,jdUT,jdTT,ayan,sunLon,sunAlt,cross,parts,offsetMin,fromLocal,elong,tithiAt,nakAt,yogaAt,nextChange,spans,prevNewMoon,monthAt,day,MONTH,RAHU};
})();
