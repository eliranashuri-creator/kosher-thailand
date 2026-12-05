(function(){
  var D=window.KT_DATA;if(!D)return;
  var form=document.getElementById('guideform'),out=document.getElementById('booklet'),actions=document.getElementById('bk-actions');
  var LV={mehadrin:'מהדרין - חב״ד',igud:'איגוד הרבנים',verify:'לאימות'};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function heDate(iso){var d=new Date(iso.slice(0,10)+'T12:00:00');return d.toLocaleDateString('he-IL',{weekday:'long',day:'numeric',month:'long'})}

  form.addEventListener('submit',function(e){
    e.preventDefault();
    var picked=[].slice.call(form.querySelectorAll('input[name=dest]:checked')).map(function(i){return i.value});
    if(!picked.length){alert('בחרו לפחות יעד אחד');return}
    var start=form.start.value,end=form.end.value,onlyMeh=form.meh.checked;
    out.innerHTML='<div class="bk-page"><p>מכינים את המדריך...</p></div>';
    var dests=D.dests.filter(function(d){return picked.indexOf(d.slug)>-1});
    Promise.all(dests.map(function(d){
      if(!start||!end)return Promise.resolve([]);
      var u='https://www.hebcal.com/hebcal?v=1&cfg=json&geo=pos&maj=on&c=on&s=on&M=on&lg=he-x-NoNikud&tzid=Asia/Bangkok&latitude='+d.lat+'&longitude='+d.lon+'&start='+start+'&end='+end;
      return fetch(u).then(function(r){return r.json()}).then(function(j){return j.items||[]}).catch(function(){return []});
    })).then(function(cals){
      var h='<div class="bk-page"><div class="eyebrow">תאילנד כשרה · המדריך האישי</div><h2>הטיול שלי לתאילנד</h2>';
      h+='<p>'+(start&&end?('מ-'+esc(heDate(start))+' עד '+esc(heDate(end))+' · '):'')+dests.map(function(d){return esc(d.name)}).join(' · ')+'</p>';
      h+='<p class="muted" style="font-size:13px">מידע מעודכן ל-'+esc(D.updated)+'. יש לוודא תעודת כשרות במקום. מספרי חירום: משטרת התיירים 1155.</p></div>';
      dests.forEach(function(d,i){
        var food=D.food.filter(function(f){return f.dest===d.slug&&(!onlyMeh||f.level==='mehadrin')});
        var ch=D.chabad.filter(function(c){return c.dest===d.slug});
        var ht=D.hotels.filter(function(x){return x.dest===d.slug});
        h+='<div class="bk-page"><div class="eyebrow">'+esc(d.regionName)+'</div><h2>'+esc(d.name)+'</h2>';
        ch.forEach(function(c){h+='<h3 style="margin-top:14px">'+esc(c.name)+'</h3><p style="margin:2px 0">'+esc(c.rabbi||'')+' · '+esc(c.addr)+(c.phone?' · '+esc(c.phone):'')+'</p><p style="margin:2px 0;font-size:14px">'+c.services.map(esc).join(' · ')+'</p>'});
        var items=cals[i].filter(function(x){return x.category==='candles'||x.category==='havdalah'||x.category==='holiday'||x.category==='parashat'});
        if(items.length){h+='<h3 style="margin-top:14px">שבתות וחגים בזמן שלכם כאן</h3><ul>';items.forEach(function(x){h+='<li>'+esc(heDate(x.date))+' - '+esc(x.hebrew||x.title)+(x.date.length>10?' '+x.date.slice(11,16):'')+'</li>'});h+='</ul>'}
        if(food.length){h+='<h3 style="margin-top:14px">אוכל כשר</h3><ul>';food.forEach(function(f){h+='<li><b>'+esc(f.name)+'</b> - '+esc(f.kind)+' · '+esc(LV[f.level]||'')+(f.hours?' · '+esc(f.hours):'')+(f.phone?' · '+esc(f.phone):'')+'</li>'});h+='</ul>'}
        if(ht.length){h+='<h3 style="margin-top:14px">מלונות ליד חב״ד - סרקו להזמנה</h3><div class="bk-qr">';ht.forEach(function(x,k){h+='<figure><div class="qr" data-url="'+esc(window.KT_withDates?KT_withDates(x.booking,{ci:start,co:end,ad:2}):x.booking)+'"></div><figcaption><b>'+esc(x.name)+'</b><br>'+esc(x.tier)+' · '+esc(x.walk)+'</figcaption></figure>'});h+='</div>'}
        h+='</div>';
      });
      h+='<div class="bk-page"><h2>משפטים שימושיים</h2><p>להראות למוכר בשוק או בדוכן פירות:</p><p style="font-size:22px;line-height:1.7">ไม่ใส่เนื้อสัตว์ ไม่ใส่น้ำปลา ไม่ใส่หมู<br><span style="font-size:15px">בלי בשר, בלי רוטב דגים, בלי חזיר</span></p><p class="muted" style="font-size:13px">פירות חתוכים טריים מותרים לפי חב״ד תאילנד. מוצרים ארוזים - לפי סמל כשרות או רשימת Thai Kashrut.</p></div>';
      out.innerHTML=h;
      out.querySelectorAll('.qr').forEach(function(el){try{new QRCode(el,{text:el.getAttribute('data-url'),width:110,height:110,correctLevel:QRCode.CorrectLevel.M})}catch(e){}});
      actions.hidden=false;
      out.scrollIntoView({behavior:'smooth'});
    });
  });

  document.getElementById('dl').addEventListener('click',function(){
    if(window.html2pdf){html2pdf().set({margin:8,filename:'tailand-kasher-hamadrich-sheli.pdf',html2canvas:{scale:2},jsPDF:{format:'a4'},pagebreak:{mode:['css'],after:'.bk-page'}}).from(out).save()}
    else window.print();
  });
  document.getElementById('pr').addEventListener('click',function(){window.print()});
})();
