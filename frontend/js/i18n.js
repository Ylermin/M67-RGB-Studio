/* Offline translation; only predefined UI strings are translated. */
(() => {
 'use strict';
 const rows=window.M67_LOCALES;
 const fr=rows.find(r=>r[0]==='fr');
 const maps=new Map();
 const normalize=s=>String(s).trim().replace(/\s+/g,' ');
 for(const row of rows){
   const map=new Map();
   for(let i=2;i<fr.length;i++){if(i!==22)map.set(normalize(fr[i]),row[i]);}
   for(const [keys,values] of [[window.M67_LOCALE_KEYS,window.M67_LOCALE_EXTRA],[window.M67_LOCALE_HEAD_KEYS,window.M67_LOCALE_HEAD],[window.M67_LOCALE_FW_KEYS,window.M67_LOCALE_FW]]){
     if(!keys||!values)continue;
     keys.forEach((key,i)=>{if(values[row[0]]?.[i])map.set(normalize(key),values[row[0]][i]);});
   }
   maps.set(row[0],map);
 }
 const english=maps.get('en');
 for(const [key,value] of Object.entries(window.M67_ENGLISH_FALLBACK||{}))english.set(normalize(key),value);
 const select=document.createElement('select');select.id='locale-select';select.setAttribute('aria-label','Language / Langue');select.style.cssText='width:100%;max-width:100%;padding:6px;font-size:12px';
 for(const row of rows){const o=document.createElement('option');o.value=row[0];o.textContent=row[1];select.append(o);}
 const label=document.createElement('label');label.style.cssText='display:block;margin:10px 6px;font-size:11px;line-height:1.5';
 const title=document.createElement('span');label.append(title,select);
 const note=document.createElement('small');note.style.cssText='display:block;line-height:1.25;color:#85888d';label.append(note);
 document.querySelector('.sidebar-bottom').prepend(label);
 const supported=code=>rows.some(r=>r[0]===code);
 const language=(navigator.language||'en').toLowerCase();
 const system=rows.find(r=>r[0].toLowerCase()===language)||(language.startsWith('zh')&&/hant|hk|mo/.test(language)?rows.find(r=>r[0]==='zh-TW'):null)||rows.find(r=>r[0].split('-')[0]===language.split('-')[0])||rows[0];
 let chosen=system[0];
 try{const local=localStorage.getItem('m67.locale');if(supported(local))chosen=local;}catch{}
 let current=chosen;
 function tr(value){
   if(current==='fr'||typeof value!=='string')return value;
   const key=normalize(value);
   return maps.get(current)?.get(key)||english.get(key)||value;
 }
 // Capture only known static UI strings before dynamic profiles, keyboard labels,
 // diagnostics and user data can be generated. Preserve surrounding markup.
 const records=[];
 const skip='#keys,#extra-leds,#effects,#profiles,#timeline,#metrics,#toast,#active-profile,#profile-name,#firmware-result,#diagnostic-result,script,style';
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 let node;
 while((node=walker.nextNode())){
   const parent=node.parentElement;
   if(!parent||parent.closest(skip)||!node.textContent.trim())continue;
   const original=node.textContent,key=normalize(original);
   if([...maps.values()].some(map=>map.has(key)))records.push({node,original});
 }
 const attributes=[];
 for(const el of document.querySelectorAll('[title],[aria-label]')){
   if(el.closest(skip))continue;
   for(const attr of ['title','aria-label']){
     const original=el.getAttribute(attr);if(original&&[...maps.values()].some(map=>map.has(normalize(original))))attributes.push({el,attr,original});
   }
 }
 const views=['editor','animations','profiles','device','credits'];
 const pageTitles=['La lumière, au détail près.','Le mouvement vous appartient.','Toutes vos signatures.','Connecté à votre création.','Créé par la communauté.'];
 const viewLabels=['Éclairage','Animations','Profils','Périphérique','Crédits'];
 function updateView(){
   const i=views.indexOf(document.querySelector('.nav.active')?.dataset.view);
   if(i>=0){document.getElementById('view-label').textContent=tr(viewLabels[i]).toLocaleUpperCase(current);document.getElementById('page-title').textContent=tr(pageTitles[i]);}
 }
 function apply(code,persist=false){
   if(!supported(code))return;
   current=code;select.value=code;document.documentElement.lang=code;
   const row=rows.find(r=>r[0]===code);title.textContent=row[7];
   select.dir=code==='ar'?'rtl':'ltr';
   note.textContent=code==='fr'?'':code==='en'?'Some technical messages may remain in their original language.':'Some advanced text uses English.';
   for(const rec of records){
     if(!rec.node.isConnected)continue;
     const original=rec.original;
     rec.node.textContent=original.replace(/\S(?:[\s\S]*\S)?/,()=>tr(original.trim()));
   }
   for(const {el,attr,original} of attributes)el.setAttribute(attr,tr(original));
   for(const [id,index] of [['undo',22],['redo',23]]){
     const el=document.getElementById(id);el.title=row[index];el.setAttribute('aria-label',row[index]);
   }
   document.querySelector('.firmware-notice').dir=code==='ar'?'rtl':'ltr';
   updateView();
   if(persist){
     try{localStorage.setItem('m67.locale',code);}catch{}
     window.pywebview?.api?.set_locale?.(code).then(r=>{if(!r.ok)console.warn(r.error);}).catch(e=>console.warn(e));
   }
   window.m67RefreshLocale?.();
 }
 window.M67I18n={tr,apply,updateView,get locale(){return current;},system:system[0]};
 select.addEventListener('change',()=>apply(select.value,true));
 apply(chosen);
})();
