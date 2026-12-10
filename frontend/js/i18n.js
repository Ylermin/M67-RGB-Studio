/* Local-only locale preference; preserve original strings and never alter hardware data. */
(() => {
 const rows=window.M67_LOCALES;
 const select=document.createElement('select');
 select.id='locale-select'; select.setAttribute('aria-label','Language / Langue');
 for(const row of rows){const o=document.createElement('option');o.value=row[0];o.textContent=row[1];select.append(o);}
 const label=document.createElement('label');label.style.cssText='display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:12px 0;font-size:12px';
 const title=document.createElement('span');label.append(title,select);
 document.querySelector('.sidebar-bottom').prepend(label);
 const views=['editor','animations','profiles','device','credits'];
 const ids={import:10,export:11,'new-profile':12,'fw-cancel':13,'native-apply':14,'select-all':15,'select-extras':16};
 const source=rows.find(r=>r[0]==='fr');
 const language=(navigator.language||'en').toLowerCase();
 let chosen=rows.find(r=>r[0].toLowerCase()===language)||rows.find(r=>r[0].split('-')[0]===language.split('-')[0])||rows[0];
 try{chosen=rows.find(r=>r[0]===localStorage.getItem('m67.locale'))||chosen;}catch{}
 function replaceText(node,text){if(!node)return;const t=Array.from(node.childNodes).find(n=>n.nodeType===3&&n.textContent.trim());if(t)t.textContent=' '+text+' ';else node.append(document.createTextNode(text));}
 function apply(){
  const row=rows.find(r=>r[0]===select.value)||rows[0];document.documentElement.lang=row[0];title.textContent=row[7];
  select.dir=row[0]==='ar'?'rtl':'ltr';
  for(let i=0;i<views.length;i++)replaceText(document.querySelector('[data-view="'+views[i]+'"]'),row[i+2]);
  for(const [id,index] of Object.entries(ids))replaceText(document.getElementById(id),row[index]);
  for(const [id,index] of [['speed',18],['intensity',19],['direction',20],['native-brightness',17],['native-speed',18]])replaceText(document.getElementById(id)?.closest('label'),row[index]);
  for(const [id,index] of [['undo',22],['redo',23]]){const el=document.getElementById(id);el.title=row[index];el.setAttribute('aria-label',row[index]);}
  const brightness=document.getElementById('brightness');brightness.setAttribute('aria-label',row[17]);
  const active=document.querySelector('.nav.active');if(active){const i=views.indexOf(active.dataset.view);if(i>=0)document.getElementById('view-label').textContent=row[i+2].toLocaleUpperCase();}
  try{localStorage.setItem('m67.locale',row[0]);}catch{}
 }
 select.value=chosen[0];select.addEventListener('change',apply);
 for(const nav of document.querySelectorAll('.nav'))nav.addEventListener('click',()=>queueMicrotask(apply));
 apply();
})();
