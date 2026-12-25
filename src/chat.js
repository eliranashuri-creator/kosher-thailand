// חלון הצ'אט. נטען רק אחרי לחיצה על הכפתור. הגדרות: window.KCHAT = {api, key}
(function(){
  if(window.KChat)return;
  var C=window.KCHAT||{},L=document.documentElement.lang||'he',I={he:0,en:1,fr:2}[L]||0,T=function(a){return a[I]};
  var X={
    t:['העוזר של KohSher','KohSher assistant','Assistant KohSher'],
    note:["עוזר AI, וייתכנו טעויות. השאלות נשמרות בלי שם כדי לשפר את האתר. נא לא לכתוב פרטים אישיים. חלק מהקישורים הם קישורי שותפים.",'An AI assistant that can make mistakes. Questions are saved without a name to improve the site. Please do not share personal details. Some links are affiliate links.','Un assistant IA, qui peut se tromper. Les questions sont conservées sans nom pour améliorer le site. Merci de ne pas écrire de données personnelles. Certains liens sont affiliés.'],
    more:['מדיניות פרטיות','Privacy policy','Politique de confidentialité'],
    hi:['שלום, אפשר לשאול אותי כל דבר על טיול כשר בתאילנד.','Hello, ask me anything about kosher travel in Thailand.','Bonjour, posez-moi toutes vos questions sur un voyage casher en Thaïlande.'],
    hid:['שלום, מתכננים את {d}? אשמח לעזור.','Hello, planning {d}? Happy to help.','Bonjour, vous préparez {d} ? Je serai ravi de vous aider.'],
    ph:['כתבו שאלה','Write a question','Écrivez une question'],send:['שליחה','Send','Envoyer'],close:['סגירת הצ\'אט','Close chat','Fermer la conversation'],fresh:['שיחה חדשה','New chat','Nouvelle conversation'],
    wait:['כותב תשובה','Writing an answer','Rédaction de la réponse'],you:['אתם','You','Vous'],me:['העוזר','Assistant','Assistant'],
    fail:['אין חיבור כרגע. נסו שוב בעוד רגע.','No connection right now. Please try again in a moment.','Pas de connexion pour le moment. Réessayez dans un instant.'],
    check:['לא הצלחנו לאמת את החיבור. רעננו את הדף ונסו שוב.','We could not verify the connection. Refresh the page and try again.','La connexion n\'a pas pu être vérifiée. Actualisez la page et réessayez.'],
    aff:['קישור שותפים','Affiliate link','Lien affilié'],src:['לדף המלא','Full page','Page complète'],nav:['ניווט','Directions','Itinéraire'],wa:['שליחת סיכום בוואטסאפ','Send summary on WhatsApp','Envoyer le résumé sur WhatsApp'],
    sum:['סיכום הטיול שלנו מ-KohSher','Our trip summary from KohSher','Résumé de notre voyage, KohSher'],dates:['תאריכים','Dates','Dates'],
    book:['מחיר וזמינות','Price and availability','Prix et disponibilité'],page:['פרטים','Details','Détails'],ticket:['מחיר ושעות','Price and times','Prix et horaires'],
    left:['נשארו {n} שאלות בשיחה','{n} questions left in this chat','Encore {n} questions dans cette conversation'],
    many:['לרשימת הסיורים באזור','Tours in this area','Excursions dans le secteur'],manyNote:['נפתחת רשימה של כמה סיורים שקשורים לאזור, לא סיור אחד.','Opens a list of several tours in the area, not a single tour.','Ouvre une liste de plusieurs excursions dans le secteur, pas une seule.'],
    go:{transfer:['למחירי ההסעות','Transfer prices','Prix des transferts'],car:['לרכבים ולמחירים','Cars and prices','Voitures et prix'],bike:['לקטנועים ולמחירים','Scooters and prices','Scooters et prix'],flight:['להשוואת טיסות','Compare flights','Comparer les vols'],esim:['לחבילות ולמחירים','Plans and prices','Forfaits et prix']},
    near:['מלונות ליד {n}','Hotels near {n}','Hôtels près de : {n}'],list:['למלונות','See hotels','Voir les hôtels'],
    transfer:['הסעה מהשדה למלון','Airport transfer to your hotel','Transfert de l\'aéroport à l\'hôtel'],car:['השכרת רכב','Car rental','Location de voiture'],bike:['השכרת קטנוע','Scooter rental','Location de scooter'],flight:['חיפוש טיסה','Flight search','Recherche de vol'],esim:['סים לתאילנד (eSIM)','eSIM for Thailand','eSIM pour la Thaïlande'],
    lv:{mehadrin:['מהדרין','Mehadrin','Mehadrin'],igud:['איגוד הרבנים','Igud HaRabanim','Igoud HaRabanim'],verify:['לא אומת','Not verified','Non vérifié'],products:['מוצרים כשרים','Kosher products','Produits casher']},
    sg:[['איפה אוכלים כשר בבנגקוק?','איזה יעד מתאים למשפחה?','מה צריך לדעת לפני הטיסה?'],['Where can we eat kosher in Bangkok?','Which destination suits a family?','What should we know before flying?'],['Où manger casher à Bangkok ?','Quelle destination pour une famille ?','Que faut-il savoir avant de partir ?']],
    sd:[['איפה אוכלים כשר?','מלון קרוב לשבת','מה עושים עם ילדים?'],['Where can we eat kosher?','A hotel close by for Shabbat','What to do with kids?'],['Où manger casher ?','Un hôtel proche pour Chabbat','Que faire avec des enfants ?']]
  };
  var path=(C.path||location.pathname).replace(/^\/kosher-thailand/,''),D=null,DN=(window.KT_DEST||[]);
  DN.forEach(function(d){if(path.indexOf('/'+d.slug+'/')>-1)D=d});
  function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=nb(x);return e}
  function store(k,v){try{if(v===undefined)return JSON.parse(sessionStorage.getItem(k)||'null');if(v===null)sessionStorage.removeItem(k);else sessionStorage.setItem(k,JSON.stringify(v))}catch(e){return null}}
  function vid(){try{var v=localStorage.getItem('kc_vid');if(!v){v=(Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2)).slice(0,16);localStorage.setItem('kc_vid',v)}return v}catch(e){return'novisitorid'}}
  function dates(){try{var d=JSON.parse(localStorage.getItem('kt_dates')||'null');return d&&d.ci&&d.co?d:null}catch(e){return null}}
  var st=store('kc')||{m:[],s:null,id:''},busy=false,panel,log,form,inp,btn=document.querySelector('.kc-btn'),last;
  function nb(s){return L==='fr'?String(s).replace(/ ([?!:;])/g,'\u00a0$1'):s}
  function fill(s,o){return s.replace(/\{(\w)\}/g,function(_,k){return o[k]})}
  function destName(){return D?(I?D.en:D.name):''}

  function out(a,c){ // קישור הזמנה: העטיפה והתאריכים כמו בשאר האתר
    a.target='_blank';a.rel='sponsored nofollow noopener';
    if(c.bk){var w='https://www.stay22.com/allez/booking?aid=kosherguides&campaign=kohsher-chat&lang='+L+'&link={url}',d=dates();a.setAttribute('data-raw',c.bk);a.setAttribute('data-wrap',w);
      a.href=w.replace('{url}',encodeURIComponent(window.KT_withDates?window.KT_withDates(c.bk,d):c.bk))+(d?'&checkin='+d.ci+'&checkout='+d.co+'&adults='+(d.ad||2):'')}
    else if(c.fly){a.href=c.x;a.setAttribute('data-fly',c.fly);a.setAttribute('data-tpl',c.tpl)}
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
  function text(box,s){ // פסקאות ורשימות בלבד, תמיד כטקסט
    var ul=null;String(s).split(/\n+/).forEach(function(l){l=l.trim();if(!l)return;if(/^- /.test(l)){if(!ul){ul=el('ul');box.appendChild(ul)}ul.appendChild(el('li','',l.slice(2)))}else{ul=null;box.appendChild(el('p','',l))}});
  }
  function draw(m){
    var w=el('div','kc-m '+(m.r?'kc-u':'kc-a')),b=el('div','kc-b');b.dir='auto';b.appendChild(el('span','vh',(m.r?T(X.you):T(X.me))+': '));
    if(m.r)b.appendChild(el('p','',m.q));else text(b,m.say);w.appendChild(b);
    if(!m.r){
      var cs=(m.cards||[]);if(cs.length||m.offer){var u=el('ul','kc-cards');cs.forEach(function(c){u.appendChild(cardEl(c))});if(m.offer)u.appendChild(cardEl(m.offer,true));w.appendChild(u)}
      if(m.links&&m.links.length){var n=el('div','kc-links');m.links.forEach(function(l){var a=el('a','',l.t);a.href=(C.site||'')+l.u;if(C.site)a.target='_blank';n.appendChild(a)});w.appendChild(n)}
    }
    log.appendChild(w);return w;
  }
  function chips(list){old();if(!list||!list.length)return;var n=el('div','kc-chips');list.forEach(function(q){var b=el('button','',q);b.type='button';b.addEventListener('click',function(){send(q)});n.appendChild(b)});log.appendChild(n)}
  function old(){var c=log.querySelector('.kc-chips');if(c)c.remove()}
  function foot(m){
    var f=panel.querySelector('.kc-foot');f.textContent='';
    if(m&&m.left!=null&&m.left<=3&&!m.end)f.appendChild(el('span','',fill(T(X.left),{n:m.left})));
    var n=st.m.filter(function(x){return!x.r}).length;
    if(n>=2){var a=el('a','kc-wa',T(X.wa));a.href='https://wa.me/?text='+encodeURIComponent(summary());a.target='_blank';a.rel='noopener';f.appendChild(a)}
    if(n){var b=el('button','',T(X.fresh));b.type='button';b.addEventListener('click',reset);f.appendChild(b)}
    var end=!!(m&&m.end);inp.disabled=end;form.querySelector('button').disabled=end;
  }
  function summary(){ // סיכום מתוך מה שכבר הוצג, בלי קריאה נוספת ל-AI
    var o=[T(X.sum)],d=dates(),seen={};if(d)o.push(T(X.dates)+': '+d.ci.split('-').reverse().join('.')+' - '+d.co.split('-').reverse().join('.'));
    st.m.forEach(function(m){if(m.r)return;(m.cards||[]).forEach(function(c){if(seen[c.id])return;seen[c.id]=1;o.push('- '+c.n+((c.s||[])[0]?' ('+c.s[0]+')':'')+(c.u?'\n  '+(C.site||location.origin)+c.u:''))});(m.links||[]).forEach(function(l){if(seen[l.u])return;seen[l.u]=1;o.push('- '+l.t+'\n  '+(C.site||location.origin)+l.u)})});
    return o.slice(0,24).join('\n');
  }
  function save(){store('kc',{m:st.m.slice(-24),s:st.s,id:st.id})}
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
    (st.s?Promise.resolve(''):token()).then(function(ts){return post({q:q,lang:L,path:path,vid:vid(),state:st.s||undefined,ts:ts||undefined,trip:dates()||undefined})}).then(function(r){
      w.remove();if(r.state)st.s=r.state;if(r.id)st.id=r.id;
      if(r.trip&&r.trip.ci){var cur=dates()||{};if(cur.ci!==r.trip.ci||cur.co!==r.trip.co||(r.trip.ad&&String(cur.ad)!==String(r.trip.ad)))try{localStorage.setItem('kt_dates',JSON.stringify({ci:r.trip.ci,co:r.trip.co,ad:String(r.trip.ad||cur.ad||2)}))}catch(e){}}
      var m={say:r.say,cards:r.cards,offer:r.offer,links:r.links,left:r.left,end:r.end&&r.left==null||r.end};st.m.push(m);save();draw(m);chips(r.end?[]:r.ask);foot(m);down(mine);
    }).catch(function(e){w.remove();st.m.pop();draw({say:T(e.message==='check'?X.check:X.fail)});inp.value=q;down()}).then(function(){busy=false;if(matchMedia('(pointer:fine)').matches)inp.focus()});
  }
  function start(){log.textContent='';draw({say:D?fill(T(X.hid),{d:destName()}):T(X.hi)});chips(T(D?X.sd:X.sg));foot()}
  function reset(){st={m:[],s:null,id:''};store('kc',null);start();inp.disabled=false;inp.focus()}
  function size(){inp.style.height='auto';inp.style.height=Math.min(inp.scrollHeight,110)+'px'}
  function build(){
    panel=el('section','kc-panel');panel.id='kc-panel';panel.setAttribute('role','dialog');panel.setAttribute('aria-label',T(X.t));panel.hidden=true;
    var h=el('header','kc-head');h.appendChild(el('h2','',T(X.t)));var x=el('button','kc-x','×');x.type='button';x.setAttribute('aria-label',T(X.close));x.addEventListener('click',close);h.appendChild(x);
    var n=el('p','kc-note',T(X.note)+' '),p=el('a','',T(X.more));p.href=(L==='he'?'':'/'+L)+'/privacy/';n.appendChild(p);
    log=el('div','kc-log');log.setAttribute('role','log');log.setAttribute('aria-live','polite');log.tabIndex=0;log.setAttribute('aria-label',T(X.t));
    form=el('form','kc-form');inp=el('textarea');inp.rows=1;inp.maxLength=400;inp.placeholder=T(X.ph);inp.setAttribute('aria-label',T(X.ph));inp.dir='auto';inp.addEventListener('input',size);
    inp.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();send(inp.value)}});
    var s=el('button','',T(X.send));s.type='submit';form.appendChild(inp);form.appendChild(s);form.addEventListener('submit',function(e){e.preventDefault();send(inp.value)});
    [h,n,log,el('div','kc-ts'),el('div','kc-foot'),form].forEach(function(e){panel.appendChild(e)});document.body.appendChild(panel);
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!panel.hidden)close()});
    panel.addEventListener('keydown',function(e){
      if(e.key==='Tab'&&matchMedia('(max-width:640px)').matches){var f=[].filter.call(panel.querySelectorAll('a,button,textarea,[tabindex="0"]'),function(z){return!z.disabled&&z.offsetParent});var a=f[0],b=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();b.focus()}else if(!e.shiftKey&&document.activeElement===b){e.preventDefault();a.focus()}}});
    if(st.m.length){st.m.forEach(draw);foot(st.m[st.m.length-1].r?null:st.m[st.m.length-1])}else start();
  }
  // auto: נפתח לבד אחרי מעבר דף, כי השיחה הייתה פתוחה. לא מזיז את הפוקוס, וחוזר לאותה נקודה בשיחה
  function open(auto){if(!panel)build();panel.hidden=false;document.documentElement.classList.add('kc-open');btn&&btn.setAttribute('aria-expanded','true');store('kc_open',1);if(auto===true){var y=store('kc_y');y==null?down():log.scrollTop=y;return}down();(matchMedia('(pointer:fine)').matches?inp:panel.querySelector('.kc-x')).focus()}
  function close(){panel.hidden=true;store('kc_open',null);document.documentElement.classList.remove('kc-open');if(btn){btn.setAttribute('aria-expanded','false');btn.focus()}}
  window.KChat={open:function(){open()},close:close,toggle:function(){panel&&!panel.hidden?close():open()},send:send};
  if(btn)btn.addEventListener('click',window.KChat.toggle);
  addEventListener('pagehide',function(){if(panel&&!panel.hidden)store('kc_y',log.scrollTop)});
  open(C.auto);C.auto=false;
})();
