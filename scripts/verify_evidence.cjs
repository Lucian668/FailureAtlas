#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),{webcrypto}=require('node:crypto'),P=require('../website/studio/projects.js');
async function main(){
 const args=process.argv.slice(2),path=args.shift();
 if(!path||args.some(x=>x!=='--summary'&&!/^--expected-sha256=[0-9a-f]{64}$/.test(x))||new Set(args.map(x=>x.split('=')[0])).size!==args.length)throw Error('Usage: node scripts/verify_evidence.cjs PACKAGE.json [--summary] [--expected-sha256=HEX]');
 if(fs.statSync(path).size>16000000)throw Error('Evidence package too large');
 const report=await P.verifyPackage(JSON.parse(fs.readFileSync(path,'utf8')),webcrypto);
 const expected=args.find(x=>x.startsWith('--expected-sha256='));
 if(expected&&report.sha256!==expected.split('=')[1])throw Error('Trusted digest does not match package');
 if(args.includes('--summary'))process.stdout.write(P.packageSummary(report));
 else console.log(JSON.stringify({status:'verified',project:report.project.name,sha256:report.sha256,artifacts:report.manifest.length,manifest:report.manifest,scope:'Digest, schema, references and supported deterministic report checks; no recorded source executed or scientific claim independently verified.'},null,2));
}
main().catch(e=>{console.error('Verification failed: '+e.message);process.exitCode=1;});
