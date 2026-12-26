#!/usr/bin/env node
// node catalog.mjs            -> list every effect with its options
// node catalog.mjs word       -> only those that match
// node catalog.mjs --md       -> markdown table
import fs from 'fs';import path from 'path';import {fileURLToPath,pathToFileURL} from 'url';
const H=path.dirname(fileURLToPath(import.meta.url)),reg=[];globalThis.window={};globalThis.document={getElementById:()=>({})};
const src=fs.readFileSync(H+'/web/engine.js','utf8');fs.mkdirSync(H+'/.tmp/fx',{recursive:true});fs.writeFileSync(H+'/.tmp/package.json','{"type":"module"}');
fs.writeFileSync(H+'/.tmp/engine.js','export const reg=[];export const def=(id,m)=>reg.push({id,...m});');for(const f of['kit.js','land.js'])fs.copyFileSync(H+'/web/'+f,H+'/.tmp/'+f);
for(const f of fs.readdirSync(H+'/web/fx')){fs.copyFileSync(H+'/web/fx/'+f,H+'/.tmp/fx/'+f);await import(pathToFileURL(H+'/.tmp/fx/'+f).href)}
const {reg:R}=await import(pathToFileURL(H+'/.tmp/engine.js').href);fs.rmSync(H+'/.tmp',{recursive:true});
const a=process.argv[2];const L=R.sort((x,y)=>x.cat.localeCompare(y.cat)||x.id.localeCompare(y.id));
if(a==='--json')console.log(JSON.stringify(L));
else if(a==='--md'){let c='';for(const e of L){if(e.cat!==c){c=e.cat;console.log(`\n### ${c[0].toUpperCase()+c.slice(1)}\n\n| Effect | Say this | What it does | Options |\n|---|---|---|---|`)}console.log(`| \`${e.id}\` | ${e.cue} | ${e.desc} | ${Object.keys(e.opts||{}).map(k=>'`'+k+'`').join(' ')} |`)}}
else for(const e of L)if(!a||JSON.stringify(e).toLowerCase().includes(a.toLowerCase()))console.log(`${e.id.padEnd(20)} [${e.cat}] ${e.desc}\n${''.padEnd(20)} ${Object.entries(e.opts||{}).map(([k,v])=>`${k}=${JSON.stringify(v)}`).join('  ')}`);
