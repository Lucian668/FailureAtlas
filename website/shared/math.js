'use strict';
// Only trusted, reviewed build artifacts are injected, never input or query values.
window.renderFAFormula=(element,id)=>{
  const markup=window.FAMath?.[id];
  if(!element||!markup||element.dataset.renderedFormula===id)return;
  element.innerHTML=markup;
  element.dataset.renderedFormula=id;
};
function renderStaticFormulas(){document.querySelectorAll('[data-formula]').forEach(el=>window.renderFAFormula(el,el.dataset.formula));}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',renderStaticFormulas,{once:true});else renderStaticFormulas();
