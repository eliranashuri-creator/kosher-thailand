(function(){
  var D=window.KT_DATA;if(!D)return;
  var LG=document.documentElement.lang,EN=LG!=='he',FRL=LG==='fr',FR={" to ": " au ", " · Ambulance ": " · Ambulance ", ". Always check the kashrut certificate on site. Emergency: Tourist Police ": ". Vérifiez toujours le certificat de cacherout sur place. Urgences : police touristique ", ". The links in this file are clickable.": ". Les liens de ce fichier sont cliquables.", "/en/accessibility/": "/fr/accessibility/", "Accessibility menu": "Menu d'accessibilité", "Accessibility settings": "Réglages d'accessibilité", "Accessibility statement": "Déclaration d'accessibilité", "Accessibility": "Accessibilité", "Choose at least one destination": "Choisissez au moins une destination", "Could not load the times right now": "Impossible de charger les horaires pour le moment", "Directions": "Itinéraire", "From ": "Du ", "Grayscale": "Niveaux de gris", "Hi, I found you through KohSher.com": "Bonjour, je vous ai trouvés via KohSher.com", "High contrast": "Contraste élevé", "Highlight links": "Souligner les liens", "Hotels near Chabad - tap or scan to book": "Hôtels près du Beth Habad - touchez ou scannez pour réserver", "Information updated ": "Informations mises à jour le ", "Kashrut levels": "Niveaux de cacherout", "KohSher-my-guide.pdf": "KohSher-mon-guide.pdf", "Kosher food": "Nourriture casher", "Larger text": "Texte plus grand", "My Guide": "Mon guide", "My trip to Thailand": "Mon voyage en Thaïlande", "No destination by that name. Try: Bangkok, Koh Samui, Phuket, Chiang Mai": "Aucune destination à ce nom. Essayez : Bangkok, Koh Samui, Phuket, Chiang Mai", "No meat, no fish sauce, no pork": "Sans viande, sans sauce de poisson, sans porc", "Pick dates here and every booking button opens right on them - no need to change dates on the booking site and lose the location near Chabad.": "Choisissez vos dates ici et chaque bouton de réservation s'ouvre directement dessus - sans changer les dates sur le site de réservation ni perdre l'emplacement près du Beth Habad.", "Preparing your guide...": "Préparation de votre guide...", "Prices and booking": "Prix et réservation", "Readable font": "Police lisible", "Reset": "Réinitialiser", "Shabbat and holidays during your stay": "Chabbat et fêtes pendant votre séjour", "Shabbat times": "Horaires de Chabbat", "Show this to a market or fruit vendor:": "À montrer à un vendeur au marché ou de fruits :", "The practical Thailand guide": "Le guide pratique de la Thaïlande", "Useful phrases": "Phrases utiles", "Whole, unpeeled fruit needs no supervision. For cut fruit at a stall, ask which knife was used, or ask them to cut it in front of you. Packaged products - by a recognized kosher symbol or the Chabad Thailand list.": "Les fruits entiers non épluchés n'ont pas besoin de surveillance. Pour les fruits coupés sur un stand, demandez avec quel couteau ils ont été coupés, ou demandez de les couper devant vous. Produits emballés : selon un label casher reconnu ou la liste du Habad Thaïlande.", "s": "fr"};function T(h,e,f){return FRL?(f||FR[e]||e):EN?e:h}
  var form=document.getElementById('guideform'),out=document.getElementById('booklet'),actions=document.getElementById('bk-actions');
  var LV=FRL?{mehadrin:'Mehadrin - Habad',igud:'Igoud HaRabanim',verify:'À vérifier'}:EN?{mehadrin:'Mehadrin - Chabad',igud:'Igud HaRabanim',verify:'Verify'}:{mehadrin:'מהדרין - חב״ד',igud:'איגוד הרבנים',verify:'לאימות'};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function digits(p){return String(p||'').replace(/[^\d+]/g,'')}
  function wa(p){var d=String(p||'').replace(/\D/g,'');return (d.indexOf('66')===0&&d.length>=11&&'689'.indexOf(d[2])>-1)?'https://wa.me/'+d+'?text='+encodeURIComponent(T('היי, הגעתי אליכם דרך אתר KohSher.com','Hi, I found you through KohSher.com')):null}
  function nav(q){return 'https://www.google.com/maps/search/?api=1&hl='+(LG==='he'?'iw':LG)+'&query='+encodeURIComponent(q)}
  function lnk(u,t){return '<a class="bk-a" href="'+esc(u)+'" target="_blank" rel="noopener">'+t+'</a>'}
  function phoneLinks(p){if(!p)return '';var w=wa(p);return ' · '+lnk('tel:'+digits(p),'<bdi dir="ltr">'+esc(p)+'</bdi>')+(w?' · '+lnk(w,'WhatsApp'):'')}
  function heDate(iso){var d=new Date(iso.slice(0,10)+'T12:00:00');return d.toLocaleDateString(FRL?'fr-FR':EN?'en-GB':'he-IL',{weekday:'long',day:'numeric',month:'long'})}

  // תאריך חזרה לא יכול להיות לפני ההגעה
  (function(){var td=new Date().toISOString().slice(0,10),s=form.start,en=form.end;s.min=td;en.min=td;
    function fix(){if(s.value){en.min=s.value;if(!en.value||en.value<s.value){var t=new Date(s.value);t.setDate(t.getDate()+7);en.value=t.toISOString().slice(0,10)}}}
    s.addEventListener('change',fix);en.addEventListener('change',function(){if(s.value&&en.value&&en.value<s.value)en.value=s.value});})();
  var ICO={pin:'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',wa:'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.3-.8-2.8-1.1-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.2 1.2z"/></svg>',tel:'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>'};
  function btn(u,t,cls,ic){return '<a class="gb '+(cls||'')+'" href="'+esc(u)+'" target="_blank" rel="noopener">'+(ic?ICO[ic]:'')+(/^\+?[\d\s()-]{7,}$/.test(t)?'<span dir="ltr" style="direction:ltr;unicode-bidi:isolate">':'<span>')+t+'</span></a>'}
  function fdate(iso){var d=new Date(iso.slice(0,10)+'T12:00:00');return d.toLocaleDateString(FRL?'fr-FR':EN?'en-GB':'he-IL',{day:'numeric',month:'numeric'})}
  function lvcls(l){return l==='mehadrin'?'m':l==='igud'?'i':'v'}
  var STATE=null;

  function collect(){
    var picked=[].slice.call(form.querySelectorAll('input[name=dest]:checked')).map(function(i){return i.value});
    if(!picked.length){alert(T('בחרו לפחות יעד אחד','Choose at least one destination'));return null}
    return {picked:picked,start:form.start.value,end:form.end.value,meh:form.meh.checked};
  }
  function load(st){
    var dests=D.dests.filter(function(d){return st.picked.indexOf(d.slug)>-1});
    return Promise.all(dests.map(function(d){
      if(!st.start||!st.end)return Promise.resolve([]);
      var u='https://www.hebcal.com/hebcal?v=1&cfg=json&geo=pos&maj=on&c=on&s=on&M=on&lg='+T('he-x-NoNikud','s','fr')+'&tzid=Asia/Bangkok&latitude='+d.lat+'&longitude='+d.lon+'&start='+st.start+'&end='+st.end;
      return fetch(u).then(function(r){return r.json()}).then(function(j){return j.items||[]}).catch(function(){return []});
    })).then(function(cals){return {dests:dests,cals:cals}});
  }
  function kitUrls(d,st){
    var K=d.kit||{},r=[];if(K.fly){var p=K.fly.split('-'),ds=st.start;var fu=K.tpl.replace('{url}',encodeURIComponent('https://www.aviasales.com/search/'+(ds?p[0]+ds.slice(8,10)+ds.slice(5,7)+p[1]+(p[2]&&st.end?st.end.slice(8,10)+st.end.slice(5,7):'')+'2':'')));r.push([fu,T('טיסה','Flight','Vol')])}
    if(K.transfer)r.push([K.transfer,T('הסעה מהשדה','Airport transfer','Transfert aéroport')]);
    if(K.bikes)r.push([K.bikes,T('השכרת קטנוע','Scooter rental','Location de scooter')]);
    if(K.esim)r.push([K.esim,'eSIM']);return r;
  }
  function printUrl(st){return location.origin+location.pathname+'?d='+st.picked.join(',')+(st.start?'&s='+st.start:'')+(st.end?'&e='+st.end:'')+(st.meh?'&m=1':'')+'&print=1'}
  var SITE='https://kohsher.com/'+(LG==='he'?'':LG+'/'),LOGO=location.origin+'/assets/logo-mark.png';
  function brand(){return '<div class="gbrand"><a href="'+SITE+'" target="_blank" rel="noopener"><img src="'+LOGO+'" alt="KohSher" width="178" height="40"></a><a class="gsite" href="'+SITE+'" target="_blank" rel="noopener">kohsher.com ←</a></div>'}
  var SUP=T('KohSher הוא אתר עצמאי וחינמי. הזמנה דרך הקישורים בחוברת מזכה אותנו בעמלה קטנה מהספק, והמחיר שלכם נשאר אותו מחיר. כך אנחנו ממשיכים לבדוק ולעדכן את המידע.','KohSher is an independent, free site. Booking through the links in this booklet earns us a small commission from the provider, and your price stays the same. That is how we keep the information checked and updated.','KohSher est un site indépendant et gratuit. Réserver via les liens de ce livret nous rapporte une petite commission du fournisseur, et votre prix reste le même. C\'est ainsi que nous continuons à vérifier et mettre à jour les informations.');
  function shabbatItems(cal){return cal.filter(function(x){return x.category==='candles'||x.category==='havdalah'||x.category==='holiday'||x.category==='parashat'})}
  function evName(x){return EN?String(x.title||'').replace(/\s*:\s*\d{1,2}[:h]\d{2}\s*([ap]m)?\s*$/i,''):(x.hebrew||x.title)}

  // ---------- גרסת מסך (נייד/מחשב) ----------
  function renderScreen(st,R){
    var first=R.dests[0];
    var h='<div class="gv">'+brand()+'<div class="gcover" style="background-image:linear-gradient(180deg,rgba(4,33,46,.15),rgba(4,33,46,.82)),url(\''+esc(first.img)+'\')"><div class="gk">KohSher · '+T('המדריך האישי','My Guide','Mon guide')+'</div><h2>'+T('הטיול שלי לתאילנד','My trip to Thailand','Mon voyage en Thaïlande')+'</h2>'
      +(st.start&&st.end?'<p>'+esc(heDate(st.start))+' - '+esc(heDate(st.end))+'</p>':'')+'<div class="gchips">'+R.dests.map(function(d){return '<a href="#g-'+d.slug+'">'+esc(d.name)+'</a>'}).join('')+'</div></div>';
    h+='<div class="gcard gnote"><b>'+T('מספרי חירום','Emergency numbers','Numéros d\'urgence')+'</b><div class="gbtns">'+btn('tel:1155',T('משטרת התיירים 1155','Tourist Police 1155','Police touristique 1155'),'',"tel")+btn('tel:1669',T('אמבולנס 1669','Ambulance 1669','Ambulance 1669'),'',"tel")+'</div><p>'+T('המידע מעודכן ל-','Information updated ','Informations mises à jour le ')+esc(D.updated)+T('. בכל מסעדה בודקים תעודת כשרות בתוקף.','. Always check for a valid kashrut certificate.','. Vérifiez toujours un certificat de cacherout valide.')+'</p><div class="gbtns">'+btn(printUrl(st),T('גרסה להדפסה עם קודי QR','Print version with QR codes','Version imprimable avec QR codes'),'alt')+'</div></div>';
    R.dests.forEach(function(d,i){
      var food=D.food.filter(function(f){return f.dest===d.slug&&(!st.meh||f.level==='mehadrin')});
      var ch=D.chabad.filter(function(c){return c.dest===d.slug});
      var ht=D.hotels.filter(function(x){return x.dest===d.slug});
      var shp=(D.shops||[]).filter(function(f){return f.dest===d.slug});
      var at=(D.attr||[]).filter(function(x){return x.dest===d.slug});
      var items=shabbatItems(R.cals[i]);
      h+='<section class="gdest" id="g-'+d.slug+'"><div class="ghero" style="background-image:linear-gradient(180deg,rgba(0,0,0,0) 40%,rgba(4,33,46,.85)),url(\''+esc(d.img)+'\')"><span>'+esc(d.regionName)+'</span><h3>'+esc(d.name)+'</h3></div>';
      ch.forEach(function(c){var w=wa(c.phone);
        h+='<div class="gcard"><div class="gk">'+T('בית חב״ד ובית כנסת','Chabad and synagogue','Beth Habad et synagogue')+'</div><h4>'+esc(c.name)+'</h4><p class="gm">'+esc(c.rabbi||'')+(c.rabbi?' · ':'')+'<bdi dir=\"ltr\" style=\"unicode-bidi:isolate;direction:ltr\">'+esc(c.addr)+'</bdi>'+'</p><div class="gtags">'+c.services.map(function(s){return '<span>'+esc(s)+'</span>'}).join('')+'</div><div class="gbtns">'+btn(nav(c.name+' '+c.addr+' '+d.en),T('ניווט','Directions','Itinéraire'),'',"pin")+(w?btn(w,T('וואטסאפ','WhatsApp','WhatsApp'),'wa',"wa"):'')+(c.phone?btn('tel:'+digits(c.phone),c.phone,'',"tel"):'')+'</div></div>'});
      if(items.length){h+='<div class="gcard"><div class="gk">'+T('שבתות וחגים בזמן שלכם כאן','Shabbat and holidays during your stay','Chabbat et fêtes pendant votre séjour')+'</div><ul class="gtl">'+items.map(function(x){return '<li><b>'+esc(fdate(x.date))+'</b><span>'+esc(evName(x))+(x.date.length>10?' · '+x.date.slice(11,16):'')+'</span></li>'}).join('')+'</ul></div>'}
      if(ht.length){h+='<h4 class="gsh">'+T('מלונות ליד חב״ד','Hotels near Chabad','Hôtels près du Beth Habad')+'</h4><div class="grail">';ht.forEach(function(x){var bu=window.KT_withDates?KT_withDates(x.booking,{ci:st.start,co:st.end,ad:2}):x.booking;bu=window.KT_s22?KT_s22(bu,{ci:st.start,co:st.end,ad:2}):bu;
        h+='<div class="gcard gimg">'+(x.img?'<div class="gph" style="background-image:url(\''+esc(x.img)+'\')"></div>':'')+'<div class="gin"><h4>'+esc(x.name)+'</h4><p class="gm">'+esc(x.tier)+' · '+esc(x.walk)+'</p>'+(x.info?'<p class="gfit">'+esc(x.info)+'</p>':'')+'<div class="gbtns">'+btn(bu,T('מחירים והזמנה','Prices and booking','Prix et réservation'),'pri')+'</div></div></div>'});h+='</div>'}
      if(food.length){h+='<h4 class="gsh">'+T('אוכל כשר','Kosher food','Nourriture casher')+'</h4><div class="ggrid">';food.forEach(function(f){var w=wa(f.phone);
        h+='<div class="gcard gsm"><div class="grow"><h4>'+esc(f.name)+'</h4><span class="glv '+lvcls(f.level)+'">'+esc(LV[f.level]||'')+'</span></div><p class="gm">'+esc(f.kind)+(f.hours?' · '+esc(f.hours):'')+'</p><div class="gbtns">'+btn(nav(f.name+' '+(f.addr||'')+' Thailand'),T('ניווט','Directions','Itinéraire'),'sm',"pin")+(w?btn(w,'WhatsApp','sm wa',"wa"):(f.phone?btn('tel:'+digits(f.phone),f.phone,'sm',"tel"):''))+'</div></div>'});h+='</div>'}
      if(shp.length){h+='<h4 class="gsh">'+T('חנויות וסופרים','Shops and supermarkets','Épiceries et supermarchés')+'</h4><div class="ggrid">';shp.forEach(function(f){h+='<div class="gcard gsm"><h4>'+esc(f.name)+'</h4><p class="gm">'+esc(f.kind)+(f.addr?' · <bdi dir="ltr" style="unicode-bidi:isolate;direction:ltr">'+esc(f.addr)+'</bdi>':'')+'</p><div class="gbtns">'+btn(nav(f.name+' '+(f.addr||'')+' Thailand'),T('ניווט','Directions','Itinéraire'),'sm',"pin")+'</div></div>'});h+='</div>'}
      if(at.length){h+='<h4 class="gsh">'+T('אטרקציות','Attractions','Attractions')+'</h4><div class="grail">';at.forEach(function(x){
        h+='<div class="gcard gimg">'+(x.img?'<div class="gph" style="background-image:url(\''+esc(x.img)+'\')"></div>':'')+'<div class="gin"><h4>'+esc(x.name)+'</h4>'+(x.time?'<p class="gm">'+esc(x.time)+'</p>':'')+(x.tip?'<p class="gfit">'+esc(x.tip)+'</p>':'')+'<div class="gbtns">'+btn(x.url,x.bk?T('כרטיסים והזמנה','Tickets and booking','Billets et réservation'):T('סיורים ב-Klook','Tours on Klook','Visites sur Klook'),x.bk?'pri':'')+'</div></div></div>'});h+='</div>'}
      var ku=kitUrls(d,st);if(ku.length){h+='<div class="gcard"><div class="gk">'+T('להזמין את הדרך','Book the journey','Réserver le trajet')+'</div><div class="gbtns">'+ku.map(function(k){return btn(k[0],k[1])}).join('')+'</div></div>'}
      h+='<div class="gbtns glink">'+btn(d.url,T('כל המידע המעודכן על '+d.name,'All the latest on '+d.name,'Toutes les infos sur '+d.name),'alt')+'</div></section>';
    });
    h+='<div class="gcard"><div class="gk">'+T('משפטים שימושיים','Useful phrases','Phrases utiles')+'</div><p>'+T('להראות למוכר בשוק או בדוכן:','Show this at a market or food stall:','À montrer au marché ou à un stand :')+'</p><p class="gthai">ไม่ใส่เนื้อสัตว์ ไม่ใส่น้ำปลา ไม่ใส่หมู</p><p class="gm">'+T('בלי בשר, בלי רוטב דגים, בלי חזיר','No meat, no fish sauce, no pork','Sans viande, sans sauce de poisson, sans porc')+'</p></div>';
    h+='<div class="gcard gend"><img src="'+LOGO+'" alt="KohSher" width="214" height="48"><p>'+T('כל המידע מתעדכן באתר: מסעדות חדשות, זמני שבת, מלונות ליד חב״ד ועוד.','Everything is kept up to date on the site: new restaurants, Shabbat times, hotels near Chabad and more.','Tout est mis à jour sur le site : nouveaux restaurants, horaires de Chabbat, hôtels près du Beth Habad et plus.')+'</p><div class="gbtns">'+btn(SITE,T('חזרה לאתר KohSher','Back to KohSher','Retour sur KohSher'))+'</div></div>';
    h+='<p class="gsup">'+SUP+'</p></div>';
    return h;
  }

  // ---------- גרסת הדפסה (A4, קודי QR) ----------
  function qr(u,cap){return '<figure class="pq"><div class="qr" data-url="'+esc(u)+'"></div><figcaption>'+cap+'</figcaption></figure>'}
  function renderPrint(st,R){
    var h='<div class="pv"><div class="pp pcover"><img class="plogo" src="'+LOGO+'" alt="KohSher" width="320" height="72"><div class="pk">KohSher · '+T('המדריך האישי','My Guide','Mon guide')+'</div><h1>'+T('הטיול שלי לתאילנד','My trip to Thailand','Mon voyage en Thaïlande')+'</h1>'
      +(st.start&&st.end?'<p class="pdates">'+esc(heDate(st.start))+' - '+esc(heDate(st.end))+'</p>':'')+'<p class="pdl">'+R.dests.map(function(d){return esc(d.name)}).join(' · ')+'</p>'
      +'<table class="pt"><tr><th>'+T('משטרת התיירים','Tourist Police','Police touristique')+'</th><td>1155</td><th>'+T('אמבולנס','Ambulance','Ambulance')+'</th><td>1669</td></tr></table>'
      +'<p class="pm">'+T('המידע מעודכן ל-','Information updated ','Informations mises à jour le ')+esc(D.updated)+T('. בכל מסעדה בודקים תעודת כשרות בתוקף. סורקים את קודי ה-QR בטלפון כדי להזמין.','. Always check for a valid kashrut certificate. Scan the QR codes with your phone to book.','. Vérifiez toujours un certificat de cacherout valide. Scannez les QR codes avec votre téléphone pour réserver.')+'</p>'
      +'<p class="pm">'+T('מהדרין - חב״ד: חלב ישראל, בשר חלק. איגוד הרבנים: מקל בחלב נכרי.','Mehadrin - Chabad: chalav Yisrael, glatt meat. Igud HaRabanim: allows chalav akum.','Mehadrin - Habad : lait Israël, viande glatt. Igoud HaRabanim : accepte le lait non surveillé.')+'</p><p class="pm psup">'+SUP+'</p>'+'<div class="psite">'+qr(SITE,'<b>kohsher.com</b><br>'+T('כל המידע המעודכן באתר','All the latest info on the site','Toutes les infos à jour sur le site'))+'</div></div>';
    R.dests.forEach(function(d,i){
      var food=D.food.filter(function(f){return f.dest===d.slug&&(!st.meh||f.level==='mehadrin')});
      var ch=D.chabad.filter(function(c){return c.dest===d.slug});
      var ht=D.hotels.filter(function(x){return x.dest===d.slug}).slice(0,8);
      var shp=(D.shops||[]).filter(function(f){return f.dest===d.slug});
      var at=(D.attr||[]).filter(function(x){return x.dest===d.slug&&x.bk}).slice(0,4);
      var items=shabbatItems(R.cals[i]);
      h+='<div class="pp"><div class="phead"><img class="pmark" src="'+LOGO+'" alt="KohSher" width="107" height="24"><span>'+esc(d.regionName)+'</span><h2>'+esc(d.name)+'</h2></div><div class="pcols"><div>';
      ch.forEach(function(c){h+='<div class="pbox"><h3>'+esc(c.name)+'</h3><p>'+esc(c.rabbi||'')+'</p><p>'+'<bdi dir=\"ltr\" style=\"unicode-bidi:isolate;direction:ltr\">'+esc(c.addr)+'</bdi>'+'</p>'+(c.phone?'<p class="pph" dir="ltr">'+esc(c.phone)+'</p>':'')+'<p class="pm">'+c.services.map(esc).join(' · ')+'</p></div>'});
      h+='</div><div>';
      if(items.length){h+='<div class="pbox"><h3>'+T('שבתות וחגים','Shabbat and holidays','Chabbat et fêtes')+'</h3><table class="pt">'+items.map(function(x){return '<tr><td>'+esc(fdate(x.date))+'</td><td>'+esc(evName(x))+'</td><td dir="ltr">'+(x.date.length>10?x.date.slice(11,16):'')+'</td></tr>'}).join('')+'</table></div>'}
      var ku=kitUrls(d,st);if(ku.length){h+='<div class="pbox"><h3>'+T('להזמין את הדרך','Book the journey','Réserver le trajet')+'</h3><div class="pqs">'+ku.slice(0,4).map(function(k){return qr(k[0],k[1])}).join('')+'</div></div>'}
      h+='</div></div>';
      if(food.length){h+='<h3 class="ph3">'+T('אוכל כשר','Kosher food','Nourriture casher')+'</h3><table class="pt pfood"><tr><th>'+T('מקום','Place','Lieu')+'</th><th>'+T('סוג','Type','Type')+'</th><th>'+T('כשרות','Kashrut','Cacherout')+'</th><th>'+T('טלפון','Phone','Téléphone')+'</th></tr>'+food.map(function(f){return '<tr><td><b>'+esc(f.name)+'</b></td><td>'+esc(f.kind)+'</td><td>'+esc(LV[f.level]||'')+'</td><td dir="ltr">'+esc(f.phone||'')+'</td></tr>'}).join('')+'</table>'}
      if(shp.length){h+='<p class="pm"><b>'+T('חנויות','Shops','Épiceries')+':</b> '+shp.map(function(f){return esc(f.name)}).join(' · ')+'</p>'}
      if(ht.length){h+='<h3 class="ph3">'+T('מלונות ליד חב״ד - סורקים להזמנה','Hotels near Chabad - scan to book','Hôtels près du Beth Habad - scannez pour réserver')+'</h3><div class="pqs">'+ht.map(function(x){var bu=window.KT_withDates?KT_withDates(x.booking,{ci:st.start,co:st.end,ad:2}):x.booking;bu=window.KT_s22?KT_s22(bu,{ci:st.start,co:st.end,ad:2}):bu;return qr(bu,'<b>'+esc(x.name)+'</b><br>'+esc(x.tier)+' · '+esc(x.walk))}).join('')+'</div>'}
      if(at.length){h+='<h3 class="ph3">'+T('אטרקציות - סורקים להזמנה','Attractions - scan to book','Attractions - scannez pour réserver')+'</h3><div class="pqs">'+at.map(function(x){return qr(x.url,'<b>'+esc(x.name)+'</b>'+(x.time?'<br>'+esc(x.time):''))}).join('')+'</div>'}
      h+='</div>';
    });
    h+='<div class="pp pfin"><h2>'+T('משפטים שימושיים','Useful phrases','Phrases utiles')+'</h2><p class="pthai">ไม่ใส่เนื้อสัตว์ ไม่ใส่น้ำปลา ไม่ใส่หมู</p><p>'+T('בלי בשר, בלי רוטב דגים, בלי חזיר','No meat, no fish sauce, no pork','Sans viande, sans sauce de poisson, sans porc')+'</p><p class="pm">'+T('פירות שלמים בקליפה לא צריכים השגחה. בפירות חתוכים שואלים באיזו סכין חתכו.','Whole, unpeeled fruit needs no supervision. For cut fruit, ask which knife was used.','Les fruits entiers non épluchés ne nécessitent pas de surveillance. Pour les fruits coupés, demandez quel couteau a servi.')+'</p><p class="pm">kohsher.com</p></div></div>';
    return h;
  }
  function makeQR(root){root.querySelectorAll('.qr').forEach(function(el){if(el.childNodes.length)return;try{new QRCode(el,{text:el.getAttribute('data-url'),width:96,height:96,correctLevel:QRCode.CorrectLevel.L})}catch(e){}})}

  function build(st,then){
    STATE=st;out.innerHTML='<div class="gcard"><p>'+T('מכינים את המדריך...','Preparing your guide...','Préparation de votre guide...')+'</p></div>';
    load(st).then(function(R){STATE.R=R;out.innerHTML=renderScreen(st,R);actions.hidden=false;if(then)then();else out.scrollIntoView({behavior:'smooth'})});
  }
  form.addEventListener('submit',function(e){e.preventDefault();var st=collect();if(st)build(st)});

  function doPrint(){
    if(!STATE||!STATE.R)return;var pv=document.getElementById('gprint');if(!pv){pv=document.createElement('div');pv.id='gprint';document.body.appendChild(pv)}
    pv.innerHTML=renderPrint(STATE,STATE.R);makeQR(pv);document.body.classList.add('gp');
    setTimeout(function(){window.print()},400);
  }
  window.addEventListener('afterprint',function(){document.body.classList.remove('gp')});
  document.getElementById('pr').addEventListener('click',doPrint);
  // PDF לנייד: עמוד לכל חלק (שער, כל יעד, סיום), גובה העמוד לפי התוכן - בלי רווחים מבוזבזים, עם קישורים לחיצים
  function makePdf(el,btn){
    var JS=window.jspdf&&window.jspdf.jsPDF;if(!JS||!window.html2canvas){window.print();return}
    var lbl=btn.innerHTML;btn.disabled=true;btn.innerHTML=T('מכינים את ה-PDF...','Preparing the PDF...','Préparation du PDF...');
    var W=430,host=document.createElement('div');host.className='gpdf';host.setAttribute('dir',document.documentElement.dir||'rtl');
    host.style.cssText='position:absolute;left:0;top:0;width:'+W+'px;z-index:-1;opacity:1;pointer-events:none';
    var cl=el.cloneNode(true);host.appendChild(cl);document.body.appendChild(host);
    var pages=[],cur=null;[].slice.call(cl.children).forEach(function(n){
      if(!cur||n.tagName==='SECTION'||(cur.sec&&n.tagName!=='SECTION')){cur={sec:n.tagName==='SECTION',el:document.createElement('div')};cur.el.className='gpage';pages.push(cur)}
      cur.el.appendChild(n)});
    pages.forEach(function(p){cl.appendChild(p.el)});
    var pdf=null,MMW=120,i=0,blh=document.body.style.lineHeight;document.body.style.lineHeight='normal';host.style.lineHeight='1.6';
    function done(){host.remove();document.body.style.lineHeight=blh;btn.disabled=false;btn.innerHTML=lbl}
    function next(){
      if(i>=pages.length){pdf.save(T('KohSher-hamadrich-sheli.pdf','KohSher-my-guide.pdf','KohSher-mon-guide.pdf'));done();return}
      var pg=pages[i++].el;
      html2canvas(pg,{scale:2,useCORS:true,backgroundColor:'#F4F6F5',logging:false,windowWidth:W+40,onclone:function(d){var st=d.createElement('style');st.textContent='img{display:inline-block!important;vertical-align:top}body{line-height:normal!important}.gpdf{line-height:1.6}';d.head.appendChild(st)}}).then(function(cv){
        var k=MMW/pg.offsetWidth,h=pg.offsetHeight*k,o=h>=MMW?'p':'l';
        if(!pdf)pdf=new JS({unit:'mm',format:[MMW,h],orientation:o,compress:true});else pdf.addPage([MMW,h],o);
        pdf.addImage(cv.toDataURL('image/jpeg',0.88),'JPEG',0,0,MMW,h);
        var b=pg.getBoundingClientRect();
        pg.querySelectorAll('a[href]').forEach(function(a){var r=a.getBoundingClientRect();if(!r.width||a.getAttribute('href').charAt(0)==='#')return;
          pdf.link((r.left-b.left)*k,(r.top-b.top)*k,r.width*k,r.height*k,{url:a.href})});
        next();
      }).catch(function(){done();window.print()});
    }
    next();
  }
  document.getElementById('dl').addEventListener('click',function(){
    var el=out.querySelector('.gv');if(!el)return;makePdf(el,this);
  });
  // פתיחה מקישור (למשל "גרסה להדפסה" מתוך ה-PDF)
  (function(){var q=new URLSearchParams(location.search),d=q.get('d');if(!d)return;
    d.split(',').forEach(function(s){var c=form.querySelector('input[name=dest][value="'+s+'"]');if(c)c.checked=true});
    if(q.get('s'))form.start.value=q.get('s');if(q.get('e'))form.end.value=q.get('e');if(q.get('m'))form.meh.checked=true;
    if(q.get('print')){var st=collect();if(st)build(st,function(){var b=document.createElement('div');b.className='gcard gprintcta';b.innerHTML='<p>'+T('גרסת ההדפסה מוכנה.','The print version is ready.','La version imprimable est prête.')+'</p><button class="btn pri" type="button">'+T('להדפסה או לשמירה כ-PDF','Print or save as PDF','Imprimer ou enregistrer en PDF')+'</button>';out.insertBefore(b,out.firstChild);b.querySelector('button').addEventListener('click',doPrint);out.scrollIntoView();setTimeout(doPrint,900)})}
  })();
})();
