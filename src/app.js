(function(){
  // תפריט נייד
  var mb=document.querySelector('.mbtn'),menu=document.getElementById('menu');
  if(mb&&menu){mb.addEventListener('click',function(){var o=menu.classList.toggle('open');mb.setAttribute('aria-expanded',o)});}

  // סינון בעזרת כפתורי צ'יפ: data-filter-group על הקונטיינר, data-f על הכפתור, data-tags על הפריטים
  document.querySelectorAll('[data-chips]').forEach(function(bar){
    var target=document.querySelector(bar.getAttribute('data-chips'));
    bar.addEventListener('click',function(e){
      var b=e.target.closest('.chip');if(!b||!target)return;
      var f=b.getAttribute('data-f');
      bar.querySelectorAll('.chip').forEach(function(c){c.setAttribute('aria-pressed',c===b?'true':'false')});
      target.querySelectorAll('[data-tags]').forEach(function(it){
        var ok=f==='all'||(' '+it.getAttribute('data-tags')+' ').indexOf(' '+f+' ')>-1;
        it.hidden=!ok;
      });
    });
  });

  // חיפוש יעד בעמוד הבית
  var sf=document.getElementById('searchform');
  if(sf){sf.addEventListener('submit',function(e){
    e.preventDefault();var q=(document.getElementById('q').value||'').trim().toLowerCase();if(!q)return;
    var hit=(window.KT_DEST||[]).find(function(d){return d.name.indexOf(q)>-1||d.en.toLowerCase().indexOf(q)>-1});
    if(hit)location.href=sf.getAttribute('data-base')+'/d/'+hit.slug+'/';
    else alert('לא מצאנו יעד בשם הזה. נסו: בנגקוק, קוסמוי, פוקט, צ\'יאנג מאי');
  });}

  // זמני שבת מ-Hebcal
  function fmt(iso){return iso.slice(11,16)}
  document.querySelectorAll('[data-shabbat]').forEach(function(el){
    var p=el.getAttribute('data-shabbat').split(',');
    var u='https://www.hebcal.com/shabbat?cfg=json&geo=pos&M=on&lg=he-x-NoNikud&tzid=Asia/Bangkok&latitude='+p[0]+'&longitude='+p[1];
    fetch(u).then(function(r){return r.json()}).then(function(j){
      var c=j.items.find(function(i){return i.category==='candles'}),h=j.items.find(function(i){return i.category==='havdalah'}),pa=j.items.find(function(i){return i.category==='parashat'});
      el.querySelector('.sh-par').textContent=pa?(pa.hebrew||pa.title):'';
      el.querySelector('.sh-in').textContent=c?fmt(c.date):'-';
      el.querySelector('.sh-out').textContent=h?fmt(h.date):'-';
    }).catch(function(){el.querySelector('.sh-par').textContent='לא הצלחנו לטעון את הזמנים כרגע'});
  });
})();
