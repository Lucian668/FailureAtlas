'use strict';
const $=id=>document.getElementById(id);
let lang='en',result,selected=null;
try{lang=localStorage.getItem('failureatlas.language')==='zh'?'zh':'en'}catch{}
const tr=(en,zh)=>lang==='zh'?zh:en;
const palette={reliable:'#198d83',failure:'#bc574b',unknown:'#e6b65c'};
function draw(){
  const c=$('map'),ctx=c.getContext('2d'),n=result.n,s=c.width/n;
  ctx.clearRect(0,0,c.width,c.height);
  for(const b of result.leaves){ctx.fillStyle=palette[b.state];ctx.fillRect(b.x*s,(n-b.y-b.w)*s,b.w*s,b.w*s);if(b.w*s>=8){ctx.strokeStyle='rgba(14,25,33,.32)';ctx.lineWidth=.5;ctx.strokeRect(b.x*s,(n-b.y-b.w)*s,b.w*s,b.w*s);}}
}
function info(){
  $('depth-out').value=result.depth;
  $('evaluations').textContent=result.evaluations+' / '+result.budget;
  for(const state of Object.keys(result.areas))$(state).textContent=(100*result.areas[state]/result.n**2).toFixed(2)+'%';
  const e=result.model==='euler';if(window.renderFAFormula){window.renderFAFormula($('formula'),e?'euler':'disk');}else{$('formula').textContent=e?'h = ¼ + 2u, λ = ½ + 4v; g = λh − 2':'g = 16[(u−½)² + (v−½)²] − 1';}
  $('x-min').textContent='u = 0';$('x-max').textContent='u = 1';$('axis-label').textContent=e?tr('h: 0.25–2.25','步长 h：0.25–2.25'):tr('Normalized coordinates','归一化坐标');$('y-range').textContent=e?'λ: 0.5–4.5':'v: 0–1';
  const d=result.leaves.filter(b=>b.reason==='depth').length,b=result.leaves.filter(b=>b.reason==='budget').length;
  $('summary').textContent=tr('Leaf boxes: ','叶区域：')+result.leaves.length+tr(' · Unknown at depth limit: ',' · 深度限制：')+d+tr(' · Unknown at budget limit: ',' · 预算限制：')+b;
  const names={reliable:tr('Certified reliable','已认证可靠'),failure:tr('Certified failure','已认证失效'),unknown:tr('Unknown / critical','未知 / 临界')};
  $('inspect').textContent=selected?names[selected.state]+' · '+tr('Integer score bounds: ','整数判别函数界：')+'['+selected.lo+', '+selected.hi+'] · '+tr('Depth: ','深度：')+selected.depth:tr('Point at a box to inspect its exact bounds. The summary and JSON also expose all results.','指向某个区域可查看精确上下界；摘要和 JSON 也提供计算结果。');
}
function run(){selected=null;result=BoundaryAtlas.explore($('model').value,Number($('depth').value),Number($('budget').value));draw();info();}
function translate(){document.documentElement.lang=lang==='zh'?'zh-CN':'en';document.title=tr('FailureAtlas · Boundary explorer','FailureAtlas · 边界探索');document.querySelectorAll('[data-en][data-zh]').forEach(el=>el.textContent=el.dataset[lang]);$('language').value=lang;info();}
$('language').addEventListener('change',()=>{lang=$('language').value;try{localStorage.setItem('failureatlas.language',lang)}catch{}translate();});
for(const id of ['model','depth','budget'])$(id).addEventListener('change',run);
$('depth').addEventListener('input',()=>{$('depth-out').value=$('depth').value;});
$('map').addEventListener('pointermove',e=>{const r=e.currentTarget.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*result.n,y=(1-(e.clientY-r.top)/r.height)*result.n;selected=result.leaves.find(b=>x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.w)||null;info();});
$('map').addEventListener('pointerleave',()=>{selected=null;info();});
$('export').addEventListener('click',()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='failureatlas-boundary-'+result.model+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
run();translate();
