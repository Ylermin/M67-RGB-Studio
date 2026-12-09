(() => {
 const overlay=document.getElementById('intro'), video=document.getElementById('intro-video');
 let timer, generation=0, started=false;
 function hide(){generation++;clearTimeout(timer);video.pause();overlay.classList.add('hidden');overlay.setAttribute('aria-hidden','true');}
 function play(){
  const run=++generation;clearTimeout(timer);overlay.classList.remove('hidden');overlay.classList.remove('video-playing');overlay.setAttribute('aria-hidden','false');
  // CSS animation remains visible even if WebView2 cannot decode or autoplay video.
  const fallback=overlay.querySelector('.intro-fallback');fallback.classList.remove('animate');void fallback.offsetWidth;fallback.classList.add('animate');
  timer=setTimeout(()=>{if(run===generation)hide();},3200);
  video.muted=true;video.defaultMuted=true;
  try {video.currentTime=0;Promise.resolve(video.play()).then(()=>{if(run!==generation&&overlay.classList.contains('hidden'))video.pause();}).catch(()=>{});}catch(_){}
 }
 video.addEventListener('playing',()=>{if(!overlay.classList.contains('hidden'))overlay.classList.add('video-playing');});
 video.addEventListener('error',()=>overlay.classList.remove('video-playing'));
 document.getElementById('intro-skip').onclick=hide;
 document.getElementById('replay-intro').onclick=play;
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!overlay.classList.contains('hidden')){e.stopImmediatePropagation();hide();}},true);
 window.studioIntroStart = skip => {if(started)return;started=true;if(!skip)play();};
})();
