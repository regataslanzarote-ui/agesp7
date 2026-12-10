(function(){
  var KEY='ag-esp7-theme',t=null;
  try{t=localStorage.getItem(KEY)}catch(e){}
  if(t!=='light'&&t!=='dark'){t=(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light'}
  document.documentElement.setAttribute('data-theme',t);
})();
