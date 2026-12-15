#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createHash,webcrypto}=require('node:crypto');
const N=require('../website/studio/notebook-model.js'),P=require('../website/studio/projects.js');
const hash=b=>createHash('sha256').update(b).digest('hex');
function read(file,max){if(fs.statSync(file).size>max)throw Error('Input exceeds size limit: '+path.basename(file));const bytes=fs.readFileSync(file);return {bytes,data:JSON.parse(bytes.toString('utf8'))};}
async function accept(baseFile,candidateFile,reviewFile,out){
 if(fs.existsSync(out))throw Error('Output directory already exists; choose a new path');
 const files=[baseFile,candidateFile],records=files.map(f=>read(f,6000000)),runs=records.map(r=>N.validateRun(r.data)),review=read(reviewFile,200000).data;
 if(review?.schema!=='fa-historical-acceptance-review-1'||review.protocol?.timing!=='retrospective'||review.decision?.protocolId!=='protocol'||!Array.isArray(review.expected)||review.expected.length>24)throw Error('Invalid retrospective review configuration');
 const date=review.exportedAt,comparison=N.compareRuns(...runs);
 for(const e of review.expected){
  if(typeof e.cellId!=='string'||typeof e.key!=='string'||!Number.isFinite(e.delta)||!Number.isFinite(e.tolerance)||e.tolerance<0)throw Error('Invalid expected numeric difference');
  const pair=comparison.rows.find(r=>r.id===e.cellId)?.numericPairs?.find(p=>p.key===e.key);
  if(!pair||Math.abs(pair.delta-e.delta)>e.tolerance)throw Error('Expected difference not reproduced: '+e.cellId+'/'+e.key);
 }
 const source={schema:'fa-historical-source-manifest-1',inputs:records.map((r,i)=>({id:i?'candidate':'baseline',filename:path.basename(files[i]),sha256:hash(r.bytes)})),scope:'Original historical run export bytes; no source execution or independent empirical replication.'};
 let state=P.create(P.empty(),'historical-review',review.projectName,date);
 for(const [id,kind,name,data] of [['baseline','notebook-run',runs[0].plan.title,runs[0]],['candidate','notebook-run',runs[1].plan.title,runs[1]],['comparison','model','Recorded run comparison',comparison],['source-manifest','model','Original export provenance',source],['protocol','protocol','Retrospective review protocol',review.protocol],['decision','decision','Research decision',review.decision]])state=P.add(state,state.active,{id,kind,name,date,data});
 const pkg=await P.evidencePackage(state.projects[0],date,webcrypto);
 assert.deepEqual(await P.verifyPackage(pkg,webcrypto),pkg);
 const existing=P.create(P.empty(),'existing','Existing project',date),before=P.canonical(existing),restored=await P.importPackage(existing,pkg,'imported',webcrypto);
 assert.equal(P.canonical(existing),before);assert.deepEqual(restored.projects[0],existing.projects[0]);assert.deepEqual(restored.projects[1].items,pkg.project.items);
 const storage={raw:null,getItem(){return this.raw},setItem(_,v){this.raw=v}};P.save(storage,restored);assert.deepEqual(P.load(storage),restored);
 const bad=structuredClone(pkg);bad.project.name+=' changed';await assert.rejects(P.verifyPackage(bad,webcrypto),/digest mismatch/);
 assert.throws(()=>P.remove(restored,'imported','protocol'),/referenced/);
 const result={schema:'fa-historical-acceptance-1',packageSha256:pkg.sha256,artifacts:pkg.manifest.length,expectedDifferences:review.expected.length,checks:['run-schema','recorded-comparison','package-digest','additive-import','storage-roundtrip','tamper-rejection','protocol-reference-protection'],scope:'Historical recorded data only; no execution, model training, independent empirical replication or automatic scientific judgment.'};
 // Write only after all checks pass. A new directory avoids overwriting prior evidence.
 fs.mkdirSync(out,{recursive:false});for(const [name,data] of [['evidence.json',pkg],['comparison.json',comparison],['acceptance.json',result]])fs.writeFileSync(path.join(out,name),JSON.stringify(data,null,2)+'\n',{flag:'wx'});
 fs.writeFileSync(path.join(out,'research-summary.md'),P.packageSummary(pkg),{flag:'wx'});return result;
}
if(require.main===module){const args=process.argv.slice(2);if(args.length!==4){console.error('Usage: node scripts/accept_historical_runs.cjs BASE.json CANDIDATE.json REVIEW.json NEW_OUTPUT_DIR');process.exitCode=1;}else accept(...args).then(r=>console.log(JSON.stringify(r,null,2))).catch(e=>{console.error('Acceptance failed: '+e.message);process.exitCode=1;});}
module.exports={accept};
