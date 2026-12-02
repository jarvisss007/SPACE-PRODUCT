// Golapada road-weather rules of thumb, shared by weather.html and me.html (injected by build_site.py).
const WETC=new Set([51,53,55,61,63,65,80,81,82]),STORM=new Set([95,96,99]),FRZ=new Set([48,56,57,66,67]),SNOW=new Set([71,73,75,77,85,86]);
function hourRisk(x){const r=[],a=(l,k,v)=>r.push({l,k,v});
  if(STORM.has(x.code))a(2,'storm');
  if(FRZ.has(x.code))a(2,'freeze');
  if(SNOW.has(x.code))a(2,'snow');
  if(x.temp!=null&&x.temp<=1&&(x.pr>0||WETC.has(x.code)))a(2,'ice',x.temp);
  if(x.vis!=null){if(x.vis<1000)a(2,'vis',x.vis);else if(x.vis<5000)a(1,'vis',x.vis)}
  if(x.gust!=null){if(x.gust>=75)a(2,'gust',x.gust);else if(x.gust>=50)a(1,'gust',x.gust)}
  if(x.pr!=null){if(x.pr>=4)a(2,'rain',x.pr);else if(x.pr>=0.5)a(1,'rain',x.pr)}
  if(x.code===45||(x.temp!=null&&x.dew!=null&&x.temp-x.dew<=1&&x.gust!=null&&x.gust<15&&!(x.pr>0)))a(1,'fog');
  return r}
// hours: [{t,temp,dew,pr,code,gust,vis}], dry: days in a row before today with under 1 mm of rain
function roadRisk(hours,dry){const by={};let lvl=0;const per=hours.map(x=>{const r=hourRisk(x);let m=0;
    r.forEach(e=>{m=Math.max(m,e.l);const b=by[e.k];if(!b)by[e.k]={l:e.l,t:x.t,v:e.v,worstT:x.t};else{b.l=Math.max(b.l,e.l);
      const worse=e.k==='vis'||e.k==='ice'?e.v<b.v:e.v>b.v;if(e.v!=null&&worse){b.v=e.v;b.worstT=x.t}}});lvl=Math.max(lvl,m);return m});
  const wi=hours.findIndex(x=>x.pr>=0.2);
  if(wi>=0&&dry>=7){by.slick={l:1,t:hours[wi].t,v:dry};lvl=Math.max(lvl,1);per[wi]=Math.max(per[wi],1)}
  return {lvl,by,per}}
const LVL=[['Good driving weather','ok','Good'],['Take care','','Care'],['Hazardous weather','bad','Hazard']];
// one short phrase for the main reason, for one-line alerts (My Space)
function roadBrief(R,us){const B=R.by,h=s=>{const x=+s.slice(11,13);return `${(x%12)||12} ${x<12?'am':'pm'}`},
    kmh=x=>`${Math.round(x)} km/h`+(us?` (${Math.round(x*0.621371)} mph)`:''),km=m=>`${(m/1000).toFixed(1)} km`+(us?` (${(m/1609.34).toFixed(1)} mi)`:'');
  const P={storm:b=>`thunderstorm from ${h(b.t)}`,freeze:b=>`freezing rain or fog from ${h(b.t)}`,snow:b=>`snow from ${h(b.t)}`,ice:b=>`black ice possible around ${h(b.worstT)}`,
    vis:b=>`visibility down to ${km(b.v)} around ${h(b.worstT)}`,gust:b=>`gusts up to ${kmh(b.v)} around ${h(b.worstT)}`,rain:b=>`rain up to ${b.v.toFixed(1)} mm an hour around ${h(b.worstT)}`,
    slick:b=>`first rain in ${b.v} days from ${h(b.t)}, slippery roads`,fog:b=>`fog may form from ${h(b.t)}`};
  const ks=['storm','freeze','snow','ice','vis','gust','rain','slick','fog'].filter(k=>B[k]).sort((x,y)=>B[y].l-B[x].l);
  return ks.slice(0,2).map(k=>P[k](B[k])).join('; ')}
