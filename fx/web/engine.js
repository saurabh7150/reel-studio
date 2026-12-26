import * as K from './kit.js';
const $=i=>document.getElementById(i),reg={};
export function def(id,meta,make){if(reg[id])throw Error('twice: '+id);reg[id]={id,...meta,make}}
let o={},clip=null,live=[],cache=new Map(),mods=[];
const load=u=>cache.get(u)||(cache.set(u,new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=u})),cache.get(u));
const pad=n=>String(n).padStart(5,'0');
window.FX={reg,async init(q){o=q;clip=o.clip;const bad=[];
 for(const m of o.modules)await import(m);
 // media for tiles: the caller's pictures, or stills from the clip itself, or plain gradients
 const auto=clip?Array.from({length:9},(_,i)=>`/work/f/${pad(1+Math.floor((clip.n-1)*((i*5)%9)/8))}.jpg`):[];
 for(const e of o.effects){const R=reg[e.fx];if(!R)throw Error('no effect called '+e.fx);const opts={...R.opts,...(e.opts||{})};
  const used=Object.keys(R.opts||{}).filter(k=>!(k in(e.opts||{}))&&/text|to|from|title|items|label|name|handle|price|lines|rows|sub|num/.test(k)&&R.opts[k]!=='');if(used.length)bad.push(e.fx+': '+used.join(', '));
  const mk=(p,z)=>{const d=document.createElement('div');d.className='L';d.style.zIndex=z||0;p.appendChild(d);return d};
  const imgs=o.images?.[e.images]||[];const src=imgs.length?imgs:auto;
  const c={W:1080,H:1920,o:opts,D:e.end-e.start,under:mk($('under')),behind:mk($('behind')),front:mk($('front')),r:K.rng(e.seed||11),hasPerson:!!clip?.person,hasClip:!!clip,words:e.words||[],own:imgs.length>0,
   img:i=>src.length?src[i%src.length]:null,
   pic(p,i,css=''){const u=this.img(i),h=(i*47)%360;return K.el(p,`background:${u?`url(${u}) center 22%/cover`:`linear-gradient(${120+i*31}deg,hsl(${h} 62% 58%),hsl(${(h+50)%360} 58% 32%))`};${css}`)},
   // scene(css): paint a full background behind the person. y(h): a safe top for a card of height h
   scene(css){return K.el(this.behind,'position:absolute;inset:-4px;'+css)},
   y(h,min=0){const f=this.fbox;return clip&&f.real?Math.max(min,f.chin+45,Math.min(f.chin+130,1600-h)):(1920-h)/2-30},
   fade(t,a=.22,b=.2){return K.clamp(t/a)*(1-K.clamp((t-this.D+b)/b))},
   // move the cut-out person: x,y in pixels, scale from the bottom centre
   person(p={}){const k=p.sx??p.s??1;if(k<.93)this.V.perMask='linear-gradient(90deg,transparent,#000 3%,#000 97%,transparent)';this.V.perT=`translate(${540+(p.x||0)}px,${1920+(p.y||0)}px) rotate(${p.r||0}deg) scale(${p.sx??p.s??1},${p.sy??p.s??1}) translate(-540px,-1920px)`},
   // put the whole shot inside a rounded window
   window(x,y,w,h,r=40,zoom=1){this.V.win={x,y,w,h,r,zoom}}};
  c.fbox=c0(clip,e.start+(e.end-e.start)/2);c.face=c.fbox;
  const fn=R.make(c)||(()=>{});live.push({...e,c,fn,R})}
 await document.fonts.ready;
 // pull in every font in use, then lay out again
 const fams=new Set();document.querySelectorAll('.L *').forEach(n=>{const s=getComputedStyle(n);fams.add(s.fontStyle+' '+s.fontWeight+' 40px '+s.fontFamily)});await Promise.all([...fams].map(f=>document.fonts.load(f,'Aक').catch(()=>{})));
 for(const l of live){l.c.behind.innerHTML='';l.c.under.innerHTML='';l.c.front.innerHTML='';l.c.r=K.rng(l.seed||11);l.fn=l.R.make(l.c)||(()=>{})}
 await Promise.all([...document.querySelectorAll('.L *')].map(n=>{const m=(n.style.backgroundImage||'').match(/url\("?([^")]+)/);return m&&!m[1].startsWith('data')?load(m[1]):0}));
 return{defaults:bad}},
 async draw(t){const i=clip?(o.loop?Math.floor(t*clip.fps+1e-4)%clip.n:K.clamp(Math.floor(t*clip.fps+1e-4),0,clip.n-1)):0;const V={s:1,x:0,y:0,r:0,blur:0,filter:'',bgFilter:'',perFilter:'',perMask:'',perClip:'',bgT:'',bgHide:0,perHide:0,ox:540,oy:960,perT:'',freeze:null,paint:null,over:''};
  let fi=i;const act=live.filter(l=>t>=l.start-1e-6&&t<l.end-1e-6);
  for(const l of live){const on=act.includes(l);l.c.front.style.display=l.c.behind.style.display=l.c.under.style.display=on?'':'none';if(on&&!l.R.hold&&!l.hold){const w=1-K.clamp((t-l.end+.17)/.17);for(const n of[l.c.front,l.c.behind,l.c.under])n.style.opacity=w}}
  for(const l of act){if(l.R.freeze)fi=K.clamp(Math.floor((l.start+l.R.freeze(l.c,t-l.start))*clip?.fps||0),0,(clip?.n||1)-1)}
  const im=clip?await load(`/work/f/${pad(fi+1)}.jpg`):null,ma=clip?.person?await load(`/work/m/${pad(fi+1)}.png`):null;
  if(cache.size>60)for(const k of [...cache.keys()].slice(0,20))if(k.startsWith('/work/f')||k.startsWith('/work/m'))cache.delete(k);
  const g=$('bgc').getContext('2d'),q=$('per').getContext('2d');g.clearRect(0,0,1080,1920);q.clearRect(0,0,1080,1920);
  if(im){g.drawImage(im,0,0,1080,1920)}
  if(ma){q.globalCompositeOperation='source-over';q.drawImage(im,0,0,1080,1920);q.globalCompositeOperation='destination-in';q.drawImage(ma,0,0,1080,1920);q.globalCompositeOperation='source-over'}
  const ctx={im,ma,g,q,V,clip,plate:(ma&&await load('/work/plate.jpg'))||im};$('over').innerHTML='';$('over').style.cssText='';
  for(const l of act){l.c.face=c0(clip,(fi+.5)/(clip?.fps||30));l.c.V=V;l.c.ctx=ctx;const lt=t-l.start;await l.fn(lt,K.clamp(lt/l.c.D),l.c)}
  const cam=$('cam');cam.style.transformOrigin=`${V.ox}px ${V.oy}px`;cam.style.transform=V.s===1&&!V.x&&!V.y&&!V.r?'none':`translate(${V.x}px,${V.y}px) rotate(${V.r}deg) scale(${V.s})`;
  cam.style.clipPath='none';if(V.win){const w=V.win,s=Math.max(w.w/1080,w.h/1920)*w.zoom,lw=w.w/s,lh=w.h/s,f=c0(clip,(fi+.5)/(clip?.fps||30)),lx=K.clamp(f.cx-lw/2,0,1080-lw),ly=K.clamp(f.cy+f.h*.12-lh/2,0,1920-lh);cam.style.transformOrigin='0 0';cam.style.transform=`translate(${w.x-lx*s}px,${w.y-ly*s}px) scale(${s})`;cam.style.clipPath=`inset(${ly}px ${1080-lx-lw}px ${1920-ly-lh}px ${lx}px round ${w.r/s}px)`}
  cam.style.filter=(V.filter+(V.blur?` blur(${V.blur}px)`:''))||'none';$('bgc').style.filter=V.bgFilter||'none';$('per').style.filter=V.perFilter||'none';$('per').style.transform=V.perT||'none';$('per').style.maskImage=V.perMask||'none';$('per').style.clipPath=V.perClip||'none';$('bgc').style.transform=V.bgT||'none';
  $('bgc').style.opacity=1-V.bgHide;$('per').style.opacity=1-V.perHide;return act.length}};
function c0(clip,t){const b=clip?.faces?.[K.clamp(Math.floor(t*clip.fps),0,clip.n-1)];const f=b?{x:b[0],y:b[1],w:b[2],h:b[3]}:{x:360,y:420,w:360,h:460};f.cx=f.x+f.w/2;f.cy=f.y+f.h/2;f.top=Math.max(0,f.y-f.h*.36);f.chin=f.y+f.h;f.real=!!b;return f}
window.ready=true;
def('gallery-label',{cat:'zz',hidden:true,desc:'',hold:true,opts:{text:'',cat:''}},c=>{const d=K.el(c.front,`position:absolute;left:0;right:0;bottom:0;height:120px;background:#0c0d11;color:#fff;font:700 48px/120px Inter;padding:0 44px;display:flex;justify-content:space-between`,`<span>${c.o.text}</span><span style="opacity:.55;font-weight:500">${c.o.cat}</span>`);return()=>{}});
