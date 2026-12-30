import fs from 'node:fs';import vm from 'node:vm';
const root=process.argv[2];
const html=fs.readFileSync(root+'/docs/sky-music.html','utf8');
const scr=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).find(c=>c.includes('const SM='));
const c={Intl,Math,Date,console};vm.createContext(c);vm.runInContext(scr+';globalThis.SM=SM',c);const SM=c.SM;
const sky=JSON.parse(fs.readFileSync(root+'/data/sky.json','utf8'));
let bad=0;for(const [n,e,v,p] of SM.checks(sky)){console.log(p?'ok ':'BAD',n,'|',v);if(!p)bad++}
for(const [nm,lat,lon] of [['Delhi',28.61,77.21],['Sydney',-33.87,151.21],['Leh',34.15,77.58],['Tromso',69.6,18.9],['Equator',0,0]]){
  const sc=SM.scene(Date.now(),lat,lon,sky);const stars=sc.play.filter(x=>x.k==='star');
  for(const st of ['ew','clock','zen']){const rg=SM.range(sc.play,st);const ks=sc.play.map(it=>SM.keyOf(SM.raw(it,st),rg));if(!ks.every(k=>k>=0&&k<1)){console.log('BAD key',nm,st);bad++}
   // simulate one full sweep in 60 fps steps: each item exactly once
   const cnt=new Array(ks.length).fill(0);let ph=0;for(let f=0;f<60*40;f++){const s1=ph+1/(60*40);for(const i of SM.crossed(ks,ph,s1))cnt[i]++;ph=s1%1}
   if(!cnt.every(x=>x===1)){console.log('BAD sweep once',nm,st,cnt.filter(x=>x!==1).length);bad++}}
  console.log(nm,'stars',stars.length,'planets',sc.play.filter(x=>x.k==='planet').map(x=>x.n).join(','),'moon',sc.moon.alt.toFixed(0),sc.moon.k.toFixed(2));
}
const sirius=sky.s[+Object.entries(sky.n).find(([i,n])=>n==='Sirius')[0]];console.log('Sirius',sirius,SM.noteOf(sirius[3],'bhupali'),SM.loud(sirius[2]));
const be=sky.s[+Object.entries(sky.n).find(([i,n])=>n==='Betelgeuse')[0]];console.log('Betelgeuse',SM.noteOf(be[3],'hindol'));
console.log('midnight',new Date(SM.midnightOf(Date.UTC(2026,11,30,15,0),'Asia/Kolkata')).toISOString());
console.log(bad?`FAIL ${bad}`:'ALL OK');process.exit(bad?1:0);
