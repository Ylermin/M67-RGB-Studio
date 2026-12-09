(() => {
 const overlay=document.getElementById('intro'); let timer,started=false;
 function hide(){clearTimeout(timer);overlay.classList.add('hidden');overlay.setAttribute('aria-hidden','true');}
 function play(){clearTimeout(timer);overlay.classList.remove('hidden','intro-run');void overlay.offsetWidth;overlay.classList.add('intro-run');overlay.setAttribute('aria-hidden','false');timer=setTimeout(hide,2600);}
 document.getElementById('intro-skip').onclick=hide;
 document.getElementById('replay-intro').onclick=play;
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!overlay.classList.contains('hidden')){e.stopImmediatePropagation();hide();}},true);
 window.studioIntroStart=skip=>{if(started)return;started=true;if(!skip)play();};
})();
