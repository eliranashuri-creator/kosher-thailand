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

  // הצג עוד ברשימת האוכל; בחירת מסנן פותחת את כל הרשימה
  document.querySelectorAll('[data-more]').forEach(function(b){
    var t=document.querySelector(b.getAttribute('data-more'));
    b.addEventListener('click',function(){t.classList.add('open');b.hidden=true});
  });
  document.querySelectorAll('[data-chips]').forEach(function(bar){
    bar.addEventListener('click',function(e){var c=e.target.closest('.chip');if(!c)return;var t=document.querySelector(bar.getAttribute('data-chips'));
      if(c.getAttribute('data-f')!=='all'&&t){t.classList.add('open');var m=document.querySelector('[data-more="'+bar.getAttribute('data-chips')+'"]');if(m)m.hidden=true}});
  });

  // חיפוש יעד בעמוד הבית
  var sf=document.getElementById('searchform');
  if(sf){sf.addEventListener('submit',function(e){
    e.preventDefault();var q=(document.getElementById('q').value||'').trim().toLowerCase();if(!q)return;
    var hit=(window.KT_DEST||[]).find(function(d){return d.name.indexOf(q)>-1||d.en.toLowerCase().indexOf(q)>-1});
    if(hit)location.href=sf.getAttribute('data-base')+'/d/'+hit.slug+'/';
    else alert('לא מצאנו יעד בשם הזה. נסו: בנגקוק, קוסמוי, פוקט, צ\'יאנג מאי');
  });}

  // תאריכים: נבחרים אצלנו ומוצמדים לכל קישור Booking / Agoda, כדי שנקודת החיפוש ליד חב"ד לא תאבד
  var DK='kt_dates';
  function getD(){try{return JSON.parse(localStorage.getItem(DK)||'null')}catch(e){return null}}
  function setD(v){try{localStorage.setItem(DK,JSON.stringify(v))}catch(e){}}
  function nights(a,b){return Math.round((new Date(b)-new Date(a))/864e5)}
  window.KT_withDates=function(href,dd){
    dd=dd||getD();if(!dd||!dd.ci||!dd.co||nights(dd.ci,dd.co)<1)return href;
    var u;try{u=new URL(href)}catch(e){return href}
    var ad=String(dd.ad||2);
    if(/booking\.com$/.test(u.hostname)){
      u.searchParams.set('checkin',dd.ci);u.searchParams.set('checkout',dd.co);
      u.searchParams.set('group_adults',ad);u.searchParams.set('no_rooms','1');u.searchParams.set('group_children','0');
    }else if(/agoda\.com$/.test(u.hostname)){
      u.searchParams.set('checkIn',dd.ci);u.searchParams.set('los',String(nights(dd.ci,dd.co)));
      u.searchParams.set('adults',ad);u.searchParams.set('rooms','1');
    }else return href;
    return u.toString();
  };
  var today=new Date().toISOString().slice(0,10);
  document.querySelectorAll('[data-dates]').forEach(function(bar){
    var ci=bar.querySelector('[name=ci]'),co=bar.querySelector('[name=co]'),ad=bar.querySelector('[name=ad]'),msg=bar.querySelector('.dmsg');
    var d=getD();if(d){ci.value=d.ci||'';co.value=d.co||'';if(d.ad)ad.value=d.ad}
    ci.min=today;co.min=ci.value||today;
    function upd(){
      co.min=ci.value||today;
      if(ci.value&&(!co.value||co.value<=ci.value)){var t=new Date(ci.value);t.setDate(t.getDate()+3);co.value=t.toISOString().slice(0,10)}
      var v={ci:ci.value,co:co.value,ad:ad.value};setD(v);
      var n=v.ci&&v.co?nights(v.ci,v.co):0;
      msg.textContent=n>0?('מעולה. כל כפתורי ההזמנה בעמוד ייפתחו על '+n+' לילות, '+v.ad+' מבוגרים, בלי לאבד את המיקום ליד חב"ד.'):'בוחרים כאן תאריכים, וכל כפתורי ההזמנה נפתחים ישר עליהם - בלי לשנות תאריכים באתר ההזמנה ולאבד את המיקום ליד חב"ד.';
      bar.classList.toggle('set',n>0);
    }
    [ci,co,ad].forEach(function(el){el.addEventListener('change',upd)});upd();
  });
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href*="booking.com"],a[href*="agoda.com"]');
    if(a){a.href=window.KT_withDates(a.href)}
  },true);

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
