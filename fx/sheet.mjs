#!/usr/bin/env node
// node sheet.mjs workdir|- out.jpg id[@seconds],id... [words.json] : one still per effect, to check by eye ("-" = no footage)
import fs from 'fs';import os from 'os';import path from 'path';import {execFileSync} from 'child_process';import {fileURLToPath} from 'url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[work,out,ids,wordsFile]=process.argv.slice(2);
if(!ids){console.log('node sheet.mjs workdir|- out.jpg id[@seconds],id... [words.json]');process.exit(1)}
const D=3,list=ids.split(',').map(x=>x.split('@')),tmp=fs.mkdtempSync(path.join(os.tmpdir(),'sheet-'));
const words=wordsFile?JSON.parse(fs.readFileSync(wordsFile)):[];
const plan={...(work==='-'?{}:{work:path.resolve(work)}),duration:list.length*D,effects:list.map((x,i)=>({fx:x[0],start:i*D,end:i*D+D,words}))};
fs.writeFileSync(path.join(tmp,'plan.json'),JSON.stringify(plan));
const times=list.map((x,i)=>(i*D+(+x[1]||1.9)).toFixed(2));
execFileSync('node',[path.join(HERE,'render.mjs'),path.join(tmp,'plan.json'),tmp,'--still',times.join(','),'--scale','.35'],{stdio:['ignore','inherit','inherit']});
const col=Math.min(8,list.length),place=times.map((_,i)=>`${(i%col)*384}_${(i/col|0)*680}`).join('|');
execFileSync('ffmpeg',['-v','error','-y',...times.flatMap(t=>['-i',path.join(tmp,`t${t}.jpg`)]),'-filter_complex',times.length>1?times.map((_,i)=>`[${i}]`).join('')+`xstack=inputs=${times.length}:layout=${place}:fill=white`:'null',out]);
fs.rmSync(tmp,{recursive:true,force:true});console.log(out);
