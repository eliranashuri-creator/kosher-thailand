/* הסרט בדף הבית. מוריד את הווידאו רק כשמתחילים לנגן. */
(()=>{const END=56,LOOP=61.8,RATE=.8,kf=document.getElementById('kf');if(!kf)return;const slot=kf.parentNode,v=kf.querySelector('video'),im=kf.querySelector('.kf-pic img'),box=document.getElementById('kfc'),pl=document.getElementById('kfp'),fs=document.getElementById('kff'),bar=kf.querySelector('.kf-bar i');
const tall=matchMedia('(max-width:700px) and (orientation:portrait)').matches,calm=matchMedia('(prefers-reduced-motion:reduce)').matches||(navigator.connection&&navigator.connection.saveData);
const I={play:'<path d="M5 3l12 7-12 7z" fill="currentColor"/>',pause:'<path d="M5 3h4v14H5zM11 3h4v14h-4z" fill="currentColor"/>',full:'<path d="M3 7V3h4M13 3h4v4M17 13v4h-4M7 17H3v-4" fill="none" stroke="currentColor" stroke-width="2"/>',close:'<path d="M4 4l12 12M16 4L4 16" fill="none" stroke="currentColor" stroke-width="2"/>'};
const lab=(b,i,t)=>{const k=i+t;if(b.dataset.k!==k){b.dataset.k=k;b.innerHTML='<svg viewBox="0 0 20 20" aria-hidden="true">'+I[i]+'</svg><span>'+t+'</span>'}};
const LG=['en','fr'].includes(document.documentElement.lang)?document.documentElement.lang:'he';
const T={he:{play:'מסע של דקה בתאילנד',pause:'עצירה',cont:'המשך',again:'לצפות שוב',full:'מסך מלא',close:'סגירה',load:'טוען'},en:{play:'Thailand in one minute',pause:'Pause',cont:'Continue',again:'Watch again',full:'Full screen',close:'Close',load:'Loading'},fr:{play:'La Thaïlande en une minute',pause:'Pause',cont:'Reprendre',again:'Revoir',full:'Plein écran',close:'Fermer',load:'Chargement'}}[LG];
const N=kf.dataset.food,S=kf.dataset.samui;
/* זמני הכיתובים (שניות בסרט) והקישור */
const TM=[[0,2.8],[3.3,7,'/d/chiang-mai/'],[8.5,11.4],[12.6,15.2],[15.7,18.4],[18.9,21.6,'/d/bangkok/'],[22,24.7,'/shabbat/'],[25.4,28.4,'/d/pattaya/'],[29.2,30.95],[31.7,34.1],[35.1,36.9,'/d/koh-samui/'],[37.7,40.2,'/d/koh-phangan/'],[41.1,43.3,'/d/phuket/'],[44.1,46.3,'/d/krabi/'],[47.1,49.5]];
const CAP={he:[
['','הפעם הטונה נשארת בבית.',`יש בתאילנד ${N} מסעדות כשרות. ליד כל אחת תמצאו מי משגיח.`],
["צ'יאנג מאי · הצפון",'יום שלם בהרים, וארוחה חמה שמחכה בעיר.','האוויר הכי נעים בין נובמבר לפברואר. אוכל כשר יש ליד הבזאר הלילי.',"לצ'יאנג מאי"],
['מקלטי הפילים בצפון','במקלט טוב לא רוכבים על הפיל.','מאכילים אותו, הולכים לצידו ונותנים לו לקבוע את הקצב.'],
['בנגקוק','בטוקטוק סוגרים מחיר לפני שעולים.','מבקשים קאו סאן, ויורדים במרחק הליכה מארוחה כשרה.'],
["צ'יינה טאון, בנגקוק",'בערב כל העיר יוצאת לאכול.'],
['אוכל כשר בבנגקוק','גם אתם.','בשרי, חלבי, מאפייה וחנות כשרה, בקאו סאן ובסוקומוויט.','לבנגקוק'],
['שבת בתאילנד','סעודת שבת עם מאה אנשים שלא הכרתם בבוקר.','נרשמים מראש, ולא מחכים לשישי.','זמנים ומקומות'],
['פטאיה','שומרים יומיים של ים לפני הטיסה הביתה.','כשעה וחצי משדה התעופה של בנגקוק, ויש בעיר בית כנסת.','לפטאיה'],
['בדרך לאיים','כאן מתחיל החצי השני של הטיול.'],
['קוסמוי · מפרץ תאילנד','בקוסמוי לא שואלים אם יש כשר. שואלים מה בא לכם.'],
['אוכל כשר בקוסמוי',`${S} מקומות כשרים באי אחד.`,'גריל, סושי, איטלקי, חומוס ומאפיות.','לקוסמוי'],
['קופנגן · מפרץ תאילנד','רוב קופנגן ישן טוב בלילה.','מעבר למסיבות הירח המלא: מפרצים שקטים, מסעדה ומכולת כשרה.','לקופנגן'],
['פוקט · ים אנדמן','ערב אחד מוותרים על החוף.','העיר העתיקה יפה במיוחד אחרי השקיעה. ארוחה כשרה מחכה בפטונג.','לפוקט'],
['קראבי · ים אנדמן','לחוף הזה אין כביש.','לריילי מגיעים רק בסירה. ההיצע הכשר בקראבי קטן, אז מתארגנים לפני.','לקראבי'],
['','עכשיו נשאר לבחור לאן.']],
en:[
['','This time, the tuna stays home.',`Thailand has ${N} kosher places to eat. Next to each one, you'll see who certifies it.`],
['Chiang Mai · The North','A full day in the mountains, and a hot meal waiting in town.','The air is best from November to February. There is kosher food by the Night Bazaar.','Chiang Mai'],
['Elephant sanctuaries in the North','At a good sanctuary, nobody rides the elephant.','You feed it, walk beside it, and let it set the pace.'],
['Bangkok','Agree on the tuk-tuk fare before you get in.','Ask for Khao San, and get off within walking distance of a kosher meal.'],
['Chinatown, Bangkok','In the evening, the whole city goes out to eat.'],
['Kosher food in Bangkok','So do you.','Meat, dairy, a bakery and a kosher shop, in Khao San and Sukhumvit.','Bangkok'],
['Shabbat in Thailand',"Shabbat dinner with a hundred people you hadn't met that morning.","Sign up in advance. Don't leave it to Friday.",'Times and places'],
['Pattaya','Save two days of sea for before the flight home.',"About an hour and a half from Bangkok's airport, with a synagogue in town.",'Pattaya'],
['On the way to the islands','This is where the second half of the trip begins.'],
['Koh Samui · Gulf of Thailand',"On Koh Samui, nobody asks if there's kosher food. They ask what you feel like eating."],
['Kosher food on Koh Samui',`${S} kosher places on one island.`,'Grill, sushi, Italian, hummus and bakeries.','Koh Samui'],
['Koh Phangan · Gulf of Thailand','Most of Koh Phangan sleeps well at night.','Beyond the full moon parties: quiet bays, a kosher restaurant and a grocery.','Koh Phangan'],
['Phuket · Andaman Sea','Give up the beach for one evening.','The Old Town is at its best after sunset. A kosher dinner is waiting in Patong.','Phuket'],
['Krabi · Andaman Sea','There is no road to this beach.','Railay is reached only by boat. Kosher options in Krabi are few, so plan ahead.','Krabi'],
['','Now you just have to choose where.']],
fr:[
['','Cette fois, le thon reste à la maison.',`La Thaïlande compte ${N} adresses casher où manger. Pour chacune, vous verrez qui la certifie.`],
['Chiang Mai · Le Nord','Une journée en montagne, un repas chaud qui attend en ville.',"L'air est le plus agréable de novembre à février. On mange casher près du Night Bazaar.",'Chiang Mai'],
["Sanctuaires d'éléphants du Nord","Dans un bon sanctuaire, on ne monte pas sur l'éléphant.","On le nourrit, on marche à ses côtés et on le laisse donner le rythme."],
['Bangkok','Le prix du tuk-tuk se fixe avant de monter.',"Demandez Khao San, et descendez à quelques pas d'un repas casher."],
['Chinatown, Bangkok','Le soir, toute la ville sort dîner.'],
['Manger casher à Bangkok','Vous aussi.','Viande, lait, boulangerie et épicerie casher, à Khao San et à Sukhumvit.','Bangkok'],
['Chabbat en Thaïlande','Un dîner de Chabbat avec cent personnes que vous ne connaissiez pas le matin.',"Inscrivez-vous à l'avance, sans attendre le vendredi.",'Horaires et adresses'],
['Pattaya','Gardez deux jours de mer avant le vol du retour.',"À environ une heure et demie de l'aéroport de Bangkok, avec une synagogue en ville.",'Pattaya'],
['En route vers les îles','Ici commence la deuxième moitié du voyage.'],
['Koh Samui · Golfe de Thaïlande',"À Koh Samui, on ne demande pas s'il y a du casher. On demande ce qui vous fait envie."],
['Manger casher à Koh Samui',`${S} adresses casher sur une seule île.`,'Grillades, sushis, cuisine italienne, houmous et boulangeries.','Koh Samui'],
['Koh Phangan · Golfe de Thaïlande','La nuit, presque tout Koh Phangan dort bien.','Loin des fêtes de la pleine lune : des baies calmes, un restaurant et une épicerie casher.','Koh Phangan'],
["Phuket · Mer d'Andaman",'Un soir, on laisse la plage.','La vieille ville est plus belle après le coucher du soleil. Un dîner casher vous attend à Patong.','Phuket'],
["Krabi · Mer d'Andaman",'Aucune route ne mène à cette plage.',"On n'arrive à Railay qu'en bateau. L'offre casher de Krabi est réduite, alors on s'organise avant.",'Krabi'],
['','Reste à choisir votre destination.']]};
const font=()=>{if(font.d||!window.FontFace)return;font.d=1;for(const[u,g]of[['hebrew','U+0590-05FF,U+20AA'],['latin','U+0000-00FF,U+0152-0153,U+2000-206F']]){const f=new FontFace('Frank Ruhl Libre','url('+kf.dataset.fonts+'frank-ruhl-libre-'+u+'-500-normal.woff2)',{weight:'500',display:'swap',unicodeRange:g});document.fonts.add(f)}};
const C=CAP[LG].map((c,i)=>({a:TM[i][0],b:TM[i][1],k:c[0],h:c[1],s:c[2],l:c[3],u:TM[i][2]}));const els=C.map(c=>{const d=document.createElement('div');d.className='kf-c';d.innerHTML=(c.k?'<span class="kf-k">'+c.k+'</span>':'')+'<span class="kf-h">'+c.h+'</span>'+(c.s||c.l?'<span class="kf-s">'+(c.s||'')+(c.l?' <a tabindex="-1" href="'+kf.dataset.base+c.u+'">'+c.l+'</a>':'')+'</span>':'');box.append(d);return d});
let st='rest',full=false,manual=false; // rest | run | hold | end
const show=t=>{els.forEach((e,i)=>{const on=st!=='rest'&&st!=='end'&&t>=C[i].a&&t<C[i].b;if(e.classList.contains('in')!==on){e.classList.toggle('in',on);const a=e.querySelector('a');if(a)a.tabIndex=on?0:-1;e.setAttribute('aria-hidden',!on)}});bar.style.transform='scaleX('+Math.min(1,t/END)+')'};
function ui(){kf.classList.toggle('on',st!=='rest');kf.classList.toggle('end',st==='end');st==='run'?lab(pl,'pause',T.pause):st==='hold'?lab(pl,'play',T.cont):lab(pl,'play',st==='end'?T.again:T.play);lab(fs,full?'close':'full',full?T.close:T.full)}
const src=()=>{if(!v.src)v.src=tall?kf.dataset.tall:kf.dataset.wide};
let gen=0;function go(t){const g=++gen;const first=!v.src;font();src();if(first)lab(pl,'play',T.load);if(t!=null&&!first)v.currentTime=t;v.playbackRate=RATE;v.play().then(()=>{if(g!==gen)return;v.playbackRate=RATE;st='run';ui();try{localStorage.setItem('ks_film','1')}catch(e){}}).catch(()=>{if(g!==gen)return;st=v.currentTime>.2?'hold':'rest';ui()})}
function hold(){gen++;v.pause();if(st==='run')st='hold';ui()}
v.addEventListener('playing',()=>{v.playbackRate=RATE});
pl.onclick=()=>{manual=true;st==='run'?hold():st==='hold'?go():go(0)};
function open(){const r=kf.getBoundingClientRect();slot.style.height=r.height+'px';full=true;kf.classList.add('full');Object.assign(kf.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});kf.getBoundingClientRect();Object.assign(kf.style,{left:'0px',top:'0px',width:'100vw',height:'100dvh',borderRadius:'0px'});document.documentElement.style.overflow='hidden';if(st==='rest'||st==='end')go(0);else if(st==='hold')go();ui()}
function close(){const r=slot.getBoundingClientRect();Object.assign(kf.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:''});full=false;ui();setTimeout(()=>{if(full)return;kf.classList.remove('full');kf.removeAttribute('style');slot.style.height='';document.documentElement.style.overflow=''},calm?0:560);fs.focus({preventScroll:true})}
fs.onclick=()=>{manual=true;full?close():open()};
addEventListener('keydown',e=>{if(!full)return;if(e.key==='Escape')close();if(e.key==='Tab'){const f=[...kf.querySelectorAll('.kf-pic button,.kf-c.in a')];const i=f.indexOf(document.activeElement);e.preventDefault();f[(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()}});
const scrub=d=>{if(!v.src||st==='end'&&d>0)return;if(st!=='hold'){v.pause();st='hold';ui()}v.currentTime=Math.max(0,Math.min(END-.05,v.currentTime+d))};
kf.addEventListener('wheel',e=>{if(!full)return;e.preventDefault();scrub(Math.max(-.8,Math.min(.8,e.deltaY/220)))},{passive:false});
let y0=null;kf.addEventListener('touchstart',e=>{y0=full?e.touches[0].clientY:null},{passive:true});kf.addEventListener('touchmove',e=>{if(y0===null)return;e.preventDefault();const y=e.touches[0].clientY;scrub((y0-y)/70);y0=y},{passive:false});
new IntersectionObserver(e=>{if(!e[0].isIntersecting&&(st==='run'||st==='end')&&!full)v.pause();else if(e[0].isIntersecting&&(st==='run'||st==='end')&&v.paused&&v.src&&!calm)v.play().catch(()=>{})},{threshold:.15}).observe(kf);
(function tick(){requestAnimationFrame(tick);const t=v.currentTime||0;if(st==='run'&&t>=END){st='end';ui()}if(st==='end'&&(t>=LOOP||v.ended)){v.currentTime=END;if(!calm)v.play().catch(()=>{})}show(t)})();
ui();
/* מתנגן לבד רק במחשב, בביקור הראשון, אחרי שהדף נטען, ורק כשאין הגדרת חיסכון בנתונים או הפחתת תנועה */
const net=navigator.connection||{},desk=matchMedia('(min-width:861px) and (hover:hover) and (pointer:fine)').matches;let seen=true;try{seen=!!localStorage.getItem('ks_film')}catch(e){}
if(desk&&!calm&&!seen&&!(net.effectiveType&&net.effectiveType!=='4g')){const start=()=>{if(document.hidden){document.addEventListener('visibilitychange',start,{once:true});return}setTimeout(()=>{const f=document.activeElement;if(st==='rest'&&!manual&&!document.hidden&&scrollY<200&&!(f&&f.id==='q'))go(0)},1800)};document.readyState==='complete'?start():addEventListener('load',start,{once:true})}
})();
