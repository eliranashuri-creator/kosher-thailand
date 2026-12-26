(function(){
  var LG=document.documentElement.lang,EN=LG!=='he',FRL=LG==='fr',FR={" to ": " au ", " · Ambulance ": " · Ambulance ", ". Always check the kashrut certificate on site. Emergency: Tourist Police ": ". Vérifiez toujours le certificat de cacherout sur place. Urgences : police touristique ", ". The links in this file are clickable.": ". Les liens de ce fichier sont cliquables.", "/en/accessibility/": "/fr/accessibility/", "Accessibility menu": "Menu d'accessibilité", "Accessibility settings": "Réglages d'accessibilité", "Accessibility statement": "Déclaration d'accessibilité", "Accessibility": "Accessibilité", "Choose at least one destination": "Choisissez au moins une destination", "Could not load the times right now": "Impossible de charger les horaires pour le moment", "Directions": "Itinéraire", "From ": "Du ", "Grayscale": "Niveaux de gris", "Hi, I found you through KohSher.com": "Bonjour, je vous ai trouvés via KohSher.com", "High contrast": "Contraste élevé", "Highlight links": "Souligner les liens", "Hotels near Chabad - tap or scan to book": "Hôtels près du Beth Habad - touchez ou scannez pour réserver", "Information updated ": "Informations mises à jour le ", "Kashrut levels": "Niveaux de cacherout", "KohSher-my-guide.pdf": "KohSher-mon-guide.pdf", "Kosher food": "Nourriture casher", "Larger text": "Texte plus grand", "My Guide": "Mon guide", "My trip to Thailand": "Mon voyage en Thaïlande", "No destination by that name. Try: Bangkok, Koh Samui, Phuket, Chiang Mai": "Aucune destination à ce nom. Essayez : Bangkok, Koh Samui, Phuket, Chiang Mai", "No meat, no fish sauce, no pork": "Sans viande, sans sauce de poisson, sans porc", "Pick dates here and every booking button opens right on them - no need to change dates on the booking site and lose the location near Chabad.": "Choisissez vos dates ici et chaque bouton de réservation s'ouvre directement dessus - sans changer les dates sur le site de réservation ni perdre l'emplacement près du Beth Habad.", "Preparing your guide...": "Préparation de votre guide...", "Prices and booking": "Prix et réservation", "Readable font": "Police lisible", "Reset": "Réinitialiser", "Shabbat and holidays during your stay": "Chabbat et fêtes pendant votre séjour", "Shabbat times": "Horaires de Chabbat", "Show this to a market or fruit vendor:": "À montrer à un vendeur au marché ou de fruits :", "The practical Thailand guide": "Le guide pratique de la Thaïlande", "Useful phrases": "Phrases utiles", "Whole, unpeeled fruit needs no supervision. For cut fruit at a stall, ask which knife was used, or ask them to cut it in front of you. Packaged products - by a recognized kosher symbol or the Chabad Thailand list.": "Les fruits entiers non épluchés n'ont pas besoin de surveillance. Pour les fruits coupés sur un stand, demandez avec quel couteau ils ont été coupés, ou demandez de les couper devant vous. Produits emballés : selon un label casher reconnu ou la liste du Habad Thaïlande.", "s": "fr"};function T(h,e,f){return FRL?(f||FR[e]||e):EN?e:h}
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

  // מצפן עונות: סינון יעדים לפי חודש, בשילוב עם הצ'יפים
  document.querySelectorAll('[data-month]').forEach(function(sel){
    var t=document.querySelector(sel.getAttribute('data-month')),bar=document.querySelector('[data-chips="'+sel.getAttribute('data-month')+'"]'),none=document.getElementById('dnone');
    function run(){var p=bar&&bar.querySelector('.chip[aria-pressed="true"]'),f=p?p.getAttribute('data-f'):'all',m=sel.value,n=0;
      t.querySelectorAll('[data-tags]').forEach(function(it){var g=' '+it.getAttribute('data-tags')+' ';var ok=(f==='all'||g.indexOf(' '+f+' ')>-1)&&(!m||g.indexOf(' '+m+' ')>-1);it.hidden=!ok;if(ok)n++});
      if(none)none.hidden=n>0;}
    sel.addEventListener('change',run);if(bar)bar.addEventListener('click',function(e){if(e.target.closest('.chip'))run()});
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
    e.preventDefault();var q=(document.getElementById('q').value||'').trim().toLowerCase().replace(/[\u05f3\u05f4"'`\u2019]/g,'');if(!q)return;
    var base=sf.getAttribute('data-base'),AL={'koh-samui':['סמוי','samui'],'phuket':['פוקט','פטונג','patong'],'bangkok':['בנגקוק','באנגקוק','קאו סאן','סוקומוויט'],'chiang-mai':['צאנג מאי','chiang','צנג מאי','צינג מאי'],'koh-phangan':['קופנגן','קו פנגן','פנגן','phangan'],'pattaya':['פטאיה','פאטאיה','פטיה','pattaya'],'krabi':['קראבי','אאו נאנג','אונאנג','krabi'],'pai':['פאי','pai']};
    var hit=(window.KT_DEST||[]).find(function(d){var n=d.name.toLowerCase().replace(/[\u05f3\u05f4"'`\u2019]/g,''),s=[n,d.en.toLowerCase()].concat(AL[d.slug]||[]);return s.some(function(x){return x&&q.indexOf(x)>-1})});
    var sec=/אוכל|מסעד|restaurant|food|eat|manger|restaurants/.test(q)?'#food':/שבת|סעוד|shabbat|sabbath|chabbat/.test(q)?'#shabbat':/מלון|מלונות|לינה|ללון|hotel|stay|hôtel/.test(q)?'#hotels':/חבד|חב״ד|chabad|habad|synagog|בית כנסת|מקווה/.test(q)?'#chabad':/חנות|חנויות|סופר|shop|store|magasin/.test(q)?'#shops':'';
    if(hit)location.href=base+'/d/'+hit.slug+'/'+sec;
    else if(sec==='#food')location.href=base+'/blog/kosher-restaurants-thailand/';
    else if(sec==='#shabbat')location.href=base+'/shabbat/';
    else alert(T('לא מצאנו יעד בשם הזה. נסו: בנגקוק, קוסמוי, פוקט, צ\'יאנג מאי, או למשל "מסעדות כשרות בפוקט"','No destination by that name. Try: Bangkok, Koh Samui, Phuket, Chiang Mai, or e.g. "kosher restaurants in Phuket"'));
  });}

  // תאריכים: נבחרים אצלנו ומוצמדים לכל קישור Booking / Agoda, כדי שנקודת החיפוש ליד חב"ד לא תאבד
  var DK='kt_dates';
  function getD(){try{return JSON.parse(localStorage.getItem(DK)||'null')}catch(e){return null}}
  function setD(v){try{localStorage.setItem(DK,JSON.stringify(v))}catch(e){}}
  function nights(a,b){return Math.round((new Date(b)-new Date(a))/864e5)}
  window.KT_pg='-p_'+(location.pathname.replace(/^\/+|\/+$/g,'').replace(/-/g,'__').replace(/\//g,'_').replace(/[^A-Za-z0-9_]/g,'').slice(0,60)||'home');
  window.KT_s22=function(u,dd){if(!/^https:\/\/www\.booking\.com\//.test(u))return u;var x=new URL('https://www.stay22.com/allez/booking?aid=kosherguides&campaign=kohsher'+window.KT_pg);x.searchParams.set('lang',document.documentElement.lang||'he');if(dd&&dd.ci&&dd.co){x.searchParams.set('checkin',dd.ci);x.searchParams.set('checkout',dd.co);x.searchParams.set('adults',String(dd.ad||2))}x.searchParams.set('link',u);return x.toString()};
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
  // טיסות (Aviasales): בונים את החיפוש לפי התאריכים שנבחרו, או בעוד 30 יום כברירת מחדל
  function plusD(base,n){var t=base?new Date(base):new Date();t.setDate(t.getDate()+n);return t.toISOString().slice(0,10)}
  function dm(x){return x.slice(8,10)+x.slice(5,7)}
  // ברירת מחדל: בעוד 30 יום, ואם זה שישי או שבת - יום ראשון
  function def30(){var t=new Date();t.setDate(t.getDate()+30);while(t.getDay()==5||t.getDay()==6)t.setDate(t.getDate()+1);return t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2)}
  function setFly(a){
    var r=a.getAttribute('data-fly').split('-'),dd=getD()||{},ad=String(dd.ad||2);
    var ci=dd.ci&&dd.ci>=today?dd.ci:def30(),co=dd.co&&dd.co>ci?dd.co:plusD(ci,14);
    var path=r[0]+dm(ci)+r[1]+(r[2]?dm(co):'')+ad;
    a.href=a.getAttribute('data-tpl').replace('{url}',encodeURIComponent('https://www.aviasales.com/search/'+path));
  }
  function allFly(){document.querySelectorAll('a[data-fly]').forEach(setFly)}
  allFly();
  // חיפוש טיסות פנים
  document.querySelectorAll('[data-flysearch]').forEach(function(f){
    var d=f.querySelector('[name=d]');d.min=today;var dd=getD();d.value=(dd&&dd.ci&&dd.ci>=today)?dd.ci:def30();
    f.addEventListener('submit',function(ev){ev.preventDefault();var fr=f.f.value,to=f.t.value;if(fr===to)return;var dt=d.value||def30();
      var u=f.getAttribute('data-tpl').replace('{url}',encodeURIComponent('https://www.aviasales.com/search/'+fr+dm(dt)+to+f.a.value));window.open(u,'_blank','noopener')});
  });
  document.querySelectorAll('[data-dates]').forEach(function(bar){
    var ci=bar.querySelector('[name=ci]'),co=bar.querySelector('[name=co]'),ad=bar.querySelector('[name=ad]'),msg=bar.querySelector('.dmsg');
    var d=getD();if(d){ci.value=d.ci||'';co.value=d.co||'';if(d.ad)ad.value=d.ad}
    ci.min=today;co.min=ci.value||today;
    function upd(){
      co.min=ci.value||today;
      if(ci.value&&(!co.value||co.value<=ci.value)){var t=new Date(ci.value);t.setDate(t.getDate()+3);co.value=t.toISOString().slice(0,10)}
      var v={ci:ci.value,co:co.value,ad:ad.value};setD(v);
      var n=v.ci&&v.co?nights(v.ci,v.co):0;
      msg.textContent=n>0?T('מעולה. כל כפתורי ההזמנה בעמוד ייפתחו על '+n+' לילות, '+v.ad+' מבוגרים, בלי לאבד את המיקום ליד חב"ד.','Great. Every booking button on this page will open for '+n+' nights, '+v.ad+' adults, without losing the location near Chabad.','Parfait. Chaque bouton de réservation de cette page s\'ouvrira pour '+n+' nuits, '+v.ad+' adultes, sans perdre l\'emplacement près du Beth Habad.'):T('בוחרים כאן תאריכים, וכל כפתורי ההזמנה נפתחים ישר עליהם - בלי לשנות תאריכים באתר ההזמנה ולאבד את המיקום ליד חב"ד.','Pick dates here and every booking button opens right on them - no need to change dates on the booking site and lose the location near Chabad.');
      bar.classList.toggle('set',n>0);
      allFly();
    }
    [ci,co,ad].forEach(function(el){el.addEventListener('change',upd)});upd();
  });
  document.addEventListener('click',function(e){
    var f=e.target.closest&&e.target.closest('a[data-fly]');if(f){setFly(f);return}
    var a=e.target.closest&&e.target.closest('a[href*="booking.com"],a[href*="agoda.com"],a[data-raw]');
    var mp=e.target.closest&&e.target.closest('a[href*="stay22.com/embed/gm"]');if(mp){var md=getD();if(md&&md.ci&&md.co&&nights(md.ci,md.co)>0){var mx=new URL(mp.href);mx.searchParams.set('checkin',md.ci);mx.searchParams.set('checkout',md.co);mx.searchParams.set('adults',String(md.ad||2));mp.href=mx.toString()}return}
    if(!a)return;
    var raw=a.getAttribute('data-raw');
    if(raw){var w=a.getAttribute('data-wrap');a.href=w.replace('{url}',encodeURIComponent(window.KT_withDates(raw)));if(w.indexOf('stay22.com')>-1){var dd=getD();if(dd&&dd.ci&&dd.co&&nights(dd.ci,dd.co)>0){var x=new URL(a.href);x.searchParams.set('checkin',dd.ci);x.searchParams.set('checkout',dd.co);x.searchParams.set('adults',String(dd.ad||2));a.href=x.toString()}}}
    else{a.href=window.KT_withDates(a.href)}
  },true);

  // זמני שבת מ-Hebcal
  function fmt(iso){return iso.slice(11,16)}
  document.querySelectorAll('[data-shabbat]').forEach(function(el){
    var p=el.getAttribute('data-shabbat').split(',');
    var u='https://www.hebcal.com/shabbat?cfg=json&geo=pos&M=on&lg='+T('he-x-NoNikud','s')+'&tzid=Asia/Bangkok&latitude='+p[0]+'&longitude='+p[1];
    fetch(u).then(function(r){return r.json()}).then(function(j){
      var c=j.items.find(function(i){return i.category==='candles'}),h=j.items.find(function(i){return i.category==='havdalah'}),pa=j.items.find(function(i){return i.category==='parashat'});
      el.querySelector('.sh-par').textContent=pa?(EN?pa.title:(pa.hebrew||pa.title)):'';
      el.querySelector('.sh-in').textContent=c?fmt(c.date):'-';
      el.querySelector('.sh-out').textContent=h?fmt(h.date):'-';
    }).catch(function(){el.querySelector('.sh-par').textContent=T('לא הצלחנו לטעון את הזמנים כרגע','Could not load the times right now')});
  });
})();
// שעון תאילנד ומזג אוויר
(function(){
  var LG=document.documentElement.lang,FRL=LG==='fr',EN=LG!=='he';function T(h,e,f){return FRL?f:EN?e:h}
  var loc=FRL?'fr-FR':EN?'en-GB':'he-IL';
  function tick(){var t=new Date().toLocaleTimeString(loc,{timeZone:'Asia/Bangkok',hour:'2-digit',minute:'2-digit',hour12:false});document.querySelectorAll('[data-thclock]').forEach(function(el){el.textContent=t})}
  tick();setInterval(tick,30000);
  var W={0:['☀️','בהיר','Clear','Dégagé'],1:['🌤️','בהיר ברובו','Mostly clear','Plutôt dégagé'],2:['⛅','מעונן חלקית','Partly cloudy','Partiellement nuageux'],3:['☁️','מעונן','Cloudy','Nuageux'],45:['🌫️','ערפל','Fog','Brouillard'],48:['🌫️','ערפל','Fog','Brouillard'],51:['🌦️','טפטוף','Drizzle','Bruine'],53:['🌦️','טפטוף','Drizzle','Bruine'],55:['🌦️','טפטוף','Drizzle','Bruine'],61:['🌧️','גשם קל','Light rain','Pluie légère'],63:['🌧️','גשם','Rain','Pluie'],65:['🌧️','גשם כבד','Heavy rain','Forte pluie'],80:['🌦️','ממטרים','Showers','Averses'],81:['🌧️','ממטרים','Showers','Averses'],82:['⛈️','ממטרים חזקים','Heavy showers','Fortes averses'],95:['⛈️','סופת רעמים','Thunderstorm','Orage'],96:['⛈️','סופת רעמים','Thunderstorm','Orage'],99:['⛈️','סופת רעמים','Thunderstorm','Orage']};
  function wc(c){return W[c]||W[c<50?3:c<70?63:c<90?81:95]}
  document.querySelectorAll('[data-wx]').forEach(function(box){
    var p=box.getAttribute('data-wx').split(',');
    fetch('https://api.open-meteo.com/v1/forecast?latitude='+p[0]+'&longitude='+p[1]+'&current=temperature_2m,weather_code&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Asia%2FBangkok&forecast_days=5')
    .then(function(r){return r.json()}).then(function(j){
      var c=wc(j.current.weather_code);box.querySelector('.wxi').textContent=c[0];box.querySelector('.wxt').textContent=Math.round(j.current.temperature_2m)+'°';box.querySelector('.wxd').textContent=T(c[1],c[2],c[3]);
      var h='';for(var i=1;i<j.daily.time.length;i++){var k=wc(j.daily.weather_code[i]);var dn=new Date(j.daily.time[i]+'T12:00:00').toLocaleDateString(loc,{weekday:'short'});
        h+='<div class="wxday"><span>'+dn+'</span><i>'+k[0]+'</i><b>'+Math.round(j.daily.temperature_2m_max[i])+'°</b><small>'+Math.round(j.daily.temperature_2m_min[i])+'°</small>'+(j.daily.precipitation_probability_max[i]!=null?'<small class="wxr">💧'+j.daily.precipitation_probability_max[i]+'%</small>':'')+'</div>'}
      box.querySelector('.wxdays').innerHTML=h;box.classList.add('on');
    }).catch(function(){box.querySelector('.wxdays').innerHTML=''});
  });
})();
/* מפת נקודות עניין - Leaflet נטען רק כשהמפה מתקרבת למסך */
(function(){
  var maps=document.querySelectorAll('.poimap');if(!maps.length)return;
  var V='1.9.4',B='https://cdnjs.cloudflare.com/ajax/libs/leaflet/'+V+'/',loading=null;
  function lib(){if(window.L)return Promise.resolve();if(loading)return loading;
    loading=new Promise(function(ok,no){var c=document.createElement('link');c.rel='stylesheet';c.href=B+'leaflet.min.css';document.head.appendChild(c);
      var s=document.createElement('script');s.src=B+'leaflet.min.js';s.onload=ok;s.onerror=no;document.head.appendChild(s)});return loading}
  var IC={chabad:'✡',food:'🍽',shop:'🛒',hotel:'🛏',attr:'📸'};
  function draw(m){
    var box=m.querySelector('.pmbox');box.setAttribute('dir','ltr');
    var c=m.getAttribute('data-c').split(',').map(Number);
    var map=L.map(box,{scrollWheelZoom:true,tap:true}).setView(c,15);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap'}).addTo(map);
    var groups={},all=[];
    m.querySelectorAll('.pmlist li').forEach(function(li){
      var t=li.getAttribute('data-t'),ll=li.getAttribute('data-ll').split(',').map(Number);
      var ic=L.divIcon({className:'pmpin pm-'+t,html:'<i>'+IC[t]+'</i>',iconSize:[30,30],iconAnchor:[15,15],popupAnchor:[0,-14]});
      var pop=document.createElement('div');pop.className='pmpop';pop.setAttribute('dir',document.documentElement.dir||'rtl');pop.innerHTML=li.innerHTML;
      var mk=L.marker(ll,{icon:ic,title:li.querySelector('h4').textContent,zIndexOffset:t==='chabad'?1000:0}).bindPopup(pop,{maxWidth:260});
      (groups[t]=groups[t]||L.layerGroup().addTo(map)).addLayer(mk);all.push(ll);
    });
    if(all.length>1)map.fitBounds(all,{padding:[28,28],maxZoom:16});
    m.querySelectorAll('.pmk').forEach(function(b){b.addEventListener('click',function(){
      var t=b.getAttribute('data-t'),on=b.getAttribute('aria-pressed')!=='false';
      b.setAttribute('aria-pressed',on?'false':'true');if(groups[t]){on?map.removeLayer(groups[t]):groups[t].addTo(map)}
    })});
  }
  function go(m){lib().then(function(){draw(m)}).catch(function(){m.querySelector('.pmbox').style.display='none'})}
  // באנגלית ובצרפתית המפה נטענת רק אחרי לחיצה (בלי פנייה לשרתים חיצוניים לפני הסכמה)
  if(document.documentElement.lang!=='he'){maps.forEach(function(m){var box=m.querySelector('.pmbox'),b=document.createElement('button');b.type='button';b.className='btn sec2 pmload';
    b.textContent=document.documentElement.lang==='fr'?'Afficher la carte':'Show map';var n=document.createElement('p');n.className='small muted pmnote';
    n.textContent=document.documentElement.lang==='fr'?'La carte est chargée depuis OpenStreetMap et cdnjs, qui reçoivent votre adresse IP.':'The map loads from OpenStreetMap and cdnjs, which receive your IP address.';
    var w=document.createElement('div');w.className='pmgate';w.appendChild(b);w.appendChild(n);box.appendChild(w);
    b.addEventListener('click',function(){w.remove();go(m)})});return}
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){io.unobserve(en.target);go(en.target)}})},{rootMargin:'400px'});maps.forEach(function(m){io.observe(m)})}
  else maps.forEach(go);
})();

// קונספט מלונות: סינון, ומלונות נוספים מ-Stay22 רק אחרי בחירת תאריכים
(function(){
  document.querySelectorAll('.hconcept').forEach(function(w){
    var B=w.querySelectorAll('[data-hf]'),L=w.querySelectorAll('.hcl .hc'),E=w.querySelector('.hc-empty');
    B.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-hf'),n=0;
      B.forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});
      L.forEach(function(li){var ok=f==='all'||li.classList.contains(f.charAt(0)==='t'?f:'f-'+f);li.hidden=!ok;if(ok)n++});if(E)E.hidden=n>0})})
  });
  document.querySelectorAll('[data-hmore]').forEach(function(box){
    var go=box.querySelector('[data-s22go]'),res=box.querySelector('.hm-res'),fr=box.querySelector('.s22box'),msg=box.querySelector('.dmsg'),v='listview',L=document.documentElement.lang||'he';
    function val(n){var e=box.querySelector('[name='+n+']');return e?e.value:''}
    function url(){var la=+box.getAttribute('data-lat'),ln=+box.getAttribute('data-lng'),nr=val('near');if(nr){var p=nr.split(',');la=+p[0];ln=+p[1]}
      var q={aid:'kosherguides',campaign:'kohsher-list'+(window.KT_pg||''),lat:la,lng:ln,nelat:(la+.009).toFixed(5),nelng:(ln+.009).toFixed(5),swlat:(la-.009).toFixed(5),swlng:(ln-.009).toFixed(5),checkin:val('ci'),checkout:val('co'),adults:val('ad'),showhotels:'true',maincolor:'0b6e5b',hidesearchbar:'true',hidelanguage:'true',hidepriceper:'true',hidemodeswitcher:'true',viewmode:v,ljs:L==='fr'?'fr':'en'};
      if(L==='he')q.currency='ILS';if(v==='map')q.zoom=15;return 'https://www.stay22.com/embed/gm?'+new URLSearchParams(q)}
    function fit(){box.style.width='';var r=box.getBoundingClientRect(),rtl=getComputedStyle(box).direction==='rtl',room=rtl?r.right-16:innerWidth-16-r.left;box.style.width=Math.max(r.width,Math.min(1212,room))+'px'}
    function show(){var ci=val('ci'),co=val('co');if(!ci||!co||co<=ci){msg.textContent=msg.getAttribute('data-msg');box.querySelector('[name=ci]').focus();return}
      res.hidden=false;var f=document.createElement('iframe');f.title=go.getAttribute('data-title');f.referrerPolicy='strict-origin-when-cross-origin';f.src=url();fr.innerHTML='';fr.appendChild(f);fit();go.textContent=go.getAttribute('data-again');res.scrollIntoView({behavior:'smooth',block:'start'})}
    go.addEventListener('click',show);addEventListener('resize',function(){if(!res.hidden)fit()});
    box.querySelectorAll('[data-v]').forEach(function(b){b.addEventListener('click',function(){v=b.getAttribute('data-v');box.querySelectorAll('[data-v]').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});var f=fr.querySelector('iframe');if(f)f.src=url()})});
    var nr=box.querySelector('[name=near]');if(nr)nr.addEventListener('change',function(){var f=fr.querySelector('iframe');if(f)f.src=url()});
  });
})();
// לחיצה על מספר בסרגל ההליכה קופצת למלון (קיצור דרך לעכבר ולמגע; הרשימה עצמה נגישה רגיל)
document.addEventListener('click',function(e){var d=e.target.closest&&e.target.closest('.wr-dot[data-to]');if(!d)return;var t=document.getElementById(d.getAttribute('data-to'));if(t){t.scrollIntoView({behavior:'smooth',block:'center'});t.classList.add('hc-flash');setTimeout(function(){t.classList.remove('hc-flash')},1600)}});
