/* ---- tools/lib/sats.js: where a satellite is, from its two-line elements (one shared copy) ----
   SGP4, the near-Earth model the US Space Force's element sets are made for: F. R. Hoots and
   R. L. Roehrich, "Spacetrack Report No. 3" (1980), in the revised form of D. A. Vallado, P. Crawford,
   R. Hujsak and T. S. Kelso, "Revisiting Spacetrack Report #3", AIAA 2006-6753 (WGS-72 constants,
   "improved" mode). Only the near-Earth branch: orbits shorter than 225 minutes (the space stations,
   Hubble and the bright low satellites); deep-space orbits return null.
   Accuracy: about a kilometre at the element set's date, growing to a few kilometres a day later;
   pass times to within about a minute for a few days. Time is UTC (UT1 - UTC ignored).
   Used by: sky-guide.html, sky-games.html (their element sets come from satellite-watch.html at build time).
   Gives: gpSatParse(name,l1,l2,group) a record or null · gpSatProp(rec,ms) TEME {r,v} km, km/s ·
   gpSatMin(rec,minutes) the same from the element set's epoch · gpSatGmst(ms) radians ·
   gpSatLook(rec,ms,lat,lon) {az,el (°),range (km),r (TEME),ecf} · gpSatGeo(rec,ms) {lat,lon,h} ·
   gpSatSunEl(ms,lat,lon,sunECI) the Sun's height (°) · gpSatMag(m0,range,phase°) rough magnitude ·
   gpSatPasses(rec,t0,t1,lat,lon,sun) passes above 10° between t0 and t1 (ms), sorted, each
   {start,end,tmax,max,az0,azMax,az1,vis,vStart,vEnd,vAz0,vEl0,vAz1,vMax,vAzMax,mag}, where sun = {sunECI, sunlit}
   (the page's own Sun: satellite-watch.html's sunECI(date) and sunlit(p,s)) ·
   gpSatChecks(ok,tle,sats,sun) the shared self-check rows (ok(check, expected, result, pass)). Self-contained otherwise. */
const GPS_RE=6378.135,GPS_XKE=60/Math.sqrt(GPS_RE*GPS_RE*GPS_RE/398600.8),GPS_J2=0.001082616,GPS_J3=-0.00000253881,GPS_J4=-0.00000165597,GPS_J3OJ2=GPS_J3/GPS_J2,GPS_2PI=2*Math.PI;
function gpSatParse(name,l1,l2,group){try{
  l1=String(l1);l2=String(l2);if(!/^1 /.test(l1)||!/^2 /.test(l2)||l1.length<68||l2.length<68)return null;
  const num=(s,a,b)=>parseFloat(s.slice(a,b)),expo=s=>{s=s.trim();if(!s)return 0;const m=s.match(/^([+-]?)(\d+)([+-]\d)$/);return m?parseFloat((m[1]||'')+'0.'+m[2])*Math.pow(10,+m[3]):0};
  const yy=+l1.slice(18,20),doy=num(l1,20,32),year=yy<57?2000+yy:1900+yy,epoch=Date.UTC(year,0,1)+(doy-1)*864e5;
  const D=Math.PI/180,rec={name:String(name).trim(),group:group||'',id:l1.slice(2,7).trim(),epoch,bstar:expo(l1.slice(53,61)),
    inclo:num(l2,8,16)*D,nodeo:num(l2,17,25)*D,ecco:parseFloat('0.'+l2.slice(26,33).trim()),argpo:num(l2,34,42)*D,mo:num(l2,43,51)*D,revs:num(l2,52,63)};
  if(![rec.inclo,rec.nodeo,rec.ecco,rec.argpo,rec.mo,rec.revs,rec.bstar].every(isFinite)||rec.revs<=0)return null;
  rec.no=rec.revs/(1440/GPS_2PI);return gpSatInit(rec)?rec:null}catch(e){return null}}
function gpSatInit(s){const {ecco,inclo,argpo,mo,bstar}=s,x2o3=2/3;
  // recover the original mean motion and semi-major axis (initl)
  const eccsq=ecco*ecco,omeosq=1-eccsq,rteosq=Math.sqrt(omeosq),cosio=Math.cos(inclo),cosio2=cosio*cosio;
  const ak=Math.pow(GPS_XKE/s.no,x2o3),d1=0.75*GPS_J2*(3*cosio2-1)/(rteosq*omeosq);let del=d1/(ak*ak);
  const adel=ak*(1-del*del-del*(1/3+134*del*del/81));del=d1/(adel*adel);const no=s.no/(1+del);
  const ao=Math.pow(GPS_XKE/no,x2o3),sinio=Math.sin(inclo),po=ao*omeosq,con42=1-5*cosio2,con41=-con42-cosio2-cosio2,posq=po*po,rp=ao*(1-ecco);
  if(GPS_2PI/no>=225)return false;  // deep space: not handled here
  const ss=78/GPS_RE+1,qzms2t=Math.pow((120-78)/GPS_RE,4);let isimp=rp<220/GPS_RE+1,sfour=ss,qzms24=qzms2t;const perige=(rp-1)*GPS_RE;
  if(perige<156){sfour=perige-78;if(perige<98)sfour=20;qzms24=Math.pow((120-sfour)/GPS_RE,4);sfour=sfour/GPS_RE+1}
  const pinvsq=1/posq,tsi=1/(ao-sfour),eta=ao*ecco*tsi,etasq=eta*eta,eeta=ecco*eta,psisq=Math.abs(1-etasq),coef=qzms24*Math.pow(tsi,4),coef1=coef/Math.pow(psisq,3.5);
  const cc2=coef1*no*(ao*(1+1.5*etasq+eeta*(4+etasq))+0.375*GPS_J2*tsi/psisq*con41*(8+3*etasq*(8+etasq))),cc1=bstar*cc2,cc3=ecco>1e-4?-2*coef*tsi*GPS_J3OJ2*no*sinio/ecco:0,x1mth2=1-cosio2;
  const cc4=2*no*coef1*ao*omeosq*(eta*(2+0.5*etasq)+ecco*(0.5+2*etasq)-GPS_J2*tsi/(ao*psisq)*(-3*con41*(1-2*eeta+etasq*(1.5-0.5*eeta))+0.75*x1mth2*(2*etasq-eeta*(1+etasq))*Math.cos(2*argpo)));
  const cc5=2*coef1*ao*omeosq*(1+2.75*(etasq+eeta)+eeta*etasq),cosio4=cosio2*cosio2,temp1=1.5*GPS_J2*pinvsq*no,temp2=0.5*temp1*GPS_J2*pinvsq,temp3=-0.46875*GPS_J4*pinvsq*pinvsq*no;
  const mdot=no+0.5*temp1*rteosq*con41+0.0625*temp2*rteosq*(13-78*cosio2+137*cosio4);
  const argpdot=-0.5*temp1*con42+0.0625*temp2*(7-114*cosio2+395*cosio4)+temp3*(3-36*cosio2+49*cosio4),xhdot1=-temp1*cosio;
  const nodedot=xhdot1+(0.5*temp2*(4-19*cosio2)+2*temp3*(3-7*cosio2))*cosio;
  const omgcof=bstar*cc3*Math.cos(argpo),xmcof=ecco>1e-4?-x2o3*coef*bstar/eeta:0,nodecf=3.5*omeosq*xhdot1*cc1,t2cof=1.5*cc1;
  const xlcof=Math.abs(cosio+1)>1.5e-12?-0.25*GPS_J3OJ2*sinio*(3+5*cosio)/(1+cosio):-0.25*GPS_J3OJ2*sinio*(3+5*cosio)/1.5e-12,aycof=-0.5*GPS_J3OJ2*sinio;
  const delmo=Math.pow(1+eta*Math.cos(mo),3),sinmao=Math.sin(mo),x7thm1=7*cosio2-1;let d2=0,d3=0,d4=0,t3cof=0,t4cof=0,t5cof=0;
  if(!isimp){const cc1sq=cc1*cc1;d2=4*ao*tsi*cc1sq;const temp=d2*tsi*cc1/3;d3=(17*ao+sfour)*temp;d4=0.5*temp*ao*tsi*(221*ao+31*sfour)*cc1;
    t3cof=d2+2*cc1sq;t4cof=0.25*(3*d3+cc1*(12*d2+10*cc1sq));t5cof=0.2*(3*d4+12*cc1*d3+6*d2*d2+15*cc1sq*(2*d2+cc1sq))}
  Object.assign(s,{k:{no,ao,isimp,con41,x1mth2,x7thm1,cc1,cc4,cc5,d2,d3,d4,t2cof,t3cof,t4cof,t5cof,mdot,argpdot,nodedot,omgcof,xmcof,nodecf,xlcof,aycof,delmo,sinmao,eta}});return true}
function gpSatMin(s,t){const k=s.k;if(!k)return null;const {bstar,ecco,inclo,argpo,nodeo,mo}=s;
  const xmdf=mo+k.mdot*t,argpdf=argpo+k.argpdot*t,nodedf=nodeo+k.nodedot*t,t2=t*t;let argpm=argpdf,mm=xmdf,nodem=nodedf+k.nodecf*t2,tempa=1-k.cc1*t,tempe=bstar*k.cc4*t,templ=k.t2cof*t2;
  if(!k.isimp){const delomg=k.omgcof*t,delm=k.xmcof*(Math.pow(1+k.eta*Math.cos(xmdf),3)-k.delmo),temp=delomg+delm;mm=xmdf+temp;argpm=argpdf-temp;const t3=t2*t,t4=t3*t;
    tempa=tempa-k.d2*t2-k.d3*t3-k.d4*t4;tempe=tempe+bstar*k.cc5*(Math.sin(mm)-k.sinmao);templ=templ+k.t3cof*t3+t4*(k.t4cof+t*k.t5cof)}
  const am=Math.pow(GPS_XKE/k.no,2/3)*tempa*tempa,nm=GPS_XKE/Math.pow(am,1.5);let em=ecco-tempe;if(em>=1||em<-0.001||am<0.95)return null;if(em<1e-6)em=1e-6;
  mm=mm+k.no*templ;let xlm=mm+argpm+nodem;nodem=nodem%GPS_2PI;argpm=argpm%GPS_2PI;xlm=xlm%GPS_2PI;mm=(xlm-argpm-nodem)%GPS_2PI;
  const sinip=Math.sin(inclo),cosip=Math.cos(inclo),axnl=em*Math.cos(argpm);let temp=1/(am*(1-em*em));const aynl=em*Math.sin(argpm)+temp*k.aycof,xl=mm+argpm+nodem+temp*k.xlcof*axnl;
  // Kepler's equation
  const u=(xl-nodem)%GPS_2PI;let eo1=u,tem5=9999.9,ktr=1,sineo1=0,coseo1=0;
  while(Math.abs(tem5)>=1e-12&&ktr<=10){sineo1=Math.sin(eo1);coseo1=Math.cos(eo1);tem5=1-coseo1*axnl-sineo1*aynl;tem5=(u-aynl*coseo1+axnl*sineo1-eo1)/tem5;if(Math.abs(tem5)>=0.95)tem5=tem5>0?0.95:-0.95;eo1+=tem5;ktr++}
  const ecose=axnl*coseo1+aynl*sineo1,esine=axnl*sineo1-aynl*coseo1,el2=axnl*axnl+aynl*aynl,pl=am*(1-el2);if(pl<0)return null;
  const rl=am*(1-ecose),rdotl=Math.sqrt(am)*esine/rl,rvdotl=Math.sqrt(pl)/rl,betal=Math.sqrt(1-el2);temp=esine/(1+betal);
  const sinu=am/rl*(sineo1-aynl-axnl*temp),cosu=am/rl*(coseo1-axnl+aynl*temp);let su=Math.atan2(sinu,cosu);const sin2u=(cosu+cosu)*sinu,cos2u=1-2*sinu*sinu;
  temp=1/pl;const temp1=0.5*GPS_J2*temp,temp2=temp1*temp;
  const mrt=rl*(1-1.5*temp2*betal*k.con41)+0.5*temp1*k.x1mth2*cos2u;su=su-0.25*temp2*k.x7thm1*sin2u;
  const xnode=nodem+1.5*temp2*cosip*sin2u,xinc=inclo+1.5*temp2*cosip*sinip*cos2u,mvt=rdotl-nm*temp1*k.x1mth2*sin2u/GPS_XKE,rvdot=rvdotl+nm*temp1*(k.x1mth2*cos2u+1.5*k.con41)/GPS_XKE;
  const sinsu=Math.sin(su),cossu=Math.cos(su),snod=Math.sin(xnode),cnod=Math.cos(xnode),sini=Math.sin(xinc),cosi=Math.cos(xinc),xmx=-snod*cosi,xmy=cnod*cosi;
  const ux=xmx*sinsu+cnod*cossu,uy=xmy*sinsu+snod*cossu,uz=sini*sinsu,vx=xmx*cossu-cnod*sinsu,vy=xmy*cossu-snod*sinsu,vz=sini*cossu,vk=GPS_RE*GPS_XKE/60;
  if(mrt<1)return null;  // decayed
  return {r:[mrt*ux*GPS_RE,mrt*uy*GPS_RE,mrt*uz*GPS_RE],v:[(mvt*ux+rvdot*vx)*vk,(mvt*uy+rvdot*vy)*vk,(mvt*uz+rvdot*vz)*vk]}}
const gpSatProp=(s,ms)=>gpSatMin(s,(ms-s.epoch)/6e4);
// Greenwich mean sidereal time, IAU 1982 (as in Vallado's gstime)
function gpSatGmst(ms){const jd=ms/864e5+2440587.5,t=(jd-2451545)/36525;let g=(-6.2e-6*t*t*t+0.093104*t*t+(876600*3600+8640184.812866)*t+67310.54841)*Math.PI/180/240;g%=GPS_2PI;return g<0?g+GPS_2PI:g}
const gpSatEcf=(r,g)=>[r[0]*Math.cos(g)+r[1]*Math.sin(g),-r[0]*Math.sin(g)+r[1]*Math.cos(g),r[2]];
// the observer on the WGS-84 ellipsoid, at sea level
function gpSatSite(lat,lon){const D=Math.PI/180,a=6378.137,f=1/298.257223563,e2=f*(2-f),sl=Math.sin(lat*D),cl=Math.cos(lat*D),N=a/Math.sqrt(1-e2*sl*sl);
  return {p:[N*cl*Math.cos(lon*D),N*cl*Math.sin(lon*D),N*(1-e2)*sl],sl,cl,so:Math.sin(lon*D),co:Math.cos(lon*D)}}
function gpSatEnu(site,e){const d=[e[0]-site.p[0],e[1]-site.p[1],e[2]-site.p[2]],E=-site.so*d[0]+site.co*d[1],N=-site.sl*site.co*d[0]-site.sl*site.so*d[1]+site.cl*d[2],U=site.cl*site.co*d[0]+site.cl*site.so*d[1]+site.sl*d[2];
  return {E,N,U,range:Math.hypot(E,N,U),d}}
function gpSatLook(s,ms,lat,lon,site){const pv=gpSatProp(s,ms);if(!pv)return null;const g=gpSatGmst(ms),ecf=gpSatEcf(pv.r,g),q=gpSatEnu(site||gpSatSite(lat,lon),ecf);
  return {az:((Math.atan2(q.E,q.N)*180/Math.PI)+360)%360,el:Math.asin(q.U/q.range)*180/Math.PI,range:q.range,r:pv.r,ecf,g,d:q.d}}
function gpSatGeo(s,ms){const pv=gpSatProp(s,ms);if(!pv)return null;const e=gpSatEcf(pv.r,gpSatGmst(ms)),a=6378.137,f=1/298.257223563,e2=f*(2-f),p=Math.hypot(e[0],e[1]);
  let lat=Math.atan2(e[2],p*(1-e2)),h=0;for(let i=0;i<6;i++){const sl=Math.sin(lat),N=a/Math.sqrt(1-e2*sl*sl);h=p/Math.cos(lat)-N;lat=Math.atan2(e[2],p*(1-e2*N/(N+h)))}
  return {lat:lat*180/Math.PI,lon:Math.atan2(e[1],e[0])*180/Math.PI,h}}
function gpSatSunEl(ms,lat,lon,sunECI){const s=sunECI(new Date(ms)),g=gpSatGmst(ms),e=gpSatEcf(s,g),site=gpSatSite(lat,lon);
  return Math.asin(site.cl*site.co*e[0]+site.cl*site.so*e[1]+site.sl*e[2])*180/Math.PI}
// a rough brightness: m0 at 1,000 km and half lit (a diffusely reflecting ball), phase = Sun-satellite-observer angle
function gpSatMag(m0,range,phase){const f=phase*Math.PI/180,F=(Math.sin(f)+(Math.PI-f)*Math.cos(f))/Math.PI;return m0+5*Math.log10(range/1000)-2.5*Math.log10(Math.max(1e-4,F*Math.PI))}
function gpSatPasses(s,t0,t1,lat,lon,sun,m0){const site=gpSatSite(lat,lon),out=[],step=20000,min=10;let up=null,prevEl=null;
  for(let t=t0;t<=t1+step;t+=step){const l=gpSatLook(s,t,lat,lon,site);if(!l){up=null;continue}
    if(l.el>=min){if(!up){up={start:t,max:l.el,tmax:t,az0:l.az,azMax:l.az,vis:false,vStart:null,vEnd:null,vMax:-90,mag:99}}
      if(l.el>up.max){up.max=l.el;up.tmax=t;up.azMax=l.az}
      const sv=sun.sunECI(new Date(t)),lit=sun.sunlit({x:l.r[0],y:l.r[1],z:l.r[2]},sv),dark=gpSatSunEl(t,lat,lon,sun.sunECI)<-6;
      if(lit&&dark){if(up.vStart==null){up.vStart=t;up.vAz0=l.az;up.vEl0=l.el}up.vEnd=t;up.vAz1=l.az;up.vis=true;if(l.el>up.vMax){up.vMax=l.el;up.vAzMax=l.az}
        const se=gpSatEcf(sv,l.g),to=l.d.map(x=>-x/l.range),ph=Math.acos(Math.max(-1,Math.min(1,se[0]*to[0]+se[1]*to[1]+se[2]*to[2])))*180/Math.PI;up.mag=Math.min(up.mag,gpSatMag(m0==null?3:m0,l.range,ph))}
      up.end=t;up.az1=l.az}
    else if(up){out.push(up);up=null}
    prevEl=l.el}
  if(up)out.push(up);return out.filter(p=>p.start>=t0-step&&p.start<=t1).sort((a,b)=>a.start-b.start)}
// the self-checks every page using this file shows: parsing, SGP4 against its published test case, the ISS's height,
// the shadow test and the pass list
function gpSatChecks(ok,tle,sats,sun){const dw=ms=>new Date(ms).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}),ep=sats.length?Math.max(...sats.map(s=>s.epoch)):null;
  ok("Satellite orbits parsed (Satellite Watch's daily snapshot)",'every element set read; the ISS among them',Array.isArray(tle)?`${sats.length} of ${tle.length}: ${sats.map(s=>s.short||s.name).join(', ')}; orbits from ${ep?dw(ep):'?'}`:'no orbits written into this copy',Array.isArray(tle)&&tle.length>0&&sats.length===tle.length&&sats.some(s=>s.id==='25544'));
  const v=gpSatParse('00005','1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753','2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667'),q0=v&&gpSatMin(v,0),q6=v&&gpSatMin(v,360),
    e0=q0?Math.hypot(q0.r[0]-7022.46529266,q0.r[1]+1400.08296755,q0.r[2]-0.03995155):1e9,e6=q6?Math.hypot(q6.r[0]+7154.03120202,q6.r[1]+3783.17682504,q6.r[2]+3536.19412294):1e9;
  ok('SGP4 against the published test satellite 00005 (Vallado et al. 2006), at 0 and 6 hours','within 1 metre',`${(e0*1000).toFixed(2)} m and ${(e6*1000).toFixed(2)} m`,e0<0.001&&e6<0.001);
  const iss=sats.find(s=>s.id==='25544'),g=iss&&gpSatGeo(iss,iss.epoch);
  ok("The ISS's height at the time of its element set",'400–430 km',g?`${g.h.toFixed(1)} km`:'no ISS orbit',!!g&&g.h>=400&&g.h<=430);
  const sl=sun&&sun.sunlit,S=[1,0,0],c=sl?[sl({x:7000,y:0,z:0},S),sl({x:-7000,y:0,z:0},S),sl({x:-7000,y:0,z:7000},S),sl({x:-7000,y:3000,z:0},S)]:[];
  ok('Sunlight test (Sun along +x): day side, right behind the Earth, far off the shadow, just inside it','lit, shadow, lit, shadow',sl?c.map(x=>x?'lit':'shadow').join(', '):'no Sun test',c.join()==='true,false,true,false');
  if(iss&&sun){const all=[];for(const s of sats)all.push(...gpSatPasses(s,iss.epoch,iss.epoch+864e5,28.61,77.21,sun,s.m0));const L=gpSatPasses(iss,iss.epoch,iss.epoch+864e5,28.61,77.21,sun,iss.m0);
    const sorted=L.every((q,i)=>!i||L[i-1].start<=q.start),sane=all.every(q=>q.start<=q.tmax&&q.tmax<=q.end&&q.max>=10&&(!q.vis||(q.vStart>=q.start&&q.vEnd<=q.end)));
    ok('Pass list: the ISS over Delhi in the day after its element set','in time order; each rises, peaks and sets, and is seen only inside the pass',`${L.length} ISS passes (${L.filter(q=>q.vis).length} visible); ${all.length} for all ${sats.length}; ${sorted&&sane?'all in order':'out of order'}`,L.length>=3&&sorted&&sane)}
  else ok('Pass list: the ISS over Delhi','passes in time order','no orbits',false)}
