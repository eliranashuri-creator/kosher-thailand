// חלון הצ'אט. נטען רק אחרי לחיצה על הכפתור. הגדרות: window.KCHAT = {api, key}
(function(){
  if(window.KChat)return;
  var C=window.KCHAT||{},L=document.documentElement.lang||'he',I={he:0,en:1,fr:2}[L]||0,T=function(a){return a[I]};
  var X={
    t:['העוזר של KohSher','KohSher assistant','Assistant KohSher'],
    note:["עוזר AI, וייתכנו טעויות. השאלות נשלחות ל-Anthropic בארה״ב כדי לענות, ונשמרות אצלנו בלי שם עד 90 יום כדי לשפר את האתר. נא לא לכתוב פרטים אישיים או רפואיים. חלק מהקישורים הם קישורי שותפים.",'An AI assistant that can make mistakes. Questions are sent to Anthropic in the US to be answered, and we keep them without a name for up to 90 days to improve the site. Please do not share personal or medical details. Some links are affiliate links.','Un assistant IA, qui peut se tromper. Les questions sont envoyées à Anthropic aux États-Unis pour y répondre, et conservées sans nom 90 jours au plus pour améliorer le site. Merci de ne pas écrire de données personnelles ou médicales. Certains liens sont affiliés.'],
    more:['מדיניות פרטיות','Privacy policy','Politique de confidentialité'],
    note1:['עוזר AI, ייתכנו טעויות.','AI assistant, mistakes are possible.','Assistant IA, erreurs possibles.'],
    hi:['שלום, אני העוזר של KohSher. אפשר לשאול אותי הכול על טיול כשר בתאילנד: איפה אוכלים, איפה ישנים קרוב לבית חב״ד, איך עוברת שבת ומה עושים בסביבה.','Hello, I am the KohSher assistant. Ask me anything about a kosher trip to Thailand: where to eat, where to sleep near a Chabad house, how Shabbat works and what to do nearby.','Bonjour, je suis l\'assistant KohSher. Posez-moi toutes vos questions sur un voyage casher en Thaïlande : où manger, où dormir près d\'un Beth Habad, comment se passe le Chabbat et que faire aux alentours.'],
    hid:['שלום, אני העוזר של KohSher. מתכננים את {d}? אפשר לשאול אותי הכול: איפה אוכלים כשר, איפה ישנים קרוב לבית הכנסת, איך עוברת שבת ומה עושים בסביבה.','Hello, I am the KohSher assistant. Planning {d}? Ask me anything: where to eat kosher, where to sleep near the synagogue, how Shabbat works and what to do nearby.','Bonjour, je suis l\'assistant KohSher. Vous préparez {d} ? Posez-moi toutes vos questions : où manger casher, où dormir près de la synagogue, comment se passe le Chabbat et que faire aux alentours.'],
    hi2:['בסוף אפשר לשלוח לעצמכם את כל ההמלצות בוואטסאפ.','At the end you can send yourself all the tips on WhatsApp.','À la fin, vous pouvez vous envoyer toutes les recommandations sur WhatsApp.'],
    pick:['במה להתחיל?','Where shall we start?','Par quoi commencer ?'],
    ph:['כתבו שאלה','Write a question','Écrivez une question'],send:['שליחה','Send','Envoyer'],close:['סגירת הצ\'אט','Close chat','Fermer la conversation'],fresh:['שיחה חדשה','New chat','Nouvelle conversation'],
    wait:['כותב תשובה','Writing an answer','Rédaction de la réponse'],you:['אתם','You','Vous'],me:['העוזר','Assistant','Assistant'],
    fail:['אין חיבור כרגע. נסו שוב בעוד רגע.','No connection right now. Please try again in a moment.','Pas de connexion pour le moment. Réessayez dans un instant.'],
    check:['לא הצלחנו לאמת את החיבור. רעננו את הדף ונסו שוב.','We could not verify the connection. Refresh the page and try again.','La connexion n\'a pas pu être vérifiée. Actualisez la page et réessayez.'],
    aff:['קישור שותפים','Affiliate link','Lien affilié'],src:['לדף המלא','Full page','Page complète'],nav:['ניווט','Directions','Itinéraire'],wa:['שליחת הסיכום בוואטסאפ','Send the summary on WhatsApp','Envoyer le résumé sur WhatsApp'],
    waq:['רוצים את כל השיחה בוואטסאפ? {n} המלצות עם טלפונים, שעות וקישורים, וכל התשובות. לשמור לדרך או לשלוח למי שנוסע אתכם.','Want the whole chat on WhatsApp? {n} tips with phones, hours and links, and all the answers. Keep it for the road or send it to your travel partners.','Toute la conversation sur WhatsApp ? {n} recommandations avec téléphones, horaires et liens, et toutes les réponses. À garder pour la route ou à envoyer à vos compagnons de voyage.'],
    g:{hotel:['לינה','Where to sleep','Où dormir'],food:['אוכל כשר','Kosher food','Manger casher'],chabad:['בית חב״ד ובית כנסת','Chabad and synagogue','Beth Habad et synagogue'],tour:['מה עושים','What to do','Que faire'],shops:['קניות כשרות','Kosher shopping','Courses casher'],svc:['הגעה וסידורים','Transport and essentials','Transport et pratique']},
    qa:['מה שאלנו','What we asked','Nos questions'],trav:['נוסעים','Travelers','Voyageurs'],ad1:['{n} מבוגרים','{n} adults','{n} adultes'],ad0:['מבוגר אחד','1 adult','1 adulte'],kd:['ילדים בני {n}','children aged {n}','enfants de {n} ans'],map:['ניווט','Directions','Itinéraire'],info:['פרטים','Details','Détails'],
    affw:['חלק מהקישורים הם קישורי שותפים, בלי תוספת למחיר. שעות ומחירים משתנים, כדאי לוודא לפני שמגיעים.','Some links are affiliate links, at no extra cost. Hours and prices change, so check before you go.','Certains liens sont des liens d\'affiliation, sans surcoût. Horaires et prix changent : vérifiez avant de partir.'],
    keep:['כל הפרטים, והמשך התכנון','All the details, and more planning','Tous les détails, et la suite'],
    stay:['לינה קרובה ב{d}','Places to stay in {d}','Où dormir à {d}'],stayd:['לתאריכים שלכם: {a} עד {b}','For your dates: {a} to {b}','Pour vos dates : du {a} au {b}'],all:['לכל המלונות ליד {n}','All hotels near {n}','Tous les hôtels près de : {n}'],read:['לקריאה באתר:','Read more:','À lire :'],
    sum:['סיכום הטיול שלנו מ-KohSher','Our trip summary from KohSher','Résumé de notre voyage, KohSher'],dates:['תאריכים','Dates','Dates'],
    book:['מחיר וזמינות','Price and availability','Prix et disponibilité'],page:['פרטים','Details','Détails'],ticket:['מחיר ושעות','Price and times','Prix et horaires'],
    left:['נשארו {n} שאלות בשיחה','{n} questions left in this chat','Encore {n} questions dans cette conversation'],
    many:['לרשימת הסיורים באזור','Tours in this area','Excursions dans le secteur'],manyNote:['נפתחת רשימה של כמה סיורים שקשורים לאזור, לא סיור אחד.','Opens a list of several tours in the area, not a single tour.','Ouvre une liste de plusieurs excursions dans le secteur, pas une seule.'],
    go:{transfer:['למחירי ההסעות','Transfer prices','Prix des transferts'],car:['לרכבים ולמחירים','Cars and prices','Voitures et prix'],bike:['לקטנועים ולמחירים','Scooters and prices','Scooters et prix'],flight:['להשוואת טיסות','Compare flights','Comparer les vols'],esim:['לחבילות ולמחירים','Plans and prices','Forfaits et prix']},
    near:['מלונות ליד {n}','Hotels near {n}','Hôtels près de : {n}'],list:['למפת המלונות','See the hotel map','Voir la carte des hôtels'],
    transfer:['הסעה מהשדה למלון','Airport transfer to your hotel','Transfert de l\'aéroport à l\'hôtel'],car:['השכרת רכב','Car rental','Location de voiture'],bike:['השכרת קטנוע','Scooter rental','Location de scooter'],flight:['חיפוש טיסה','Flight search','Recherche de vol'],esim:['סים לתאילנד (eSIM)','eSIM for Thailand','eSIM pour la Thaïlande'],
    lv:{mehadrin:['מהדרין','Mehadrin','Mehadrin'],igud:['איגוד הרבנים','Igud HaRabanim','Igoud HaRabanim'],verify:['לא אומת','Not verified','Non vérifié'],products:['מוצרים כשרים','Kosher products','Produits casher']},
    top:[
      [['אוכל כשר ומסעדות','איפה אוכלים כשר?'],['Kosher food','Where can we eat kosher?'],['Manger casher','Où manger casher ?']],
      [['מלון ליד בית הכנסת','מלון ליד בית הכנסת'],['Hotel near the synagogue','A hotel near the synagogue'],['Hôtel près de la synagogue','Un hôtel près de la synagogue']],
      [['שבת וסעודות','איך עוברת שבת? יש סעודות?'],['Shabbat and meals','How does Shabbat work? Are there meals?'],['Chabbat et repas','Comment se passe le Chabbat ? Y a-t-il des repas ?']],
      [['אטרקציות ומה עושים','מה כדאי לעשות?'],['Things to do','What is worth doing?'],['Activités','Que faire sur place ?']],
      [['הגעה והסעות','איך מגיעים מהשדה ואיך מתניידים?'],['Getting there and around','How do we get from the airport and get around?'],['Transports','Comment venir de l\'aéroport et se déplacer ?']],
      [['ויזה, כסף וסים','מה צריך לדעת על ויזה, כסף וסים?'],['Visa, money and SIM','What should we know about visa, money and a SIM?'],['Visa, argent et SIM','Que faut-il savoir sur le visa, l\'argent et la carte SIM ?']]
    ],
    topg:[
      [['אוכל כשר ומסעדות','איפה יש אוכל כשר בתאילנד?'],['Kosher food','Where is there kosher food in Thailand?'],['Manger casher','Où manger casher en Thaïlande ?']],
      [['מלון ליד בית חב״ד','איפה כדאי לישון קרוב לבית חב״ד?'],['Hotel near Chabad','Where to stay close to a Chabad house?'],['Hôtel près du Beth Habad','Où dormir près d\'un Beth Habad ?']],
      [['לאן לטוס','איזה יעד מתאים לנו?'],['Where to go','Which destination suits us?'],['Où partir','Quelle destination nous convient ?']],
      [['שבת בתאילנד','איפה הכי נוח לעשות שבת?'],['Shabbat in Thailand','Where is Shabbat easiest?'],['Chabbat en Thaïlande','Où passer Chabbat facilement ?']],
      [['אטרקציות ומסלול','איזה מסלול מתאים לשבועיים?'],['Things to do and route','What route suits two weeks?'],['Activités et itinéraire','Quel itinéraire pour deux semaines ?']],
      [['ויזה, כסף וסים','מה צריך לדעת על ויזה, כסף וסים?'],['Visa, money and SIM','What should we know about visa, money and a SIM?'],['Visa, argent et SIM','Que faut-il savoir sur le visa, l\'argent et la carte SIM ?']]
    ]
  };
  var path=(C.path||location.pathname).replace(/^\/kosher-thailand/,''),D=null,DN=(window.KT_DEST||[]);
  DN.forEach(function(d){if(path.indexOf('/'+d.slug+'/')>-1)D=d});
  function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null){if(t==='b'){var d=document.createElement('bdi');d.textContent=nb(x);if(/[א-ת]/.test(x))d.dir='rtl';e.appendChild(d)}else e.textContent=nb(x)}if(t==='p'||t==='li'||(t==='button'&&!c)||c==='kc-w')e.dir=x!=null&&/[א-ת]/.test(x)?'rtl':'auto';return e}
  function store(k,v){try{if(v===undefined)return JSON.parse(sessionStorage.getItem(k)||'null');if(v===null)sessionStorage.removeItem(k);else sessionStorage.setItem(k,JSON.stringify(v))}catch(e){return null}}
  function vid(){try{var v=localStorage.getItem('kc_vid');if(!v){v=(Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2)).slice(0,16);localStorage.setItem('kc_vid',v)}return v}catch(e){return'novisitorid'}}
  function dates(){try{var d=JSON.parse(localStorage.getItem('kt_dates')||'null');return d&&d.ci&&d.co?d:null}catch(e){return null}}
  var st=store('kc')||{m:[],s:null,id:''},busy=false,panel,log,form,inp,btn=document.querySelector('.kc-btn'),last;
  function nb(s){return L==='fr'?String(s).replace(/ ([?!:;])/g,'\u00a0$1'):s}
  function fill(s,o){return s.replace(/\{(\w)\}/g,function(_,k){return o[k]})}
  function destName(){return D?(I?D.en:D.name):''}

  function dm(x){return +x.slice(8,10)+'.'+(+x.slice(5,7))+'.'+x.slice(0,4)}
  function kidsIn(u){var k=st.k||[];if(!k.length||!/^https:\/\/www\.booking\.com/.test(u))return u;try{var x=new URL(u);x.searchParams.set('group_children',String(k.length));x.searchParams.delete('age');k.forEach(function(n){x.searchParams.append('age',String(n))});return x.toString()}catch(e){return u}}
  function out(a,c){ // קישור הזמנה: העטיפה והתאריכים כמו בשאר האתר
    a.target='_blank';a.rel='sponsored nofollow noopener';
    if(c.bk){var w='https://www.stay22.com/allez/booking?aid=kosherguides&campaign=kohsher-chat&lang='+L+'&link={url}',d=dates();
      a.href=w.replace('{url}',encodeURIComponent(kidsIn(window.KT_withDates?window.KT_withDates(c.bk,d):c.bk)))+(d?'&checkin='+d.ci+'&checkout='+d.co+'&adults='+(d.ad||2):'')}
    else if(c.fly){a.href=c.x;a.setAttribute('data-fly',c.fly);a.setAttribute('data-tpl',c.tpl)}
    else if(c.t==='near'){var nd=dates();a.href=c.x+(nd?'&checkin='+nd.ci+'&checkout='+nd.co+'&adults='+(nd.ad||2):'')+((st.k||[]).length?'&children='+st.k.length:'')}
    else a.href=c.x;
    a.addEventListener('click',function(){ping(c.id)});
  }
  function ping(item){if(!st.id||!C.api)return;try{navigator.sendBeacon(C.api+'/click',new Blob([JSON.stringify({id:st.id,item:item})],{type:'text/plain'}))}catch(e){}}
  function cardEl(c,offer){
    var li=el('li','kc-card'+(offer?' kc-offer':'')+(c.w||c.c?' kc-tall':'')),tx=el('div','kc-ct'),act=el('div','kc-ca'),a;
    var nm=c.n||fill(T(X[c.t]||['','','']),{n:c.nm||''});tx.appendChild(el('b','',nm));
    var sub=(c.s||[]).filter(Boolean).join(' · ');if(c.lv&&X.lv[c.lv])sub=T(X.lv[c.lv])+(sub?' · '+sub:'');if(sub){var sm=el('small');sm.appendChild(el('bdi','',sub));tx.appendChild(sm)}
    if(c.w)tx.appendChild(el('span','kc-w',c.w));if(c.c)tx.appendChild(el('p','',c.c));if(c.ls)tx.appendChild(el('small','',T(X.manyNote)));
    if(c.bk||c.x){a=el('a','kc-go',c.t==='near'?T(X.list):c.t==='tour'?T(c.ls?X.many:X.ticket):X.go[c.t]?T(X.go[c.t]):T(X.book));a.setAttribute('aria-label',a.textContent+' - '+nm);out(a,c);act.appendChild(a);if(c.u&&c.t==='tour'){var d2=el('a','kc-nav',T(X.page));d2.href=(C.site||'')+c.u;if(C.site)d2.target='_blank';d2.setAttribute('aria-label',d2.textContent+' - '+nm);act.appendChild(d2)}tx.appendChild(el('small','kc-aff',T(X.aff)+(c.bk?' · Booking':c.b?' · '+c.b:'')))}
    else{if(c.u){a=el('a','kc-go',T(X.page));a.href=(C.site||'')+c.u;a.setAttribute('aria-label',a.textContent+' - '+nm);act.appendChild(a)}
      if(c.nav){a=el('a','kc-nav',T(X.nav));a.href=c.nav;a.target='_blank';a.rel='noopener';a.setAttribute('aria-label',a.textContent+' - '+nm);act.appendChild(a)}}
    li.appendChild(tx);li.appendChild(act);return li;
  }
  function rich(e,s){if(/[א-ת]/.test(s))e.dir='rtl'; // מספרי טלפון נשארים בשורה אחת ומשמאל לימין
    e.textContent='';String(s).split(/(\+?\d[\d -]{7,}\d)/).forEach(function(p,i){if(i%2){var b=el('bdi','kc-tel',p);b.dir='ltr';e.appendChild(b)}else if(p)e.appendChild(document.createTextNode(nb(p)))});return e}
  function stayBox(s,first){ // תיבת לינה
    var b=el('section','kc-stay'),d=dates(),h=el('h3','',fill(T(X.stay),{d:s.d}));b.appendChild(h);if(d)b.appendChild(el('small','',fill(T(X.stayd),{a:dm(d.ci),b:dm(d.co)})));
    var u=el('ul');(s.items||[]).forEach(function(c){var li=el('li'),t=el('div','kc-ct');t.appendChild(el('b','',c.n));if(c.w)t.appendChild(el('span','kc-w',c.w));if(c.c)t.appendChild(el('p','',c.c));li.appendChild(t);var a=el('a','kc-go',T(X.book));a.setAttribute('aria-label',a.textContent+' - '+c.n);out(a,c);li.appendChild(a);u.appendChild(li)});if(u.children.length)b.appendChild(u);
    var all=el('a','kc-nav',fill(T(X.all),{n:s.all.nm}));out(all,s.all);b.appendChild(all);b.appendChild(el('small','kc-aff',T(X.aff)+' · Booking'));return b;
  }
  function text(box,s){ // פסקאות ורשימות בלבד, תמיד כטקסט
    var ul=null;String(s).split(/\n+/).forEach(function(l){l=l.trim();if(!l)return;if(/^- /.test(l)){if(!ul){ul=el('ul');box.appendChild(ul)}ul.appendChild(rich(el('li'),l.slice(2)))}else{ul=null;box.appendChild(rich(el('p'),l))}});
  }
  function draw(m){
    var w=el('div','kc-m '+(m.r?'kc-u':'kc-a')),b=el('div','kc-b');b.dir='auto';b.appendChild(el('span','vh',(m.r?T(X.you):T(X.me))+': '));
    if(m.r)b.appendChild(el('p','',m.q));else{text(b,m.say);if(m.points&&m.points.length)text(b,m.points.map(function(x){return'- '+x}).join('\n'))}w.appendChild(b);
    if(!m.r){
      var cs=(m.cards||[]);if(cs.length||m.offer){var u=el('ul','kc-cards');cs.forEach(function(c){u.appendChild(cardEl(c,!!c.o))});if(m.offer)u.appendChild(cardEl(m.offer,true));w.appendChild(u)}
      if(m.stay)w.appendChild(stayBox(m.stay));
      if(m.links&&m.links.length){var n=el('div','kc-links');n.appendChild(el('span','',T(X.read)));m.links.forEach(function(l){var a=el('a','',l.t);a.href=(C.site||'')+l.u;if(C.site)a.target='_blank';n.appendChild(a)});w.appendChild(n)}
      if(m.wa){var wb=el('div','kc-wabox');wb.appendChild(el('p','',fill(T(X.waq),{n:m.wa})));wb.appendChild(waBtn());w.appendChild(wb)}
      if(m.question){var qb=el('div','kc-b kc-q');qb.dir='auto';qb.appendChild(rich(el('p'),m.question));w.appendChild(qb)}
    }
    log.appendChild(w);return w;
  }
  function chips(list){old();if(!list||!list.length)return;var n=el('div','kc-chips');list.forEach(function(q){var b=el('button','',q);b.type='button';b.addEventListener('click',function(){send(q)});n.appendChild(b)});log.appendChild(n)}
  function old(){var c=log.querySelector('.kc-chips');if(c)c.remove()}
  function foot(m){
    var f=panel.querySelector('.kc-foot');f.textContent='';
    if(m&&m.left!=null&&m.left<=3&&!m.end)f.appendChild(el('span','',fill(T(X.left),{n:m.left})));
    var n=st.m.filter(function(x){return!x.r}).length;
    if(saved().n>=2&&!(m&&m.wa))f.appendChild(waBtn());
    if(n){var b=el('button','',T(X.fresh));b.type='button';b.addEventListener('click',reset);f.appendChild(b)}
    var end=!!(m&&m.end);inp.disabled=end;form.querySelector('button').disabled=end;
  }
  // כל מה שהומלץ בשיחה, לפי נושא
  function saved(){var g={},n=0,seen={},ds={};st.m.forEach(function(m){if(m.r)return;(m.cards||[]).concat(m.stay?m.stay.items:[],m.offer&&m.offer.t==='tour'?[m.offer]:[]).forEach(function(c){if(seen[c.id]||!X.g[c.t])return;seen[c.id]=1;n++;ds[c.d]=1;(g[c.t]=g[c.t]||[]).push(c)})});return{g:g,n:n,d:Object.keys(ds)}}
  function svc(){var o=[],seen={};st.m.forEach(function(m){if(m.r)return;(m.cards||[]).concat(m.offer?[m.offer]:[],m.stay?[m.stay.all]:[]).forEach(function(c){if(seen[c.id]||X.g[c.t])return;seen[c.id]=1;o.push(c)})});return o}
  function gl(c){ // קישור קצר שמוביל לדף ההזמנה או לניווט
    var d=dates(),k=st.k||[],u=(C.api||'https://chat.kohsher.com')+'/g/'+L+'/'+(c.d||(D&&D.slug)||'bangkok')+'/'+c.id;
    if((c.bk||c.t==='near')&&d)u+='?ci='+d.ci+'&co='+d.co+'&a='+(d.ad||2)+(k.length?'&k='+k.join('.'):'');return u}
  function summary(){ // כל מה שדובר בשיחה, בלי קריאה נוספת ל-AI
    var s=saved(),o=['*'+T(X.sum)+'*'],d=dates(),site=C.site||location.origin,L1=L==='he'?'':'/'+L,k=st.k||[],used=0;
    if(d){o.push(T(X.dates)+': '+dm(d.ci)+' - '+dm(d.co));if(k.length||+d.ad!==2)o.push(T(X.trav)+': '+(+d.ad===1?T(X.ad0):fill(T(X.ad1),{n:d.ad||2}))+(k.length?', '+fill(T(X.kd),{n:k.join(', ')}):''))}
    var v=svc(),nr=v.filter(function(c){return c.t==='near'});v=v.filter(function(c){return c.t!=='near'});
    ['hotel','chabad','food','shops','tour'].forEach(function(t){if(!s.g[t]&&!(t==='hotel'&&nr.length))return;o.push('','*'+T(X.g[t])+'*');(s.g[t]||[]).slice(0,8).forEach(function(c){
      var x=t==='hotel'?c.w:t==='food'||t==='shops'?[(c.s||[])[0],c.lv&&X.lv[c.lv]?T(X.lv[c.lv]):'',(c.s||[])[1]].filter(Boolean).join(', '):t==='tour'?(c.s||[])[0]:'';
      o.push('','- *'+c.n+'*'+(x?': '+x:''));
      [c.t==='hotel'||c.t==='tour'?c.c:'',c.ad,c.p,c.h].forEach(function(z){if(z)o.push(z)});
      if(c.bk)o.push(T(X.book)+': '+gl(c));else if(c.x)o.push(T(c.ls?X.many:X.ticket)+': '+gl(c));else if(c.nav)o.push(T(X.map)+': '+gl(c));
      if(t==='tour'&&c.u)o.push(T(X.info)+': '+site+c.u)});if(t==='hotel')nr.slice(0,4).forEach(function(c){o.push('','- '+fill(T(X.near),{n:c.nm||''})+': '+gl(c))})});
    if(v.length){o.push('','*'+T(X.g.svc)+'*');v.slice(0,8).forEach(function(c){o.push('- '+(c.n||fill(T(X[c.t]||['','','']),{n:c.nm||''}))+': '+gl(c))})}
    var qa=[],q='';st.m.forEach(function(m){if(m.r){q=m.q;return}if(q)qa.push([q,m]);q=''});
    if(qa.length){o.push('','*'+T(X.qa)+'*');qa.forEach(function(p){var t=['','*'+p[0].replace(/\*/g,'')+'*',p[1].say].concat((p[1].points||[]).map(function(z){return'- '+z}));(p[1].links||[]).slice(0,1).forEach(function(l){t.push(l.t+': '+site+l.u)});
      var n=t.join('\n').length;if(used+n>6000)t=t.slice(0,3);used+=t.join('\n').length;o=o.concat(t)})}
    o.push('',T(X.keep)+':');(s.d.length?s.d:D?[D.slug]:[]).filter(Boolean).slice(0,4).forEach(function(z){o.push(site+L1+'/d/'+z+'/?utm_source=chat_wa')});if(!s.d.length&&!D)o.push(site+L1+'/?utm_source=chat_wa');o.push('',T(X.affw));return o.join('\n');
  }
  function waBtn(){var a=el('a','kc-wa');a.innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm5.3 12.6c-.3-.1-1.7-.8-1.9-.9-.3-.1-.5-.1-.7.1l-.9 1.1c-.2.2-.3.2-.6.1a7.6 7.6 0 01-3.8-3.3c-.3-.5.3-.5.8-1.6v-.5l-.9-2.1c-.2-.5-.4-.5-.6-.5h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.8 11.9 11.9 0 004.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4z"/></svg>';a.appendChild(el('span','',T(X.wa)));a.href='https://wa.me/?text='+encodeURIComponent(summary());a.target='_blank';a.rel='noopener';a.addEventListener('click',function(){a.href='https://wa.me/?text='+encodeURIComponent(summary());ping('whatsapp')});return a}
  function save(){store('kc',{m:st.m.slice(-24),s:st.s,id:st.id,k:st.k,w:st.w})}
  function down(e){log.scrollTop=e?Math.max(0,e.offsetTop-log.offsetTop-10):log.scrollHeight}
  function token(){return new Promise(function(ok){
    if(!C.key)return ok('');
    function go(){var h=panel.querySelector('.kc-ts');h.textContent='';window.turnstile.render(h,{sitekey:C.key,appearance:'interaction-only',callback:ok,'error-callback':function(){ok('')}})}
    if(window.turnstile)return go();
    var s=document.createElement('script');s.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';s.onload=go;s.onerror=function(){ok('')};document.head.appendChild(s)})}
  function post(b){if(C.transport)return C.transport(b);return fetch(C.api+'/chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(b)}).then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.error||r.status);return j})})}
  function send(q){
    q=(q||'').trim();if(!q||busy)return;busy=true;old();
    var me={r:1,q:q};st.m.push(me);var mine=draw(me),w=el('div','kc-m kc-a kc-wait'),b=el('div','kc-b');b.appendChild(el('span','vh',T(X.wait)));for(var i=0;i<3;i++){var d=el('i');d.setAttribute('aria-hidden','true');b.appendChild(d)}w.appendChild(b);log.appendChild(w);down();inp.value='';size();
    (st.s?Promise.resolve(''):token()).then(function(ts){return post({q:q,lang:L,path:path,vid:vid(),state:st.s||undefined,ts:ts||undefined,trip:Object.assign({},dates()||{},st.k?{kids:st.k}:{})})}).then(function(r){
      w.remove();if(r.state)st.s=r.state;if(r.id)st.id=r.id;
      if(r.trip&&r.trip.kids)st.k=r.trip.kids;
      if(r.trip&&r.trip.ci){var cur=dates()||{};if(cur.ci!==r.trip.ci||cur.co!==r.trip.co||(r.trip.ad&&String(cur.ad)!==String(r.trip.ad)))try{localStorage.setItem('kt_dates',JSON.stringify({ci:r.trip.ci,co:r.trip.co,ad:String(r.trip.ad||cur.ad||2)}))}catch(e){}}
      if(r.stay)r.stay.d=(DN.filter(function(d){return d.slug===r.stay.all.d})[0]||{})[I?'en':'name']||'';
      var m={say:r.say,points:r.points,question:r.question,stay:r.stay,cards:r.cards,offer:r.offer,links:r.links,left:r.left,end:r.end&&r.left==null||r.end};st.m.push(m);var sv=saved().n;if(sv>=3&&st.m.filter(function(x){return!x.r}).length>=2&&(!st.w||sv>=st.w+6)&&!m.question){m.wa=sv;st.w=sv}save();draw(m);panel.classList.add('kc-on');chips(r.end?[]:r.ask);foot(m);down(mine);
    }).catch(function(e){w.remove();st.m.pop();draw({say:T(e.message==='check'?X.check:X.fail)});inp.value=q;down()}).then(function(){busy=false;if(matchMedia('(pointer:fine)').matches)inp.focus()});
  }
  function start(){log.textContent='';panel.classList.remove('kc-on');draw({say:(D?fill(T(X.hid),{d:destName()}):T(X.hi))+'\n'+T(X.hi2),question:T(X.pick)});
    var g=el('div','kc-chips kc-top');(D?X.top:X.topg).forEach(function(t){var b=el('button','',T(t)[0]);b.type='button';b.addEventListener('click',function(){send(T(t)[1])});g.appendChild(b)});log.appendChild(g);foot()}
  function reset(){st={m:[],s:null,id:''};store('kc',null);start();inp.disabled=false;inp.focus()}
  function size(){inp.style.height='auto';inp.style.height=Math.min(inp.scrollHeight,110)+'px'}
  function build(){
    panel=el('section','kc-panel');panel.id='kc-panel';panel.setAttribute('role','dialog');panel.setAttribute('aria-label',T(X.t));panel.hidden=true;
    var h=el('header','kc-head');h.appendChild(el('h2','',T(X.t)));var x=el('button','kc-x','×');x.type='button';x.setAttribute('aria-label',T(X.close));x.addEventListener('click',close);h.appendChild(x);
    var n=el('p','kc-note'),p=el('a','',T(X.more));n.appendChild(el('span','kc-n1',T(X.note1)+' '));n.appendChild(el('span','kc-n2',T(X.note).replace(/^[^.]*\.\s*/,'')+' '));p.href=(L==='he'?'':'/'+L)+'/privacy/';n.appendChild(p);
    log=el('div','kc-log');log.setAttribute('role','log');log.setAttribute('aria-live','polite');log.tabIndex=0;log.setAttribute('aria-label',T(X.t));
    form=el('form','kc-form');inp=el('textarea');inp.rows=1;inp.maxLength=400;inp.placeholder=T(X.ph);inp.setAttribute('aria-label',T(X.ph));inp.dir='auto';inp.addEventListener('input',size);
    inp.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();send(inp.value)}});
    var s=el('button','',T(X.send));s.type='submit';form.appendChild(inp);form.appendChild(s);form.addEventListener('submit',function(e){e.preventDefault();send(inp.value)});
    [h,n,log,el('div','kc-ts'),el('div','kc-foot'),form].forEach(function(e){panel.appendChild(e)});document.body.appendChild(panel);
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!panel.hidden)close()});
    panel.addEventListener('keydown',function(e){
      if(e.key==='Tab'&&matchMedia('(max-width:640px)').matches){var f=[].filter.call(panel.querySelectorAll('a,button,textarea,[tabindex="0"]'),function(z){return!z.disabled&&z.offsetParent});var a=f[0],b=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();b.focus()}else if(!e.shiftKey&&document.activeElement===b){e.preventDefault();a.focus()}}});
    if(st.m.length){panel.classList.add('kc-on');st.m.forEach(draw);foot(st.m[st.m.length-1].r?null:st.m[st.m.length-1])}else start();
  }
  // auto: נפתח לבד אחרי מעבר דף, כי השיחה הייתה פתוחה. לא מזיז את הפוקוס, וחוזר לאותה נקודה בשיחה
  function open(auto){if(!panel)build();panel.hidden=false;document.documentElement.classList.add('kc-open');btn&&btn.setAttribute('aria-expanded','true');store('kc_open',1);if(auto===true){var y=store('kc_y');y==null?down():log.scrollTop=y;return}down();(matchMedia('(pointer:fine)').matches?inp:panel.querySelector('.kc-x')).focus()}
  function close(){panel.hidden=true;store('kc_open',null);document.documentElement.classList.remove('kc-open');if(btn){btn.setAttribute('aria-expanded','false');btn.focus()}}
  window.KChat={open:function(){open()},close:close,toggle:function(){panel&&!panel.hidden?close():open()},send:send};
  if(btn)btn.addEventListener('click',window.KChat.toggle);
  addEventListener('pagehide',function(){if(panel&&!panel.hidden)store('kc_y',log.scrollTop)});
  open(C.auto);C.auto=false;
})();
