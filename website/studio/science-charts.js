/* Deterministic scientific chart summaries, independent of the DOM. */
(function(root,factory){const api=factory(typeof module==='object'&&module.exports?require('./data-model.js'):root.FAData);if(typeof module==='object'&&module.exports)module.exports=api;else root.FAScienceCharts=api;})(globalThis,function(D){'use strict';
const types=['histogram','scatter','box','correlation','difference'];
function config(c){const type=c.chartType??'histogram';if(!types.includes(type))throw Error('Invalid chart type');const field=v=>{if(typeof v!=='string'||v.length>100)throw Error('Invalid chart field');return v;};const out={chartType:type};if(type==='scatter'||type==='box'||type==='difference')out.secondary=field(c.secondary??'');if(type==='correlation'){const fields=c.fields??[];if(!Array.isArray(fields)||fields.length>8||new Set(fields).size!==fields.length)throw Error('Choose at most 8 distinct fields');out.fields=fields.map(field);}if(c.figure!==undefined)out.figure=figureConfig(c.figure);return out;}
function figureConfig(f={}){
 if(!f||typeof f!=='object'||Array.isArray(f))throw Error('Invalid figure settings');
 const label=(v,max)=>{if(v===undefined)return '';if(typeof v!=='string'||v.length>max||/[\x00-\x1f\x7f]/.test(v))throw Error('Invalid figure label');return v;};
 const palette=f.palette??'color',width=f.width??680;
 if(!['color','mono'].includes(palette)||![680,900,1200].includes(width))throw Error('Invalid figure appearance');
 return {title:label(f.title,100),xLabel:label(f.xLabel,80),yLabel:label(f.yLabel,80),palette,width};
}
function quantile(sorted,p){if(!sorted.length||!Number.isFinite(p)||p<0||p>1)throw Error('Invalid quantile');const a=(sorted.length-1)*p,k=Math.floor(a);return sorted[k]+(sorted[Math.min(k+1,sorted.length-1)]-sorted[k])*(a-k);}
function pairs(t,x,y){const a=t.headers.indexOf(x),b=t.headers.indexOf(y);if(a<0||b<0)throw Error('Select valid numeric fields');return t.rows.flatMap((r,i)=>{const u=D.numeric(r[a]),v=D.numeric(r[b]);return u===null||v===null?[]:[{row:i+1,x:u,y:v}];});}
function pearson(p){const n=p.length;if(n<2)return null;const mx=p.reduce((s,r)=>s+r.x,0)/n,my=p.reduce((s,r)=>s+r.y,0)/n;let xx=0,yy=0,xy=0;for(const r of p){const x=r.x-mx,y=r.y-my;xx+=x*x;yy+=y*y;xy+=x*y;}return xx>0&&yy>0?Math.max(-1,Math.min(1,xy/Math.sqrt(xx*yy))):null;}
function analyze(d,c){const t=D.parse(d.text,d.delimiter),cfg=config(c),type=cfg.chartType;if(type==='scatter'){const points=pairs(t,c.column,cfg.secondary);if(!points.length)throw Error('No complete numeric pairs');return {type,x:c.column,y:cfg.secondary,n:points.length,excluded:t.rows.length-points.length,r:pearson(points),points};}
if(type==='difference'){
 if(c.column===cfg.secondary)throw Error('Select two distinct paired fields');
 const p=pairs(t,c.column,cfg.secondary),n=p.length;if(!n)throw Error('No complete numeric pairs');
 const points=p.map(r=>({row:r.row,before:r.x,after:r.y,x:(r.x+r.y)/2,y:r.y-r.x}));
 const mean=points.reduce((sum,r)=>sum+r.y,0)/n,sd=n>1?Math.sqrt(points.reduce((sum,r)=>sum+(r.y-mean)**2,0)/(n-1)):null;
 return {type,before:c.column,after:cfg.secondary,n,excluded:t.rows.length-n,mean,sd,lower:sd===null?null:mean-1.96*sd,upper:sd===null?null:mean+1.96*sd,points};
}
if(type==='box'){const i=t.headers.indexOf(c.column),j=t.headers.indexOf(cfg.secondary);if(i<0||j<0||i===j)throw Error('Select distinct value and group fields');const groups=new Map();let n=0;for(const [k,r] of t.rows.entries()){const v=D.numeric(r[i]),g=r[j];if(v===null||!g.trim())continue;if(!groups.has(g))groups.set(g,[]);groups.get(g).push({row:k+1,value:v});n++;}if(!n||groups.size>12)throw Error('Box plot requires 1–12 nonempty groups');return {type,value:c.column,group:cfg.secondary,n,excluded:t.rows.length-n,groups:[...groups].sort(([a],[b])=>a<b?-1:a>b?1:0).map(([name,rows])=>{const v=rows.map(r=>r.value).sort((a,b)=>a-b),q1=quantile(v,.25),median=quantile(v,.5),q3=quantile(v,.75),iqr=q3-q1,inside=v.filter(x=>x>=q1-1.5*iqr&&x<=q3+1.5*iqr);return {name,n:v.length,min:v[0],max:v.at(-1),q1,median,q3,low:inside[0],high:inside.at(-1),outliers:rows.filter(r=>r.value<q1-1.5*iqr||r.value>q3+1.5*iqr),rows};})};}
if(type==='correlation'){if(cfg.fields.length<2||cfg.fields.some(f=>!t.headers.includes(f)))throw Error('Select 2–8 numeric fields');const matrix=cfg.fields.map(x=>cfg.fields.map(y=>{const p=pairs(t,x,y);return {n:p.length,r:pearson(p)};}));return {type,fields:cfg.fields,rows:t.rows.length,matrix};}if(type==='histogram'){const i=t.headers.indexOf(c.column);if(i<0)throw Error('Select a column');const v=t.rows.flatMap((r,j)=>{const x=D.numeric(r[i]);return x===null?[]:[{value:x,row:j+1}];});if(!v.length)throw Error('No finite numeric values');const values=v.map(r=>r.value),min=Math.min(...values),max=Math.max(...values),mean=values.reduce((a,b)=>a+b,0)/values.length,count=min===max?1:Math.min(20,Math.max(5,Math.ceil(Math.sqrt(v.length)))),width=(max-min)/count,bins=Array.from({length:count},(_,j)=>({lo:min+j*width,hi:j===count-1?max:min+(j+1)*width,rows:[]}));for(const r of v){const k=width?Math.min(count-1,Math.max(0,Math.floor((r.value-min)/width))):0;bins[k].rows.push(r.row);}return {type,column:c.column,n:v.length,excluded:t.rows.length-v.length,min,max,mean,bins};}
throw Error('Unsupported chart');}

function publication(a,c){
 if(!a||a.kind!=='dataset'||typeof a.id!=='string'||!/^[A-Za-z0-9_-]{1,80}$/.test(a.id)||typeof a.name!=='string'||a.name.length>80||a.data?.schema!=='fa-dataset-1')throw Error('Select a saved dataset asset');
 const source={id:a.id,name:a.name,text:a.data.text,delimiter:a.data.delimiter},cfg={column:c.column??'',...config(c),figure:figureConfig(c.figure)};
 if(typeof cfg.column!=='string'||cfg.column.length>100)throw Error('Invalid column');
 const result=analyze(source,cfg);
 return {schema:'fa-publication-figure-1',source,config:cfg,result};
}
function stable(v){if(v===null||typeof v!=='object')return JSON.stringify(v);if(Array.isArray(v))return '['+v.map(stable).join(',')+']';return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+stable(v[k])).join(',')+'}';}
function verifyPublication(v){
 if(v?.schema!=='fa-publication-figure-1'||!v.source||!v.config||JSON.stringify(v).length>3000000)throw Error('Invalid publication figure');
 const p=publication({id:v.source.id,name:v.source.name,kind:'dataset',data:{schema:'fa-dataset-1',text:v.source.text,delimiter:v.source.delimiter}},v.config);
 if(stable(p)!==stable(v))throw Error('Figure recomputation mismatch');return p;
}
function table(result,points=false){
 const r=result;
 if(r.type==='difference')return points?{headers:['row','before','after','pair mean','after - before'],rows:r.points.map(p=>[p.row,p.before,p.after,p.x,p.y])}:{headers:['n','excluded','mean difference','sample SD','mean - 1.96 SD','mean + 1.96 SD'],rows:[[r.n,r.excluded,r.mean,r.sd,r.lower,r.upper]]};
 if(r.type==='scatter')return points?{headers:['row',r.x,r.y],rows:r.points.map(p=>[p.row,p.x,p.y])}:{headers:['x','y','n','excluded','Pearson r'],rows:[[r.x,r.y,r.n,r.excluded,r.r]]};
 if(r.type==='box')return {headers:['group','n','Q1','median','Q3','lower whisker','upper whisker','outliers'],rows:r.groups.map(g=>[g.name,g.n,g.q1,g.median,g.q3,g.low,g.high,g.outliers.length])};
 if(r.type==='correlation')return {headers:['field A','field B','n','Pearson r'],rows:r.fields.flatMap((x,i)=>r.fields.map((y,j)=>[x,y,r.matrix[i][j].n,r.matrix[i][j].r]))};
 if(r.type==='histogram')return {headers:['lower','upper','upper inclusive','count'],rows:r.bins.map((b,i)=>[b.lo,b.hi,i===r.bins.length-1?'yes':'no',b.rows.length])};
 throw Error('Unsupported figure table');
}
function csv(r){const t=table(r,true),quote=x=>{if(x===null)return '';let s=String(x);if(typeof x==='string'&&/^\s*[=+@-]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};return [t.headers,...t.rows].map(a=>a.map(quote).join(',')).join('\r\n')+'\r\n';}
function latex(r){
 const t=table(r),esc=x=>{if(x===null)return '--';if(typeof x==='number')return String(Number(x.toPrecision(7)));return String(x).replace(/[\r\n\t]/g,' ').replace(/[\\{}$&#_%~^]/g,c=>({'\\':'\\textbackslash{}','{':'\\{','}':'\\}','$':'\\$','&':'\\&','#':'\\#','_':'\\_','%':'\\%','~':'\\textasciitilde{}','^':'\\textasciicircum{}'}[c]));};
 return ['% Requires booktabs; descriptive statistics only. Undefined values: --.','\\begin{tabular}{'+'l'.repeat(t.headers.length)+'}','\\toprule',t.headers.map(esc).join(' & ')+' \\\\','\\midrule',...t.rows.map(row=>row.map(esc).join(' & ')+' \\\\'),'\\bottomrule','\\end{tabular}',''].join('\n');
}
return {types,config,figureConfig,quantile,pearson,analyze,publication,verifyPublication,table,csv,latex};});
