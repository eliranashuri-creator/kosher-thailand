/* רשימת ציוד כ-PDF אמיתי (A4), נבנה בדפדפן: כותרת עם לוגו, שני טורים, תיבות סימון, מספרי עמודים */
(function(){
  var btn=document.querySelector('[data-pkpdf]');if(!btn)return;
  var H=document.documentElement,L=(H.lang||'he').slice(0,2),RTL=H.dir==='rtl'||L==='he';
  function T(a,b,c){return L==='en'?b:L==='fr'?c:a}
  function load(src){return new Promise(function(ok,no){var s=document.createElement('script');s.src=src;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
  function libs(){var p=[];if(!(window.jspdf&&window.jspdf.jsPDF))p.push(load('https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js'));if(!window.html2canvas)p.push(load('https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js'));return Promise.all(p)}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  var PW=794,PH=1123,PAD=44,HEADH=150,FOOTH=54;
  function secHTML(s){
    var h=s.querySelector('h2').textContent;
    var li=[].slice.call(s.querySelectorAll('li.pk')).map(function(x){
      var b=x.querySelector('b'),sm=x.querySelector('small'),on=x.querySelector('input').checked,w=x.classList.contains('warn');
      return '<div class="pkr'+(w?' w':'')+(on?' on':'')+'"><i class="bx">'+(on?'&#10003;':'')+'</i><div><b>'+esc(b.textContent)+'</b>'+(sm?'<small>'+esc(sm.textContent)+'</small>':'')+(function(){var a=x.querySelector(':scope>a');return a?'<a class="pkl" href="'+esc(a.href)+'">'+esc(a.textContent)+' &#8599;</a>':''})()+'</div></div>'}).join('');
    var nt=s.querySelector('.note');
    return '<section class="pks"><h2>'+esc(h)+'</h2>'+li+(nt?'<p class="pkn">'+nt.innerHTML.replace(/<a [^>]*href="([^"]+)"[^>]*>/g,function(m,u){return '<a class="pkl" href="'+u+'">'}).replace(/<a class="pkl" href="([^"]+)">(.*?)<\/a>/g,'<a class="pkl" href="$1">$2 &#8599;</a>')+'</p>':'')+'</section>';
  }
  function make(){
    var secs=[].slice.call(document.querySelectorAll('.pksec')).filter(function(s){return !s.hidden});
    var title=document.querySelector('.packing h1').textContent;
    var root=document.createElement('div');root.className='pkpdf';root.setAttribute('dir',RTL?'rtl':'ltr');
    root.style.cssText='position:absolute;left:0;top:0;width:'+PW+'px;z-index:-1;pointer-events:none';
    document.body.appendChild(root);
    var pages=[];
    function newPage(first){
      var p=document.createElement('div');p.className='pkp';p.style.cssText='width:'+PW+'px;height:'+PH+'px';
      p.innerHTML=(first?'<div class="pkh"><a href="https://kohsher.com/"><img src="'+document.querySelector('.pkhead img').src+'" alt="" height="44"></a><div><h1>'+esc(title)+'</h1><p>'+esc(T('סמנו V ליד מה שכבר ארוז. כל המידע והקישורים באתר.','Tick what you have packed. Full info and links on the site.','Cochez ce qui est prêt. Infos et liens sur le site.'))+'</p></div></div>':'<div class="pkh2"><a href="https://kohsher.com/"><img src="'+document.querySelector('.pkhead img').src+'" alt="" height="26"></a></div>')+'<div class="pkc"><div class="pkcol"></div><div class="pkcol"></div></div><div class="pkf"><a href="https://kohsher.com/packing-list/">kohsher.com/packing-list</a><span class="pn"></span></div>';
      root.appendChild(p);pages.push(p);return p}
    var avail=function(p,first){return PH-(first?HEADH:60)-FOOTH-PAD};
    var cur=newPage(true);
    secs.forEach(function(s){
      var tmp=document.createElement('div');tmp.innerHTML=secHTML(s);var el=tmp.firstChild;
      function fits(p){var cols=p.querySelectorAll('.pkcol'),first=p===pages[0],lim=avail(p,first);
        var order=[].slice.call(cols).sort(function(a,b){return a.offsetHeight-b.offsetHeight});
        for(var i=0;i<order.length;i++){order[i].appendChild(el);if(order[i].offsetHeight<=lim)return true;order[i].removeChild(el)}
        return false}
      if(!fits(cur)){cur=newPage(false);cur.querySelectorAll('.pkcol')[0].appendChild(el)}
    });
    pages.forEach(function(p,i){p.querySelector('.pn').textContent=(i+1)+' / '+pages.length});
    return {root:root,pages:pages};
  }
  btn.addEventListener('click',function(){
    var lbl=btn.innerHTML;btn.disabled=true;btn.textContent=T('מכינים את ה-PDF...','Preparing the PDF...','Préparation du PDF...');
    function end(){btn.disabled=false;btn.innerHTML=lbl}
    libs().then(function(){
      var m=make(),JS=window.jspdf.jsPDF,pdf=new JS({unit:'mm',format:'a4',orientation:'p',compress:true}),i=0;
      function next(){
        if(i>=m.pages.length){pdf.save(T('KohSher-rishimat-tzayid.pdf','KohSher-packing-list.pdf','KohSher-liste-bagages.pdf'));m.root.remove();end();return}
        var pg=m.pages[i];
        html2canvas(pg,{scale:2,useCORS:true,backgroundColor:'#ffffff',logging:false,windowWidth:PW}).then(function(cv){
          if(i>0)pdf.addPage('a4','p');pdf.addImage(cv.toDataURL('image/jpeg',0.9),'JPEG',0,0,210,297);
          var b=pg.getBoundingClientRect(),k=210/b.width;
          pg.querySelectorAll('a[href]').forEach(function(a){var r=a.getBoundingClientRect();if(r.width)pdf.link((r.left-b.left)*k,(r.top-b.top)*k,r.width*k,r.height*k,{url:a.href})});
          i++;next()
        }).catch(function(){m.root.remove();end();window.print()});
      }
      next();
    }).catch(function(){end();window.print()});
  });
})();
