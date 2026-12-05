(function(){
  var D=window.KT_DATA;if(!D)return;
  var LG=document.documentElement.lang,EN=LG!=='he',FRL=LG==='fr',FR={" to ": " au ", " · Ambulance ": " · Ambulance ", ". Always check the kashrut certificate on site. Emergency: Tourist Police ": ". Vérifiez toujours le certificat de cacherout sur place. Urgences : police touristique ", ". The links in this file are clickable.": ". Les liens de ce fichier sont cliquables.", "/en/accessibility/": "/fr/accessibility/", "Accessibility menu": "Menu d'accessibilité", "Accessibility settings": "Réglages d'accessibilité", "Accessibility statement": "Déclaration d'accessibilité", "Accessibility": "Accessibilité", "Choose at least one destination": "Choisissez au moins une destination", "Could not load the times right now": "Impossible de charger les horaires pour le moment", "Directions": "Itinéraire", "From ": "Du ", "Grayscale": "Niveaux de gris", "Hi, I found you through KohSher.com": "Bonjour, je vous ai trouvés via KohSher.com", "High contrast": "Contraste élevé", "Highlight links": "Souligner les liens", "Hotels near Chabad - tap or scan to book": "Hôtels près du Beth Habad - touchez ou scannez pour réserver", "Information updated ": "Informations mises à jour le ", "Kashrut levels": "Niveaux de cacherout", "KohSher-my-guide.pdf": "KohSher-mon-guide.pdf", "Kosher food": "Nourriture casher", "Larger text": "Texte plus grand", "My Guide": "Mon guide", "My trip to Thailand": "Mon voyage en Thaïlande", "No destination by that name. Try: Bangkok, Koh Samui, Phuket, Chiang Mai": "Aucune destination à ce nom. Essayez : Bangkok, Koh Samui, Phuket, Chiang Mai", "No meat, no fish sauce, no pork": "Sans viande, sans sauce de poisson, sans porc", "Pick dates here and every booking button opens right on them - no need to change dates on the booking site and lose the location near Chabad.": "Choisissez vos dates ici et chaque bouton de réservation s'ouvre directement dessus - sans changer les dates sur le site de réservation ni perdre l'emplacement près du Beth Habad.", "Preparing your guide...": "Préparation de votre guide...", "Prices and booking": "Prix et réservation", "Readable font": "Police lisible", "Reset": "Réinitialiser", "Shabbat and holidays during your stay": "Chabbat et fêtes pendant votre séjour", "Shabbat times": "Horaires de Chabbat", "Show this to a market or fruit vendor:": "À montrer à un vendeur au marché ou de fruits :", "The practical Thailand guide": "Le guide pratique de la Thaïlande", "Useful phrases": "Phrases utiles", "Whole, unpeeled fruit needs no supervision. For cut fruit at a stall, ask which knife was used, or ask them to cut it in front of you. Packaged products - by a recognized kosher symbol or the Chabad Thailand list.": "Les fruits entiers non épluchés n'ont pas besoin de surveillance. Pour les fruits coupés sur un stand, demandez avec quel couteau ils ont été coupés, ou demandez de les couper devant vous. Produits emballés : selon un label casher reconnu ou la liste du Habad Thaïlande.", "s": "fr"};function T(h,e,f){return FRL?(f||FR[e]||e):EN?e:h}
  var form=document.getElementById('guideform'),out=document.getElementById('booklet'),actions=document.getElementById('bk-actions');
  var LV=FRL?{mehadrin:'Mehadrin - Habad',igud:'Igoud HaRabanim',verify:'À vérifier'}:EN?{mehadrin:'Mehadrin - Chabad',igud:'Igud HaRabanim',verify:'Verify'}:{mehadrin:'מהדרין - חב״ד',igud:'איגוד הרבנים',verify:'לאימות'};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function digits(p){return String(p||'').replace(/[^\d+]/g,'')}
  function wa(p){var d=String(p||'').replace(/\D/g,'');return (d.indexOf('66')===0&&d.length>=11&&'689'.indexOf(d[2])>-1)?'https://wa.me/'+d+'?text='+encodeURIComponent(T('היי, הגעתי אליכם דרך אתר KohSher.com','Hi, I found you through KohSher.com')):null}
  function nav(q){return 'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(q)}
  function lnk(u,t){return '<a class="bk-a" href="'+esc(u)+'" target="_blank" rel="noopener">'+t+'</a>'}
  function phoneLinks(p){if(!p)return '';var w=wa(p);return ' · '+lnk('tel:'+digits(p),'<bdi dir="ltr">'+esc(p)+'</bdi>')+(w?' · '+lnk(w,'WhatsApp'):'')}
  function heDate(iso){var d=new Date(iso.slice(0,10)+'T12:00:00');return d.toLocaleDateString(FRL?'fr-FR':EN?'en-GB':'he-IL',{weekday:'long',day:'numeric',month:'long'})}

  form.addEventListener('submit',function(e){
    e.preventDefault();
    var picked=[].slice.call(form.querySelectorAll('input[name=dest]:checked')).map(function(i){return i.value});
    if(!picked.length){alert(T('בחרו לפחות יעד אחד','Choose at least one destination'));return}
    var start=form.start.value,end=form.end.value,onlyMeh=form.meh.checked;
    out.innerHTML='<div class="bk-page"><p>'+T('מכינים את המדריך...','Preparing your guide...')+'</p></div>';
    var dests=D.dests.filter(function(d){return picked.indexOf(d.slug)>-1});
    Promise.all(dests.map(function(d){
      if(!start||!end)return Promise.resolve([]);
      var u='https://www.hebcal.com/hebcal?v=1&cfg=json&geo=pos&maj=on&c=on&s=on&M=on&lg='+T('he-x-NoNikud','s')+'&tzid=Asia/Bangkok&latitude='+d.lat+'&longitude='+d.lon+'&start='+start+'&end='+end;
      return fetch(u).then(function(r){return r.json()}).then(function(j){return j.items||[]}).catch(function(){return []});
    })).then(function(cals){
      var h='<div class="bk-page"><div class="eyebrow">KohSher · '+T('המדריך האישי','My Guide')+'</div><h2>'+T('הטיול שלי לתאילנד','My trip to Thailand')+'</h2>';
      h+='<p>'+(start&&end?(T('מ-','From ')+esc(heDate(start))+T(' עד ',' to ')+esc(heDate(end))+' · '):'')+dests.map(function(d){return esc(d.name)}).join(' · ')+'</p>';
      h+='<p class="muted" style="font-size:13px">'+T('מידע מעודכן ל-','Information updated ')+esc(D.updated)+T('. יש לוודא תעודת כשרות במקום. מספרי חירום: משטרת התיירים ','. Always check the kashrut certificate on site. Emergency: Tourist Police ')+lnk('tel:1155','1155')+T(' · אמבולנס ',' · Ambulance ')+lnk('tel:1669','1669')+T('. הקישורים בקובץ לחיצים.','. The links in this file are clickable.')+'</p></div>';
      dests.forEach(function(d,i){
        var food=D.food.filter(function(f){return f.dest===d.slug&&(!onlyMeh||f.level==='mehadrin')});
        var ch=D.chabad.filter(function(c){return c.dest===d.slug});
        var ht=D.hotels.filter(function(x){return x.dest===d.slug});
        h+='<div class="bk-page"><div class="eyebrow">'+esc(d.regionName)+'</div><h2>'+esc(d.name)+'</h2><p style="margin:0;font-size:13px">'+lnk(d.url,T('כל המידע המעודכן על '+esc(d.name)+' באתר','All the latest on '+esc(d.name)+' on the site','Toutes les infos à jour sur '+esc(d.name)+' sur le site'))+'</p>';
        ch.forEach(function(c){h+='<h3 style="margin-top:14px">'+esc(c.name)+'</h3><p style="margin:2px 0">'+esc(c.rabbi||'')+(c.rabbi?' · ':'')+esc(c.addr)+' · '+lnk(nav(c.name+' '+c.addr+' '+d.en),T('ניווט','Directions'))+phoneLinks(c.phone)+'</p><p style="margin:2px 0;font-size:14px">'+c.services.map(esc).join(' · ')+'</p>'});
        var items=cals[i].filter(function(x){return x.category==='candles'||x.category==='havdalah'||x.category==='holiday'||x.category==='parashat'});
        if(items.length){h+='<h3 style="margin-top:14px">'+T('שבתות וחגים בזמן שלכם כאן','Shabbat and holidays during your stay')+'</h3><ul>';items.forEach(function(x){h+='<li>'+esc(heDate(x.date))+' - '+esc(EN?x.title:(x.hebrew||x.title))+(x.date.length>10?' '+x.date.slice(11,16):'')+'</li>'});h+='</ul>'}
        if(food.length){h+='<h3 style="margin-top:14px">'+T('אוכל כשר','Kosher food')+'</h3><ul>';food.forEach(function(f){h+='<li><b>'+esc(f.name)+'</b> - '+esc(f.kind)+' · '+esc(LV[f.level]||'')+(f.hours?' · '+esc(f.hours):'')+' · '+lnk(nav(f.name+' '+(f.addr||'')+' Thailand'),T('ניווט','Directions'))+phoneLinks(f.phone)+'</li>'});h+='</ul>'}var shp=(D.shops||[]).filter(function(f){return f.dest===d.slug});if(shp.length){h+='<h3 style="margin-top:14px">'+T('חנויות וסופרים','Shops and supermarkets','Épiceries et supermarchés')+'</h3><ul>';shp.forEach(function(f){h+='<li><b>'+esc(f.name)+'</b> - '+esc(f.kind)+' · '+esc(f.addr||'')+' · '+lnk(nav(f.name+' '+(f.addr||'')+' Thailand'),T('ניווט','Directions'))+phoneLinks(f.phone)+'</li>'});h+='</ul>'}
        if(ht.length){h+='<h3 style="margin-top:14px">'+T('מלונות ליד חב״ד - לחצו או סרקו להזמנה','Hotels near Chabad - tap or scan to book')+'</h3><div class="bk-qr">';ht.forEach(function(x,k){var bu=window.KT_withDates?KT_withDates(x.booking,{ci:start,co:end,ad:2}):x.booking;h+='<figure><a href="'+esc(bu)+'" target="_blank" rel="sponsored noopener"><div class="qr" data-url="'+esc(bu)+'"></div></a><figcaption><b>'+lnk(bu,esc(x.name))+'</b><br>'+esc(x.tier)+' · '+esc(x.walk)+'<br>'+lnk(bu,T('למחירים ולהזמנה','Prices and booking'))+'</figcaption></figure>'});h+='</div>'}
        h+='</div>';
      });
      h+='<div class="bk-page"><h2>'+T('משפטים שימושיים','Useful phrases')+'</h2><p>'+T('להראות למוכר בשוק או בדוכן פירות:','Show this to a market or fruit vendor:')+'</p><p style="font-size:22px;line-height:1.7">ไม่ใส่เนื้อสัตว์ ไม่ใส่น้ำปลา ไม่ใส่หมู<br><span style="font-size:15px">'+T('בלי בשר, בלי רוטב דגים, בלי חזיר','No meat, no fish sauce, no pork')+'</span></p><p class="muted" style="font-size:13px">'+T('פירות שלמים בקליפה לא צריכים השגחה. בפירות חתוכים בדוכן שואלים באיזו סכין חתכו, או מבקשים לחתוך מול העיניים. מוצרים ארוזים - לפי סמל כשרות מוכר או רשימת חב״ד תאילנד.','Whole, unpeeled fruit needs no supervision. For cut fruit at a stall, ask which knife was used, or ask them to cut it in front of you. Packaged products - by a recognized kosher symbol or the Chabad Thailand list.')+'</p><p style="font-size:13px">'+lnk(D.site+'/info/',T('המדריך המעשי לתאילנד','The practical Thailand guide'))+' · '+lnk(D.site+'/shabbat/',T('זמני שבת','Shabbat times'))+' · '+lnk(D.site+'/kashrut/',T('רמות כשרות','Kashrut levels'))+'</p></div>';
      out.innerHTML=h;
      out.querySelectorAll('.qr').forEach(function(el){try{new QRCode(el,{text:el.getAttribute('data-url'),width:110,height:110,correctLevel:QRCode.CorrectLevel.M})}catch(e){}});
      actions.hidden=false;
      out.scrollIntoView({behavior:'smooth'});
    });
  });

  document.getElementById('dl').addEventListener('click',function(){
    if(window.html2pdf){html2pdf().set({margin:8,filename:T('KohSher-hamadrich-sheli.pdf','KohSher-my-guide.pdf'),enableLinks:true,html2canvas:{scale:2},jsPDF:{format:'a4'},pagebreak:{mode:['css'],after:'.bk-page'}}).from(out).save()}
    else window.print();
  });
  document.getElementById('pr').addEventListener('click',function(){window.print()});
})();
