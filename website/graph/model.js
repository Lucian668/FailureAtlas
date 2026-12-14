'use strict';
const FailureGraph = (() => {
  const kinds = new Set(['experiment','mechanism','scope']);
  const domains = new Set(['numerical','optimization','statistics','dynamics','machine-learning','graph-theory','linear-algebra']);
  const evidence = new Set(['exact','sampled','bounded']);
  const bilingual = x => x && ['en','zh'].every(k => typeof x[k]==='string' && x[k].trim());
  function validate(g) {
    if(g?.schema_version!=='1.0.0'||typeof g.revision!=='string'||!g.revision.trim()||typeof g.source_revision!=='string'||! /^[0-9a-f]{40}$/.test(g.source_revision)||!Array.isArray(g.nodes)||!Array.isArray(g.edges)) throw Error('Invalid graph schema');
    const by = new Map(), degree = new Map(), seen = new Set();
    for(const n of g.nodes) {
      if(!n||typeof n.id!=='string'||!/^[A-Z0-9]+(?:-[A-Z0-9]+)+$/.test(n.id)||by.has(n.id)||!kinds.has(n.kind)||!bilingual(n.title)||!bilingual(n.description)) throw Error('Invalid or duplicate node');
      if(n.kind==='experiment'&&(!/^FA-[A-Z]+-\d{4}$/.test(n.id)||!domains.has(n.domain)||!evidence.has(n.evidence)||typeof n.href!=='string'||!/^\.\.\/(?:index\.html\?experiment=FA-[A-Z]+-\d{4}#lab|labs\/(?:(?:ml|counterexamples|compare)\/)?#FA-[A-Z]+-\d{4})$/.test(n.href)||!n.href.includes(n.id)||typeof n.source!=='string'||! /^(failureatlas|website)\/[\w/.-]+$/.test(n.source)||n.source.includes('..'))) throw Error('Invalid experiment metadata');
      by.set(n.id,n);degree.set(n.id,0);
    }
    for(const e of g.edges){
      if(!e)throw Error('Invalid edge');
      const s=by.get(e.source),t=by.get(e.target),key=e.source+'|'+e.target;
      if(!s||!t||s.kind!=='experiment'||t.kind==='experiment'||e.relation!==(t.kind==='scope'?'limited_by':'illustrates')||seen.has(key)||!bilingual(e.rationale)||e.evidence_source!==s.source)throw Error('Invalid or duplicate edge');
      seen.add(key);degree.set(s.id,degree.get(s.id)+1);degree.set(t.id,degree.get(t.id)+1);
    }
    if(!by.size||[...degree.values()].some(d=>d===0))throw Error('Empty or isolated graph node');
    return by;
  }
  function search(g,query='',domain='',kind='') {
    const terms=query.normalize('NFKC').toLocaleLowerCase().trim().split(/\s+/u).filter(Boolean);
    return g.nodes.filter(n=>(!domain||n.domain===domain)&&(!kind||n.kind===kind)&&terms.every(t=>[n.id,n.domain,n.evidence,n.title.en,n.title.zh,n.description.en,n.description.zh].filter(Boolean).join(' ').normalize('NFKC').toLocaleLowerCase().includes(t)));
  }
  function neighbors(g,id,includeScope=true){
    const by=new Map(g.nodes.map(n=>[n.id,n]));
    return g.edges.filter(e=>(includeScope||e.relation==='illustrates')&&(e.source===id||e.target===id)).map(e=>({node:by.get(e.source===id?e.target:e.source),edge:e}));
  }
  function shortestPath(g,start,end,includeScope=false){
    const ids=new Set(g.nodes.map(n=>n.id));if(!ids.has(start)||!ids.has(end))return null;
    const queue=[[start]],seen=new Set([start]);
    for(let i=0;i<queue.length;i++){const p=queue[i],v=p.at(-1);if(v===end)return p;for(const {node} of neighbors(g,v,includeScope))if(!seen.has(node.id)){seen.add(node.id);queue.push([...p,node.id]);}}
    return null;
  }
  return {validate,search,neighbors,shortestPath};
})();
if(typeof module!=='undefined')module.exports=FailureGraph;
