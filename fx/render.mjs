#!/usr/bin/env node
// node render.mjs plan.json out.mp4|stillsdir/ [--still 1.2,3.4] [--scale 1] [--jobs 4]
import {chromium} from 'playwright-core';import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';import {spawn,execFileSync} from 'child_process';import {fileURLToPath} from 'url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),A=process.argv.slice(2),flag=(n,d)=>{const i=A.indexOf('--'+n);return i<0?d:A[i+1]};
const plan=JSON.parse(fs.readFileSync(A[0])),out=A[1],work=plan.work?path.resolve(path.dirname(A[0]),plan.work):null,clip=work?JSON.parse(fs.readFileSync(work+'/clip.json')):null;
const scale=+flag('scale',1),jobs=+flag('jobs',Math.min(4,os.cpus().length)),fps=plan.fps||clip?.fps||30,still=flag('still',null);
const total=plan.duration||(clip?clip.n/fps:Math.max(...plan.effects.map(e=>e.end)));
const allWords=typeof plan.words==='string'?JSON.parse(fs.readFileSync(path.resolve(path.dirname(A[0]),plan.words))):plan.words||[];
for(const e of plan.effects){e.start??=0;e.end??=total;if(e.end<=e.start)throw Error(`${e.fx}: end must be after start`);e.words??=allWords.filter(w=>w.e>e.start&&w.s<e.end).map(w=>({...w,s:+(w.s-e.start).toFixed(3),e:+(w.e-e.start).toFixed(3)}))}
// fonts
const fdir=HERE+'/node_modules/@fontsource',fams={};let css='';
for(const f of fs.readdirSync(fdir)){const name=JSON.parse(fs.readFileSync(`${fdir}/${f}/package.json`)).name.split('/')[1];
 const nice={'bebas-neue':'Bebas Neue','dm-serif-display':'DM Serif Display','press-start-2p':'Press Start 2P','vt323':'VT323','jetbrains-mono':'JetBrains Mono'}[name]||name.split('-').map(s=>s[0].toUpperCase()+s.slice(1)).join(' ');
 for(const x of fs.readdirSync(`${fdir}/${f}/files`)){const m=x.match(new RegExp(`^${name}-(latin|latin-ext|devanagari)-(\\d+)-(normal|italic)\\.woff2$`));if(!m)continue;
  const ur=m[1]==='devanagari'?'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+25CC,U+A830-A839,U+A8E0-A8FF':m[1]==='latin-ext'?'U+0100-02BA,U+20A0-20C0,U+1E00-1E9F':'U+0000-00FF,U+2000-206F,U+2122,U+2191,U+2193,U+2212';
  css+=`@font-face{font-family:'${nice}';font-weight:${m[2]};font-style:${m[3]};src:url(/f/${f}/files/${x});unicode-range:${ur}}\n`}}
// heavy Hindi letters for the display fonts, whatever weight the style asks for
for(const[n,f,w]of[['HFat','baloo-2',800],['HBold','mukta',800]])css+=`@font-face{font-family:'${n}';font-weight:1 1000;src:url(/f/${f}/files/${f}-devanagari-${w}-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+20A8,U+25CC,U+A8E0-A8FF}\n`;
const T={'.js':'text/javascript','.html':'text/html','.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.woff2':'font/woff2','.css':'text/css','.webp':'image/webp','.svg':'image/svg+xml'};
const images={},own=[];plan.effects.forEach(e=>{if(e.images){const d=path.resolve(path.dirname(A[0]),e.images);const L=(fs.statSync(d).isDirectory()?fs.readdirSync(d).sort().map(x=>d+'/'+x):[d]).filter(x=>/\.(jpe?g|png|webp)$/i.test(x));images[e.images]=L.map(x=>'/img/'+(own.push(x)-1))}});
const NEED=new Set('ascii-me ascii-letters backdrop-swap cutout-collage cutout-move doodle-halo drop-in echo-trail engraving eye-dropper film-burn frame-break look-picker make-of pixel-me presenter-split punch-zoom pull-back riso-print scene-mint scene-notes scrapbook select-drag sound-desk swipe-looks timeline-split two-phones trial-versions vertigo xray-cutout xray-layers paper-window'.split(' '));
for(const e of plan.effects)if(!clip&&NEED.has(e.fx)&&!e.images)console.error(`NEEDS A CLIP: ${e.fx} works on filmed footage; without it the frame is mostly empty`);
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);if(u==='/fonts.css'){r.setHeader('content-type','text/css');return r.end(css)}
 const f=u.startsWith('/work/')?work+u.slice(5):u.startsWith('/f/')?fdir+u.slice(2):u.startsWith('/img/')?own[+u.slice(5)]:u.startsWith('/three-addons/')?HERE+'/node_modules/three/examples/jsm'+u.slice(13):u.startsWith('/three/')?HERE+'/node_modules/three/build'+u.slice(6):HERE+'/web'+u;
 if(!f||u.includes('..')){r.statusCode=404;return r.end()}fs.readFile(f,(e,b)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',T[path.extname(f).toLowerCase()]||'application/octet-stream');r.setHeader('cache-control','max-age=999');r.end(b)})});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));const base=`http://127.0.0.1:${srv.address().port}`;
const modules=fs.readdirSync(HERE+'/web/fx').filter(x=>x.endsWith('.js')).sort().map(x=>'/fx/'+x);
const br=await chromium.launch({executablePath:process.env.CHROME||['/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'].find(fs.existsSync),args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--force-color-profile=srgb','--disable-lcd-text']});
let warned=false;
async function page(){const c=await br.newContext({viewport:{width:1080,height:1920},deviceScaleFactor:scale}),p=await c.newPage();p.on('pageerror',e=>console.error('PAGE',e.message));p.on('console',m=>m.type()==='error'&&!/404/.test(m.text())&&console.error('PAGE',m.text()));
 await p.goto(base+'/stage.html');await p.waitForFunction('window.ready');const r=await p.evaluate(o=>FX.init(o),{clip,effects:plan.effects,modules,images,loop:A.includes('--loop')});if(!warned){warned=true;if(r.defaults.length)console.error('SAMPLE TEXT STILL IN USE (replace before publishing): '+r.defaults.join(' ; '))}return p}
const shot=async(p,t,o)=>{await p.evaluate(t=>FX.draw(t),t);return p.screenshot({clip:{x:0,y:0,width:1080,height:1920},...o})};
if(still){fs.mkdirSync(out,{recursive:true});const p=await page();for(const s of still.split(',')){await shot(p,+s,{path:path.join(out,`t${(+s).toFixed(2)}.jpg`),type:'jpeg',quality:92})}}
else{const n=Math.round(total*fps),q=[...Array(n).keys()],buf=new Map();let next=0,done=0,wake=()=>{};
 const src=plan.audio?path.resolve(path.dirname(A[0]),plan.audio):clip?.src,has=src&&fs.existsSync(src)&&execFileSync('ffprobe',['-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src]).toString().trim();
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',String(fps),'-i','-',...(has?[...(plan.audio?[]:['-ss',String(clip.start||0)]),'-i',src,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-t',String(n/fps)]:[]),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset',flag('preset','medium'),'-crf',flag('crf','17'),'-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
 ff.stdin.on('error',()=>{});const end=new Promise((r,j)=>ff.on('close',c=>c?j(Error('ffmpeg '+c)):r()));
 const flush=async()=>{while(buf.has(next)){const b=buf.get(next);buf.delete(next);next++;if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r))}};let fl=Promise.resolve();
 await Promise.all(Array.from({length:jobs},async()=>{const p=await page();while(q.length){const i=q.shift();while(i-next>90)await new Promise(r=>setTimeout(r,30));buf.set(i,await shot(p,i/fps,{type:'jpeg',quality:96}));fl=fl.then(flush);if(++done%60===0)process.stderr.write(`\r${done}/${n}`)}}));
 await fl;ff.stdin.end();await end;process.stderr.write(`\r${n} frames -> ${out}\n`)}
await br.close();srv.close();process.exit(0);
