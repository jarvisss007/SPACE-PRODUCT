import fs from 'node:fs';import vm from 'node:vm';
const root=process.argv[2];const html=fs.readFileSync(root+'/docs/sky-music.html','utf8');
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).filter(c=>c.includes('const SM=')||c.includes("gpStartPlace(CITIES"));
const els={};const noop=()=>{};
const param=()=>({value:0,setValueAtTime:noop,exponentialRampToValueAtTime:noop,setTargetAtTime:noop,cancelScheduledValues:noop,linearRampToValueAtTime:noop});
const ctx2d=new Proxy({},{get:(t,k)=>k in t?t[k]:(k==='createRadialGradient'||k==='createLinearGradient')?()=>({addColorStop:noop}):noop,set:(t,k,v)=>{t[k]=v;return true}});
function el(id){return els[id]||(els[id]={id,value:id==='vol'?'35':id==='tempo'?'3':id==='city'||id==='when'?'0':id==='scale'?'maj':'',hidden:false,textContent:'',innerHTML:'',attrs:{value:id==='vol'?'35':''},L:{},
 setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]},addEventListener(e,f){(this.L[e]=this.L[e]||[]).push(f)},dispatchEvent(e){for(const f of this.L[e.type]||[])f(e)},
 click(){return Promise.all((this.L.click||[]).map(f=>f()))},getContext:()=>ctx2d,width:800,height:800,disabled:false})}
const T0=Date.now();let rafN=0;const errs=[];
const node=()=>({connect:noop,disconnect:noop,start:noop,stop:noop,gain:param(),frequency:param(),pan:param(),delayTime:param(),threshold:param(),ratio:param(),type:'',onended:null});
class FakeAC{get currentTime(){return (Date.now()-T0)/1000*20}constructor(){this.state='suspended';this.destination=node()}resume(){this.state='running';return Promise.resolve()}suspend(){this.state='suspended';return Promise.resolve()}
 createGain(){return node()}createOscillator(){return node()}createStereoPanner(){return node()}createDelay(){return node()}createBiquadFilter(){return node()}createDynamicsCompressor(){return node()}createMediaStreamDestination(){return {...node(),stream:{}}}}
const sky=JSON.parse(fs.readFileSync(root+'/data/sky.json','utf8'));
const store={};
const c={console,Intl,Math,Date,JSON,Promise,Map,Set,Object,Array,String,Number,setTimeout,clearTimeout,setInterval,clearInterval,
 document:{getElementById:el,createElement:()=>el('_c'+Math.random()),querySelector:s=>s.includes(':checked')?{value:'ew'}:s.includes('tbody')?el('tbody'):null,querySelectorAll:()=>[],addEventListener:noop,documentElement:{scrollWidth:375,clientWidth:375},hidden:false},
 localStorage:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v}},matchMedia:()=>({matches:false}),performance:{now:()=>Date.now()},
 requestAnimationFrame:f=>{if(rafN++<400)setTimeout(()=>{try{f()}catch(e){errs.push(e)}},1);return rafN},
 fetch:()=>Promise.resolve({ok:true,json:()=>Promise.resolve(sky)}),addEventListener:noop,Event:class{constructor(t){this.type=t}},AudioContext:FakeAC,MediaRecorder:undefined,URL};
c.window=c;vm.createContext(c);
try{for(const s of scripts)vm.runInContext(s,c)}catch(e){console.log('THROW',e);process.exit(1)}
setTimeout(async()=>{
  console.log('facts:',els.facts.innerHTML);console.log('solo options:',(els.solo.innerHTML.match(/<option/g)||[]).length);
  const tb=els.tbody.innerHTML;console.log('rows',(tb.match(/<tr>/g)||[]).length,'bad',(tb.match(/class="bad"/g)||[]).length);
  if(tb.includes('class="bad"'))console.log(tb);
  await els.bPlay.click();
  // advance fake audio time
  let t=0;const iv=setInterval(()=>{t+=0.1},5);
  setTimeout(()=>{clearInterval(iv);console.log('now:',el("now").innerHTML);console.log('errs',errs.map(String));console.log('store',store);console.log('aria',el("sky").attrs['aria-label']);process.exit(errs.length?1:0)},600);
},300);
