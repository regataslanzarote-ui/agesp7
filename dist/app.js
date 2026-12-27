(function(){
  'use strict';
  var doc=document.documentElement, EN=doc.lang==='en';
  var T=EN?{dark:'Dark mode',light:'Light mode',menu:'Menu',results:function(n){return n+(n===1?' result':' results')},img:function(i,n){return 'Image '+i+' of '+n},copied:'Message copied. Paste it in the Instagram direct message to @ag_esp7.',copyFail:'Could not copy automatically: select the text and copy it.',fill:'Please fill in the brand and the idea.'}
         :{dark:'Modo oscuro',light:'Modo claro',menu:'Menú',results:function(n){return n+(n===1?' resultado':' resultados')},img:function(i,n){return 'Imagen '+i+' de '+n},copied:'Mensaje copiado. Pégalo en el mensaje directo de Instagram a @ag_esp7.',copyFail:'No se pudo copiar automáticamente: selecciona el texto y cópialo.',fill:'Indica la marca y la idea, por favor.'};

  /* Tema */
  var themeBtn=document.getElementById('theme-toggle');
  function paintTheme(){ if(!themeBtn)return; var d=doc.getAttribute('data-theme')==='dark'; themeBtn.setAttribute('aria-pressed',d); themeBtn.setAttribute('aria-label',d?T.light:T.dark); themeBtn.title=d?T.light:T.dark; var lb=themeBtn.querySelector('.theme-label'); if(lb)lb.textContent=d?lb.getAttribute('data-light'):lb.getAttribute('data-dark'); }
  if(themeBtn){ paintTheme(); themeBtn.addEventListener('click',function(){ var n=doc.getAttribute('data-theme')==='dark'?'light':'dark'; doc.setAttribute('data-theme',n); try{localStorage.setItem('ag-esp7-theme',n)}catch(e){} paintTheme(); }); }

  /* Cabecera compacta */
  var header=document.querySelector('.site-header'), isHome=document.body.classList.contains('home');
  function onScroll(){ var y=window.scrollY||0; header.classList.toggle('compact',y>40); if(isHome)header.classList.toggle('solid',y>window.innerHeight*0.5); }
  if(header){ onScroll(); window.addEventListener('scroll',onScroll,{passive:true}); }

  /* Menú desplegable */
  var menuBtn=document.getElementById('menu-toggle'), nav=document.getElementById('site-nav');
  if(menuBtn&&nav){
    menuBtn.addEventListener('click',function(){ var o=nav.classList.toggle('open'); menuBtn.setAttribute('aria-expanded',o); if(o&&isHome)header.classList.add('solid'); });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');menuBtn.setAttribute('aria-expanded','false');menuBtn.focus();} });
    document.addEventListener('click',function(e){ if(nav.classList.contains('open')&&!nav.contains(e.target)&&!menuBtn.contains(e.target)){nav.classList.remove('open');menuBtn.setAttribute('aria-expanded','false');} });
  }

  /* Cambio de idioma: conservar filtro o sección */
  var langLink=document.querySelector('a.lang');
  if(langLink){ langLink.addEventListener('click',function(){ if(location.hash)langLink.href=langLink.href.split('#')[0]+location.hash; }); }

  /* Redirecciones de anclas antiguas de Inicio */
  if(isHome&&location.hash){
    var base=EN?'/en/':'/';
    var map={'#equipo':'equipo/','#tripulacion':'equipo/','#trayectoria':'trayectoria/','#regatas':'regatas/','#palmares':'palmares/','#resultados':'palmares/','#actualidad':'actualidad/','#noticias':'actualidad/','#galeria':'galeria/','#patrocinio':'patrocinio/','#presentacion':'presentacion/','#historia-andrea':'palmares/#historia-andrea','#historia-gabriel':'palmares/#historia-gabriel'};
    if(map[location.hash]){ location.replace(base+map[location.hash]); }
  }

  /* Palmarés: filtros Andrea / Gabriel / Juntos */
  var tabs=[].slice.call(document.querySelectorAll('[data-pfilter]'));
  if(tabs.length){
    var cards=[].slice.call(document.querySelectorAll('.results .result')), counter=document.getElementById('results-count');
    function show(who,focus){
      tabs.forEach(function(t){ var on=t.getAttribute('data-pfilter')===who; t.setAttribute('aria-selected',on); t.tabIndex=on?0:-1; if(on&&focus)t.focus(); });
      var n=0; cards.forEach(function(c){ var ok=c.getAttribute('data-who')===who; c.hidden=!ok; if(ok)n++; });
      if(counter)counter.textContent=T.results(n);
      if(history.replaceState&&ready)history.replaceState(null,'',who==='juntos'?location.pathname:'#historia-'+who);
    }
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){ show(t.getAttribute('data-pfilter')); });
      t.addEventListener('keydown',function(e){ var k=e.key, j=null; if(k==='ArrowRight')j=(i+1)%tabs.length; else if(k==='ArrowLeft')j=(i-1+tabs.length)%tabs.length; else if(k==='Home')j=0; else if(k==='End')j=tabs.length-1; if(j!==null){e.preventDefault();show(tabs[j].getAttribute('data-pfilter'),true);} });
    });
    var ready=false, h=location.hash, start='juntos';
    if(h==='#historia-andrea')start='andrea'; else if(h==='#historia-gabriel')start='gabriel';
    show(start); ready=true;
    window.addEventListener('hashchange',function(){ if(location.hash==='#historia-andrea')show('andrea'); else if(location.hash==='#historia-gabriel')show('gabriel'); else if(location.hash==='#historias'||location.hash==='#palmares')show('juntos'); });
  }

  /* Galería: filtros + visor */
  var gbtns=[].slice.call(document.querySelectorAll('[data-gfilter]'));
  var figs=[].slice.call(document.querySelectorAll('.gallery figure'));
  if(figs.length){
    var gcount=document.getElementById('gallery-count');
    function gshow(cat){
      gbtns.forEach(function(b){ b.setAttribute('aria-pressed',b.getAttribute('data-gfilter')===cat); });
      var n=0; figs.forEach(function(f){ var ok=cat==='all'||f.getAttribute('data-cat')===cat; f.hidden=!ok; if(ok)n++; });
      if(gcount)gcount.textContent=(EN?n+(n===1?' image':' images'):n+(n===1?' imagen':' imágenes'));
    }
    gbtns.forEach(function(b){ b.addEventListener('click',function(){ var c=b.getAttribute('data-gfilter'); gshow(c); if(history.replaceState)history.replaceState(null,'',c==='all'?location.pathname:'#g-'+c); }); });
    var gh=(location.hash.match(/^#g-([\w-]+)$/)||[])[1];
    gshow(gh&&gbtns.some(function(b){return b.getAttribute('data-gfilter')===gh;})?gh:'all');
    var lb=document.getElementById('lightbox'), lbImg=lb.querySelector('img'), lbCap=lb.querySelector('.cap'), lbCount=lb.querySelector('.lb-count'), list=[], idx=0, opener=null;
    function render(){ var f=list[idx], im=f.querySelector('img'); lbImg.src=im.getAttribute('data-full')||im.src; lbImg.alt=im.alt; lbCap.innerHTML=f.querySelector('figcaption').innerHTML; lbCount.textContent=T.img(idx+1,list.length); }
    function open(f){ list=figs.filter(function(x){return !x.hidden}); idx=list.indexOf(f); opener=f.querySelector('button'); lb.classList.add('open'); lb.setAttribute('aria-hidden','false'); render(); lb.querySelector('.lb-close').focus(); document.body.style.overflow='hidden'; }
    function close(){ lb.classList.remove('open'); lb.setAttribute('aria-hidden','true'); document.body.style.overflow=''; if(opener)opener.focus(); }
    function step(d){ idx=(idx+d+list.length)%list.length; render(); }
    figs.forEach(function(f){ f.querySelector('button').addEventListener('click',function(){ open(f); }); });
    lb.querySelector('.lb-close').addEventListener('click',close);
    lb.querySelector('.lb-prev').addEventListener('click',function(){step(-1)});
    lb.querySelector('.lb-next').addEventListener('click',function(){step(1)});
    lb.addEventListener('click',function(e){ if(e.target===lb)close(); });
    document.addEventListener('keydown',function(e){ if(!lb.classList.contains('open'))return; if(e.key==='Escape')close(); else if(e.key==='ArrowRight')step(1); else if(e.key==='ArrowLeft')step(-1); else if(e.key==='Tab'){ var fo=[].slice.call(lb.querySelectorAll('button')); var a=fo.indexOf(document.activeElement); e.preventDefault(); fo[(a+(e.shiftKey?-1:1)+fo.length)%fo.length].focus(); } });
  }

  /* Aparición suave al hacer scroll */
  if('IntersectionObserver' in window && !(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){
    var rv=[].slice.call(document.querySelectorAll('.block .section-head, .block .card, .stat, .gal-strip a, .cta'));
    doc.classList.add('js-reveal');
    var io=new IntersectionObserver(function(en){ en.forEach(function(x){ if(x.isIntersecting){ x.target.classList.add('in'); io.unobserve(x.target); } }); },{rootMargin:'0px 0px -8% 0px'});
    rv.forEach(function(el,i){ el.classList.add('reveal'); el.style.transitionDelay=(i%4)*70+'ms'; io.observe(el); });
  }

  /* Formulario de patrocinio (abre WhatsApp; alternativa: copiar e Instagram) */
  var form=document.getElementById('sponsor-form');
  if(form){
    var out=document.getElementById('sponsor-msg'), st=document.getElementById('sponsor-status'), copyBtn=document.getElementById('sponsor-copy'), ig=document.getElementById('sponsor-ig');
    function build(){
      var b=form.brand.value.trim(), m=form.mode.options[form.mode.selectedIndex].text, i=form.idea.value.trim();
      if(!b||!i){ st.textContent=T.fill; return null; }
      st.textContent='';
      return EN?('Hello AG ESP7! 👋\nBrand/company: '+b+'\nType of support: '+m+'\nIdea: '+i+'\n\nWe would like to talk about supporting Andrea Stinga and Gabriel Gallego. ⛵')
               :('¡Hola, AG ESP7! 👋\nMarca/empresa: '+b+'\nModalidad: '+m+'\nIdea: '+i+'\n\nNos gustaría hablar sobre cómo apoyar a Andrea Stinga y Gabriel Gallego. ⛵');
    }
    form.addEventListener('submit',function(e){ e.preventDefault(); var t=build(); if(!t)return; out.textContent=t; out.hidden=false; copyBtn.hidden=false; ig.hidden=false;
      var a=document.createElement('a'); a.href='https://wa.me/'+form.dataset.wa+'?text='+encodeURIComponent(t); a.target='_blank'; a.rel='noopener'; document.body.appendChild(a); a.click(); a.remove(); });
    copyBtn.addEventListener('click',function(){
      var t=out.textContent;
      function ok(){ st.textContent=T.copied; } function ko(){ st.textContent=T.copyFail; var r=document.createRange(); r.selectNodeContents(out); var s=getSelection(); s.removeAllRanges(); s.addRange(r); }
      if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(t).then(ok,ko); } else ko();
    });
  }
})();

/* Leaflet solo cuando un mapa se acerca a la pantalla */
window.agLeaflet=function(el,cb){
  function load(){
    if(window.L)return cb();
    if(!document.getElementById('leaflet-css')){ var l=document.createElement('link'); l.id='leaflet-css'; l.rel='stylesheet'; l.href='/vendor/leaflet/leaflet.css'; document.head.appendChild(l); }
    var sc=document.getElementById('leaflet-js');
    if(!sc){ sc=document.createElement('script'); sc.id='leaflet-js'; sc.src='/vendor/leaflet/leaflet.js'; document.head.appendChild(sc); }
    sc.addEventListener('load',function(){ cb(); });
  }
  if(!('IntersectionObserver' in window))return load();
  var io=new IntersectionObserver(function(en){ if(en.some(function(x){return x.isIntersecting;})){ io.disconnect(); load(); } },{rootMargin:'400px 0px'});
  io.observe(el);
};

/* Mapa de regatas (Leaflet) */
(function(){
  var el=document.getElementById('regatta-map'); if(!el) return;
  function init(){
    if(!window.L){ return setTimeout(init,150); }
    var EN=el.getAttribute('data-lang')==='en';
    var data=JSON.parse(document.getElementById('regatta-data').textContent);
    var map=L.map(el,{scrollWheelZoom:false,worldCopyJump:true,attributionControl:true});
    var urls={light:'https://tile.openstreetmap.org/{z}/{x}/{y}.png',dark:'https://tile.openstreetmap.org/{z}/{x}/{y}.png'};
    var attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';
    var layer=null;
    function setTiles(){ var d=document.documentElement.getAttribute('data-theme')==='dark'; if(layer) map.removeLayer(layer); layer=L.tileLayer(d?urls.dark:urls.light,{attribution:attr,maxZoom:19}).addTo(map); }
    setTiles();
    new MutationObserver(setTiles).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
    var esc=function(s){ var d=document.createElement('div'); d.textContent=s; return d.innerHTML; };
    var markers=data.map(function(g){
      var n=g.items.length;
      var icon=L.divIcon({className:'map-pin',html:'<span>'+n+'</span>',iconSize:[34,34],iconAnchor:[17,17],popupAnchor:[0,-16]});
      var html='<div class="map-pop"><strong>'+esc(g.name)+'</strong><ul>'+g.items.map(function(it){ return '<li><b>'+esc(it.c)+'</b><br>'+esc(it.t)+' <em>'+esc(it.w)+'</em></li>'; }).join('')+'</ul></div>';
      return L.marker([g.lat,g.lon],{icon:icon,title:g.name,keyboard:true}).addTo(map).bindPopup(html,{maxWidth:280});
    });
    var all=L.latLngBounds(data.map(function(g){return [g.lat,g.lon];}));
    var views={all:all.pad(0.15),canarias:L.latLngBounds([[27.6,-15.9],[29.4,-13.2]]),europa:L.latLngBounds([[35.5,-10.5],[56,20]])};
    map.fitBounds(views.all);
    [].slice.call(document.querySelectorAll('[data-zoom]')).forEach(function(b,_,arr){
      b.addEventListener('click',function(){ arr.forEach(function(x){x.setAttribute('aria-pressed',x===b);}); map.flyToBounds(views[b.getAttribute('data-zoom')],{duration:.8}); });
    });
    [].slice.call(document.querySelectorAll('.map-place')).forEach(function(b){
      b.addEventListener('click',function(){ var m=markers[+b.getAttribute('data-i')]; map.flyTo(m.getLatLng(),Math.max(map.getZoom(),7),{duration:.8}); setTimeout(function(){m.openPopup();},850); el.scrollIntoView({behavior:'smooth',block:'nearest'}); });
    });
    setTimeout(function(){ map.invalidateSize(); map.fitBounds(views.all); },300);
  }
  window.agLeaflet(el,init);
})();

/* Calendario: días que faltan / en curso / terminada */
(function(){
  var items=document.querySelectorAll('.cal-item[data-start]'); if(!items.length) return;
  var t=new Date(); t.setHours(0,0,0,0);
  [].forEach.call(items,function(li){
    var s=new Date(li.getAttribute('data-start')+'T00:00:00'), en=new Date(li.getAttribute('data-end')+'T00:00:00');
    var st=li.querySelector('.cal-status'); if(!st) return;
    if(t>en){ li.classList.add('past'); st.textContent=st.getAttribute('data-txt-past'); }
    else if(t>=s){ li.classList.add('now'); st.textContent=st.getAttribute('data-txt-now'); }
    else { var n=Math.round((s-t)/864e5); st.textContent=st.getAttribute('data-txt-days').replace('{n}',n); }
  });
})();

/* Prensa: copiar biografías */
(function(){
  [].forEach.call(document.querySelectorAll('[data-copy]'),function(b){
    b.addEventListener('click',function(){
      var el=document.getElementById(b.getAttribute('data-copy')); if(!el) return;
      var txt=[].map.call(el.querySelectorAll('p'),function(p){return p.textContent;}).join('\n\n');
      var old=b.textContent;
      var done=function(){ b.textContent=b.getAttribute('data-done'); setTimeout(function(){ b.textContent=old; },2000); };
      if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(txt).then(done,function(){}); }
      else { var r=document.createRange(); r.selectNodeContents(el); var s=window.getSelection(); s.removeAllRanges(); s.addRange(r); try{document.execCommand('copy'); done();}catch(e){} }
    });
  });
})();

/* Temporada 2026: mapa desde Lanzarote */
(function(){
  var el=document.getElementById('season-map'); if(!el) return;
  function init(){
    if(!window.L){ return setTimeout(init,150); }
    var pins=JSON.parse(document.getElementById('season-data').textContent);
    var map=L.map(el,{scrollWheelZoom:false,attributionControl:true});
    var urls={light:'https://tile.openstreetmap.org/{z}/{x}/{y}.png',dark:'https://tile.openstreetmap.org/{z}/{x}/{y}.png'};
    var attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';
    var layer=null;
    function setTiles(){ var d=document.documentElement.getAttribute('data-theme')==='dark'; if(layer) map.removeLayer(layer); layer=L.tileLayer(d?urls.dark:urls.light,{attribution:attr,maxZoom:19}).addTo(map); }
    setTiles(); new MutationObserver(setTiles).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
    var home=pins[0], pts=[];
    pins.forEach(function(p){
      var ll=[p.lat,p.lon]; pts.push(ll);
      if(!p.home) L.polyline([[home.lat,home.lon],ll],{color:'#d52d40',weight:2,dashArray:'6 6',opacity:.8}).addTo(map);
      var icon=L.divIcon({className:'season-pin'+(p.home?' home':''),html:p.home?'⌂':String(p.n),iconSize:[32,32],iconAnchor:[16,16]});
      var m=document.createElement('div'); m.innerHTML='<strong></strong><br><span></span>'; m.querySelector('strong').textContent=p.name; m.querySelector('span').textContent=p.t;
      L.marker(ll,{icon:icon,title:p.name,keyboard:true}).addTo(map).bindPopup(m);
    });
    var bounds=L.latLngBounds(pts), fitted=false;
    function fit(){ if(el.clientWidth>0&&el.clientHeight>0){ map.invalidateSize(); map.fitBounds(bounds,{padding:[40,40]}); fitted=true; } }
    fit(); setTimeout(fit,300);
    if(window.ResizeObserver){ new ResizeObserver(function(){ if(!fitted) fit(); else map.invalidateSize(); }).observe(el); }
  }
  window.agLeaflet(el,init);
})();

/* Compartir */
(function(){
  var b=document.getElementById('share-btn'); if(!b) return;
  b.addEventListener('click',function(){
    var data={title:b.getAttribute('data-title'),url:location.href};
    if(navigator.share){ navigator.share(data).catch(function(){}); return; }
    if(navigator.clipboard){ var old=b.textContent; navigator.clipboard.writeText(location.href).then(function(){ b.textContent=b.getAttribute('data-done'); setTimeout(function(){b.textContent=old;},2000); }); }
  });
})();
