// ---- tools/home.js: the home page's own script (written into index.html by tools/make_index.py) ----
// Tonight over your place, your daily ring, the tidy labs, and the home page's checks.
// The sky maths and the list of tonight's sights are Tonight's Sky's own code: build_site.py writes it in at the
// golapada-tonight marker, cut from tonight.html, so the two pages always agree.
(()=>{'use strict';
const $=id=>document.getElementById(id),D=Math.PI/180,EPS=23.4393*D,norm=a=>((a%360)+360)%360,jdOf=ms=>ms/86400000+2440587.5;
/*golapada-lib:planets*/
/*golapada-tonight*/
/*golapada-lib:place*/
const esc=gpEsc,still=matchMedia('(prefers-reduced-motion: reduce)').matches,NOW=Date.now();

// ---- the hero's backdrop: slow-turning stars with the planets' orbits sketched in ----
(()=>{const c=$('sky'),g=c.getContext('2d');let W=0,H=0,stars=[];
  function size(){const r=Math.min(2,devicePixelRatio||1);W=c.clientWidth;H=c.clientHeight;c.width=Math.round(W*r);c.height=Math.round(H*r);g.setTransform(r,0,0,r,0,0);let s=11;const R=()=>{s=(s*16807)%2147483647;return s/2147483647};stars=Array.from({length:Math.round(W*H/2200)},()=>[R()*2-1,R()*2-1,R(),R()])}
  function draw(t){const cx=W*0.86,cy=H*0.12,M=Math.max(W,H);g.clearRect(0,0,W,H);const bg=g.createRadialGradient(cx,cy,0,cx,cy,M*0.9);bg.addColorStop(0,'#142046');bg.addColorStop(.5,'#070c1c');bg.addColorStop(1,'#04060b');g.fillStyle=bg;g.fillRect(0,0,W,H);
    const a=still?0:t*0.000012;for(const [x,y,m,tw] of stars){const X=cx+(x*Math.cos(a)-y*Math.sin(a))*M,Y=cy+(x*Math.sin(a)+y*Math.cos(a))*M;if(X<0||X>W||Y<0||Y>H)continue;g.globalAlpha=.2+m*.55*(still?1:.75+.25*Math.sin(t*0.002+tw*20));g.fillStyle='#fff';g.fillRect(X,Y,m>0.93?1.8:1.1,m>0.93?1.8:1.1)}g.globalAlpha=1;
    const P=[[60,0.000060],[95,0.000044],[135,0.000037],[180,0.000030],[250,0.000016],[330,0.000012]];
    for(const [r] of P){const rr=r*Math.min(1.6,M/900);g.strokeStyle='rgba(157,184,255,.07)';g.beginPath();g.ellipse(cx,cy,rr,rr*0.42,-0.25,0,7);g.stroke()}
    const fade=g.createLinearGradient(0,H*0.35,0,H);fade.addColorStop(0,'rgba(4,6,11,0)');fade.addColorStop(1,'rgba(4,6,11,.9)');g.fillStyle=fade;g.fillRect(0,0,W,H);
    if(!still&&!document.hidden)requestAnimationFrame(draw)}
  size();new ResizeObserver(()=>{size();if(still)draw(0)}).observe(c);requestAnimationFrame(draw);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!still)requestAnimationFrame(draw)})})();

// ---- tonight over your place ----
const saved=gpSavedPlace(),ST=gpStartPlace(CITIES,saved),ROW=ST.row||CITIES[ST.i>=0?ST.i:0];
const P={n:String(ROW[0]),lat:+ROW[1],lon:+ROW[2],tz:gpOkTZ(ROW[3])?ROW[3]:gpPhoneTZ(),from:ST.from};
const tf=new Intl.DateTimeFormat(undefined,{hour:'numeric',minute:'2-digit',timeZone:P.tz}),hf=new Intl.DateTimeFormat(undefined,{hour:'numeric',timeZone:P.tz});
const lowAmPm=s=>s.replace(/\b(AM|PM)\b/g,m=>m.toLowerCase());
const fmt=t=>lowAmPm(tf.format(new Date(t))),fmtH=t=>lowAmPm(hf.format(new Date(t)));
const partsOf=t=>{const o={};for(const p of new Intl.DateTimeFormat('en-US',{timeZone:P.tz,year:'numeric',month:'numeric',day:'numeric',hour:'numeric',hourCycle:'h23'}).formatToParts(new Date(t)))if(p.type!=='literal')o[p.type]=+p.value;return o};
// the night to show: this evening's, or last night's while it is still dark
function pickNight(now){const p=partsOf(now);let n=nightOf(P.lat,P.lon,p.year,p.month,p.day);
  if(now<n.noon){const y=new Date(Date.UTC(p.year,p.month-1,p.day-1)),q=nightOf(P.lat,P.lon,y.getUTCFullYear(),y.getUTCMonth()+1,y.getUTCDate());if(now<q.t1)n=q}
  return n}
const PHN=el=>el<12?'New Moon':el<84?'Waxing crescent':el<96?'First quarter':el<168?'Waxing gibbous':el<192?'Full Moon':el<264?'Waning gibbous':el<276?'Last quarter':el<348?'Waning crescent':'New Moon';
const up=h=>h<25?'low':h<55?'halfway up':'high';
// a cloud word only from the forecast Tonight's Sky already fetched for this place (read only; no network here)
function cloudWord(n,raw){let c;try{if(!raw||raw.length>400000)return null;c=JSON.parse(raw)}catch(e){return null}
  if(!c||typeof c!=='object'||typeof c.k!=='string'||typeof c.t!=='number'||!c.f||!c.f.hourly)return null;
  if(NOW-c.t>12*36e5||c.t>NOW+6e4)return null;
  const r1=x=>Math.round(x*10)/10;if(!c.k.includes(`latitude=${r1(P.lat)}&longitude=${r1(P.lon)}&`))return null;
  const T=c.f.hourly.time,C=c.f.hourly.cloud_cover;if(!Array.isArray(T)||!Array.isArray(C)||T.length!==C.length||T.length>5000)return null;
  const hrs=[];for(let i=0;i<T.length;i++){const t=Date.parse(String(T[i])+'Z'),v=C[i];if(!isFinite(t)||typeof v!=='number'||!isFinite(v))continue;
    if(t<n.t0||t>n.t1||t<NOW-36e5)continue;const jd=jdOf(t);if(altaz(sun(jd),jd,P.lat,P.lon).alt>=-6)continue;hrs.push([t,Math.max(0,Math.min(100,v))])}
  if(hrs.length<2)return null;const avg=a=>a.reduce((s,h)=>s+h[1],0)/a.length;let word;
  if(hrs.every(h=>h[1]<=30))word='Clear tonight';else if(hrs.every(h=>h[1]>=70))word='Cloudy tonight';
  else{let after=null;for(let i=1;i<hrs.length-1;i++){if(hrs[i-1][1]>=40&&avg(hrs.slice(i))<40){after=hrs[i][0];break}}
    word=after?`Clear-ish after ${fmtH(after)}`:avg(hrs)<40?'Mostly clear':avg(hrs)<70?'Patchy cloud':'Mostly cloudy'}
  return {word,at:c.t}}
// the Moon at its true phase: k = fraction lit, el = degrees from the Sun (under 180 = growing); lit side flips south of the equator
function drawMoon(cv,k,el,south){const r0=Math.min(2,devicePixelRatio||1),w=cv.clientWidth||168;cv.width=Math.round(w*r0);cv.height=Math.round(w*r0);
  const g=cv.getContext('2d');g.setTransform(r0,0,0,r0,0,0);const cx=w/2,cy=w/2,r=w/2-8;g.clearRect(0,0,w,w);
  const halo=g.createRadialGradient(cx,cy,r*.9,cx,cy,r+8);halo.addColorStop(0,`rgba(255,240,200,${.10+.22*k})`);halo.addColorStop(1,'rgba(255,240,200,0)');g.fillStyle=halo;g.beginPath();g.arc(cx,cy,r+8,0,7);g.fill();
  g.fillStyle='#161c28';g.beginPath();g.arc(cx,cy,r,0,7);g.fill();
  g.save();g.translate(cx,cy);if((el>180)!==!!south)g.scale(-1,1);
  const tx=r*Math.abs(1-2*k);g.beginPath();g.arc(0,0,r,-Math.PI/2,Math.PI/2,false);g.ellipse(0,0,tx,r,0,Math.PI/2,-Math.PI/2,k<0.5);g.closePath();
  const lit=g.createRadialGradient(-r*.3,-r*.35,r*.1,0,0,r*1.05);lit.addColorStop(0,'#fffaf0');lit.addColorStop(.6,'#efe6d2');lit.addColorStop(1,'#cfc3a8');g.fillStyle=lit;g.fill();
  g.clip();g.fillStyle='rgba(120,112,98,.28)';for(const [x,y,s] of [[-.25,-.3,.22],[.18,-.2,.16],[.05,.15,.2],[-.35,.2,.13],[.3,.35,.1],[-.05,-.55,.09]]){g.beginPath();g.ellipse(x*r,y*r,s*r,s*r*.8,.4,0,7);g.fill()}
  g.restore();g.strokeStyle='rgba(255,255,255,.08)';g.lineWidth=1;g.beginPath();g.arc(cx,cy,r,0,7);g.stroke()}
const arrow=az=>`<svg viewBox="0 0 40 40" aria-hidden="true"><circle class="cmp" cx="20" cy="20" r="17"/><text x="20" y="11" text-anchor="middle" font-size="7" fill="#6f7d90" font-family="sans-serif">N</text><path class="arw" transform="rotate(${Math.round(az)} 20 20)" d="M20 9l4.5 12h-9z"/><circle cx="20" cy="20" r="2" fill="#6f7d90"/></svg>`;
const NT=pickNight(NOW),inNight=NOW>=NT.t0&&NOW<=NT.t1,listNight={...NT,t0:inNight?Math.max(NT.t0,NOW-15*6e4):NT.t0};
const ALL=buildList(P.lat,P.lon,listNight,{},[]);
const TOP=[...ALL].sort((a,b)=>a.pr-b.pr||b.alt-a.alt).slice(0,3).sort((a,b)=>a.t-b.t);
const tMoon=inNight?NOW:NT.t0+2*36e5,MPH=moonPhase(jdOf(tMoon)),MPCT=Math.round(MPH.k*100);
let CLOUD=null;try{CLOUD=cloudWord(NT,localStorage.getItem('gp-stargaze-last'))}catch(e){}
(()=>{const p=P.from==='saved'?'your place from My Space':P.from==='zone'?'a city in your time zone':'';
  $('hxPlace').innerHTML=`Tonight over <b>${esc(P.n)}</b>${p?`, ${p}`:''} · <a href="me.html">${P.from==='saved'?'change':'set your place'}</a>`;
  const d=new Intl.DateTimeFormat(undefined,{weekday:'short',day:'numeric',month:'short',timeZone:P.tz}).format(new Date(NT.t0));
  $('hxKick').textContent=`${inNight?'Tonight, now':'Tonight'} · ${d}`;
  const bits=[];
  if(CLOUD)bits.push(CLOUD.word);else if(NT.dark)bits.push(inNight&&NOW>=NT.dark&&(!NT.dawn||NOW<NT.dawn)?'Dark now':`Dark by ${fmt(NT.dark)}`);else if(NT.dusk)bits.push(`Dusk at ${fmt(NT.dusk)}`);else bits.push('A bright night');
  bits.push(MPH.k<0.03?'No Moon':`Moon ${MPCT}%`);
  const star=[...ALL].sort((a,b)=>a.pr-b.pr||b.alt-a.alt).find(i=>i.name!=='The Moon');if(star)bits.push(`${star.name} ${up(star.alt)} in the ${dir(star.az)}`);
  $('hxLine').innerHTML=bits.map(esc).join('<i aria-hidden="true">·</i><span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">, </span>');
  $('hxSrc').innerHTML=CLOUD?`Cloud from the Open-Meteo forecast Tonight’s Sky fetched ${Math.max(1,Math.round((NOW-CLOUD.at)/36e5))} h ago; the sky itself is worked out on this phone.`
    :`Worked out on this phone. For clouds and the full sky map, open <a href="tonight.html" style="color:var(--lox)">Tonight’s Sky</a>.`;
  const L=$('hxList');
  L.innerHTML=TOP.length?TOP.map(i=>`<li><a href="tonight.html">${arrow(i.az)}<b>${esc(i.name)}</b><time>${fmt(i.t)}</time><span>${esc(dir(i.az)[0].toUpperCase()+dir(i.az).slice(1))}, ${esc(height(i.alt))}<em> · ${esc(String(i.what).split(/(?<=\.)\s/)[0])}</em></span></a></li>`).join('')
    :`<li class="empty">Nothing bright is well placed tonight from ${esc(P.n)}. The bright planets may be too close to the Sun; try the <a href="sky-guide.html" style="color:var(--lox)">Sky Guide</a> for the stars.</li>`;
  // the Moon: phase, and when it is up
  const mAlt=t=>altaz(moon(jdOf(t)),jdOf(t),P.lat,P.lon).alt;
  const rise=crossing(mAlt,NT.t0,NT.t1,0,true),set=crossing(mAlt,NT.t0,NT.t1,0,false),upAt0=mAlt(NT.t0)>0;
  const when=MPH.k<0.03?'too close to the Sun to see':upAt0?(set?`up at sunset, sets ${fmt(set)}`:'up all night'):rise?`rises ${fmt(rise)}`:'not up tonight';
  const name=PHN(MPH.el);
  $('hxMoonTxt').innerHTML=`<b>${name}</b>${MPCT}% lit · ${esc(when)}`;
  const cv=$('hxMoon');cv.setAttribute('aria-label',`The Moon tonight: ${name}, ${MPCT}% lit, ${when}.`);
  const paint=()=>drawMoon(cv,MPH.k,MPH.el,P.lat<0);paint();new ResizeObserver(paint).observe(cv)})();

// ---- your daily ring: reads what other pages keep on this phone; never writes it ----
const ymd=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
const YMD=/^\d{4}-\d{2}-\d{2}$/,addDay=(k,n)=>{const [y,m,d]=k.split('-').map(Number);return ymd(new Date(y,m-1,d+n))};
const parse=(raw,max)=>{if(typeof raw!=='string'||raw.length>max)return null;try{const o=JSON.parse(raw);return o&&typeof o==='object'&&!Array.isArray(o)&&o.v===1?o:null}catch(e){return null}};
const isObj=o=>o&&typeof o==='object'&&!Array.isArray(o);
const runOf=(has,today)=>{let k=has(today)?today:addDay(today,-1),n=0;while(has(k)&&n<400){n++;k=addDay(k,-1)}return n};
// each reader: (stored text, today) -> {f: ring fill 0-1, c: the word in the middle, s: the line under it, done}
const RING={
  riddle(raw,today){const o=parse(raw,60000),d=o&&isObj(o.days)?o.days:{},sc=k=>YMD.test(k)&&Number.isInteger(d[k])&&d[k]>=0&&d[k]<=5?d[k]:null,s=sc(today),run=runOf(k=>sc(k)>=1,today);
    return s===null?{f:0,c:run?String(run):'?',s:run?`Keep your ${run}-day run`:'Today’s riddle'}:{f:1,done:true,c:run?String(run):'✓',s:s>0?'Solved today':'Played today'}},
  diary(raw,night,morning){const o=parse(raw,200000),m=o&&isObj(o.m)?o.m:{},ok=k=>YMD.test(k)&&Array.isArray(m[k])&&(m[k][0]===1||m[k][0]===2),e=ok(night)?m[night][0]:0;
    let n=0;for(let i=0;i<30;i++)if(ok(addDay(night,-i)))n++;
    return e?{f:1,done:true,c:String(n),s:e===1?(morning?'Seen last night':'Seen tonight'):'Cloudy, noted'}:{f:n/30,c:n?String(n):'+',s:morning?'Mark last night':'Look up tonight'}},
  cards(raw,day){const o=parse(raw,40000),c=o&&isObj(o.f)&&isObj(o.f.c)?o.f.c:{};let all=0,due=0;
    for(const [k,v] of Object.entries(c).slice(0,160)){if(!/^(c:[A-Za-z]{2,4}|s:[A-Za-z]{3,12})$/.test(k)||!Array.isArray(v)||!Number.isInteger(v[1]))continue;all++;if(v[1]<=day)due++}
    return !all?{f:0,c:'+',s:'Learn a few'}:due?{f:Math.max(0.04,1-due/all),c:String(due),s:`${due} card${due===1?'':'s'} due`}:{f:1,done:true,c:'✓',s:'All caught up'}},
  cosmic(raw,today){const o=parse(raw,20000),s=new Set(o&&Array.isArray(o.seen)?o.seen.filter(x=>typeof x==='string'&&YMD.test(x)).slice(-400):[]),run=runOf(k=>s.has(k),today);
    return s.has(today)?{f:1,done:true,c:String(run),s:'Collected today'}:{f:0,c:run?String(run):'+',s:'Collect today'}},
  pass(raw){const o=parse(raw,200000),st=o&&isObj(o.stamps)?o.stamps:{};const n=Math.min(30,Object.keys(st).filter(k=>/^[a-z0-9-]{2,40}$/.test(k)&&isObj(st[k])&&typeof st[k].d==='string').length);
    return {f:n/30,done:n>=30,c:n?String(n):'+',s:n?`${n} of 30 stamps`:'Ink a stamp'}}};
const RK={rcRiddle:'#9ee7ff',rcDiary:'#e8c46a',rcCards:'#b6a4ff',rcCosmic:'#ff9f5a',rcPass:'#ffd27a'};
function ringState(get){const now=new Date(),today=ymd(now),h=now.getHours(),night=h<12?addDay(today,-1):today,day=Math.floor(Date.UTC(now.getFullYear(),now.getMonth(),now.getDate())/864e5);
  return {rcRiddle:RING.riddle(get('gp-riddle'),today),rcDiary:RING.diary(get('gp-moondiary'),night,h<12),rcCards:RING.cards(get('gp-skygames'),day),rcCosmic:RING.cosmic(get('gp-cosmic'),today),rcPass:RING.pass(get('gp-passport'))}}
const lsGet=k=>{try{return localStorage.getItem(k)}catch(e){return null}};
function paintRing(S){let done=0,any=0;for(const [id,r] of Object.entries(S)){const a=$(id);if(!a)continue;a.style.setProperty('--rk',RK[id]);
    const pc=Math.round(Math.max(0,Math.min(1,r.f))*100),rv=a.querySelector('.rv');rv.setAttribute('stroke-dasharray',`${pc} 100`);rv.style.opacity=pc?1:0;a.querySelector('.rw i').textContent=r.c;a.querySelector('.rs').textContent=r.s;
    a.classList.toggle('done',!!r.done);a.setAttribute('aria-label',`${a.querySelector('b').textContent}: ${r.s}`);if(r.done&&id!=='rcPass')done++;if(r.f>0||r.c!=='+'&&r.c!=='?')any++}
  $('ringSum').textContent=done===4?'all four done today ✓':any?`${done} of 4 done today`:'five small things, kept only on this phone'}
const RS=ringState(lsGet);paintRing(RS);
addEventListener('pageshow',e=>{if(e.persisted)paintRing(ringState(lsGet))});

// ---- the labs: search across every group; paths tick from the labs you have opened ----
const labs=[...document.querySelectorAll('#groups .lab')],grps=[...document.querySelectorAll('#groups .grp[data-g]')],q=$('q');
function apply(){const s=q.value.trim().toLowerCase();let n=0;
  for(const l of labs){const ok=!s||l.dataset.text.includes(s)||l.dataset.use.includes(s)||l.dataset.topic.includes(s);l.hidden=!ok;if(ok)n++}
  for(const gp of grps){const m=gp.querySelectorAll('.lab:not([hidden])').length;gp.hidden=!!s&&!m;if(s){if(!gp.dataset.was)gp.dataset.was=gp.open?'1':'0';gp.open=m>0}else if(gp.dataset.was){gp.open=gp.dataset.was==='1';delete gp.dataset.was}}
  $('paths').hidden=!!s;$('none').hidden=n>0;$('qn').textContent=s?`${n} lab${n===1?'':'s'}`:''}
q.addEventListener('input',apply);
let seen=[];try{const v=JSON.parse(localStorage.getItem('golapada-seen')||'[]');if(Array.isArray(v))seen=v.filter(x=>typeof x==='string').slice(-500)}catch(e){}
let going=0;
document.querySelectorAll('.path').forEach(p=>{const li=[...p.querySelectorAll('li')];let done=0,next=null;li.forEach(x=>{const d=seen.includes(x.dataset.f);x.classList.toggle('done',d);if(d)done++;else if(!next)next=x});if(next&&done)next.classList.add('next');
  p.querySelector('.pp').textContent=done?`${done} of ${li.length} done${done===li.length?' ✓':''}`:`${li.length} labs`;if(done&&done<li.length){p.open=true;going++}});
if(going)$('pathsN').textContent=`${going} in progress`;
if(location.hash==='#paths')$('paths').open=true;

// ---- the home page's checks (fixed inputs where it matters; never marked bad for empty storage) ----
function checks(){const rows=[],c=(n,g,ok)=>rows.push(`<tr><td>${n}</td><td>${g}</td><td class="${ok?'ok':'bad'}">${ok?'ok':'check this'}</td></tr>`);
  c('Place resolved',`${esc(P.n)} (${P.lat.toFixed(2)}°, ${P.lon.toFixed(2)}°), ${P.from==='saved'?'saved in My Space':P.from==='zone'?'from the phone’s time zone':'Delhi by default'}`,!!P.n&&isFinite(P.lat)&&isFinite(P.lon)&&Math.abs(P.lat)<=90);
  c('Top sights: at most 3, each at least 10° up',TOP.length?TOP.map(i=>`${esc(i.name)} ${Math.round(i.alt)}°`).join(', '):'none well placed tonight',TOP.length<=3&&TOP.every(i=>i.alt>=10));
  c('Moon phase in range',`${MPCT}% lit, ${Math.round(MPH.el)}° from the Sun`,MPH.k>=0&&MPH.k<=1&&MPH.el>=0&&MPH.el<360);
  const dl=buildList(28.61,77.21,nightOf(28.61,77.21,2026,12,2),{},[]).map(i=>i.id);
  c('Same list as Tonight’s Sky: Delhi, 2 Dec 2026','Saturn and Polaris listed, Mercury left out',dl.includes('saturn')&&dl.includes('polaris')&&!dl.includes('mercury'));
  const fm=moonPhase(jdOf(Date.UTC(2026,11,24,1,28))),nm=moonPhase(jdOf(Date.UTC(2026,11,9,0,52)));
  c('Moon phase, known dates','full Moon 24 Dec 2026: '+Math.round(fm.k*100)+'% · new Moon 9 Dec 2026: '+Math.round(nm.k*100)+'%',fm.k>0.97&&nm.k<0.03);
  const E=ringState(()=>null),ev=Object.values(E);
  c('Daily ring with nothing saved',ev.map(r=>esc(r.s)).join(' · '),ev.length===5&&ev.every(r=>r.f===0&&!r.done)&&document.querySelectorAll('#ring .rc').length===5);
  const t=ymd(new Date()),sr=RING.riddle(JSON.stringify({v:1,days:{[t]:3,[addDay(t,-1)]:2}}),t),sp=RING.pass('{"v":1,"stamps":{"moon-full":{"d":"2026-12-24","note":""},"jupiter":{"d":"2026-12-30"}}}'),sb=RING.cosmic('{"v":1,"seen":[1,"<b>"]}',t);
  c('Daily ring reads a sample record',`riddle: ${esc(sr.s)}, run ${sr.c} · passport: ${esc(sp.s)} · bad cosmic record: ${esc(sb.s)}`,sr.done&&sr.c==='2'&&sp.c==='2'&&!sb.done);
  const hrefs=new Set(labs.map(a=>a.getAttribute('href'))),want=+$('labs').dataset.n;
  c('Every lab card still linked',`${hrefs.size} of ${want} labs in ${grps.length} groups`,hrefs.size===want&&labs.length===want);
  c('Start here',`${document.querySelectorAll('.st-row .st').length} favourites`,document.querySelectorAll('.st-row .st').length===6);
  const nx=$('hxNext');c('Next in the sky',nx.hidden?'nothing listed':`${esc(nx.querySelector('b').textContent)}, ${esc(nx.querySelector('span').textContent)}`,nx.hidden||+nx.dataset.t>NOW-864e5);
  const W=document.documentElement.clientWidth,sw=document.documentElement.scrollWidth;c('No sideways scroll',`page ${sw} px wide in a ${W} px window`,sw<=W+1);
  document.querySelector('#homechk tbody').innerHTML=rows.join('')}
const runChecks=()=>setTimeout(checks,300);
if(document.readyState==='complete')runChecks();else addEventListener('load',runChecks);
window.__home={RING,ringState,buildList,P,TOP,MPH,cloudWord};
})();
