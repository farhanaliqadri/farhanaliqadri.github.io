/* Search, filters, saved list, player and lyrics tabs. No outside libraries. */
(function(){
'use strict';
const K=window.KALAM,ROOT=window.ROOT||'',PREVIEW=!!window.PREVIEW,$=(s,r)=>(r||document).querySelector(s),$$=(s,r)=>[...(r||document).querySelectorAll(s)];
const byId=Object.fromEntries(K.map(k=>[k.id,k]));
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
/* ---------- saved in this browser only ---------- */
const store={get(n){try{const v=JSON.parse(localStorage.getItem('kalam:'+n));return Array.isArray(v)?v.filter(i=>byId[i]):[]}catch(e){return mem[n]||[]}},set(n,v){mem[n]=v;try{localStorage.setItem('kalam:'+n,JSON.stringify(v))}catch(e){}}},mem={};
/* ---------- spelling-proof search ----------
   mein / meiN / main, hoon / hooN / hun, Tere / Tairay all become the same key */
function key(w){
  w=w.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f'’`-]/g,'').replace(/[^a-z]/g,'');
  w=w.replace(/kh/g,'x').replace(/gh/g,'g').replace(/sh/g,'S').replace(/ch/g,'C').replace(/ph/g,'f').replace(/([bdtjpk])h/g,'$1').replace(/q|c/g,'k').replace(/z/g,'j');
  const first=/^[aeiou]/.test(w)?'a':'';
  w=first+w.replace(/(?!^)h/g,'').replace(/[aeiouyvw]/g,'').replace(/(.)\1+/g,'$1');
  return w.length>1?w.replace(/n$/,''):w;
}
const urdu=s=>s.replace(/[\u064b-\u065f\u0670\u0610-\u061a\u06d6-\u06ed\u200c\u200dﷺ]/g,'').replace(/[يىئ]/g,'ی').replace(/ك/g,'ک').replace(/[ہھةۃۂ]/g,'ه').replace(/[آأإٱ]/g,'ا').replace(/ؤ/g,'و').replace(/ں/g,'ن').replace(/ے/g,'ی').replace(/ۓ/g,'ی');
const words=s=>s.split(/[\s,.\-|()\[\]]+/).filter(Boolean);
K.forEach(k=>{const r=[k.roman,k.also,k.album,k.poet].join(' ');k._r=r.toLowerCase();k._k=words(r).map(key).filter(Boolean);k._t=words(k.roman+' '+k.also).map(key).filter(Boolean);k._u=urdu([k.urdu,k.hindi,k.albumUrdu].join(' '))});
function score(k,q){
  if(!q)return 1;
  if(/[^\x00-\u024f]/.test(q)){const t=words(urdu(q));return t.every(w=>k._u.includes(w))?(t.every(w=>urdu(k.urdu+' '+k.hindi).includes(w))?3:2):0}
  const l=q.toLowerCase();
  if(k.roman.toLowerCase().includes(l))return 6;
  const t=words(q).map(key).filter(Boolean),hit=a=>t.every(w=>a.some(x=>w.length>2?x.startsWith(w):x===w||(w.length===2&&x.startsWith(w))));
  if(!t.length)return k._r.includes(l)?2:0;
  if(hit(k._t))return 5;
  if(k._r.includes(l))return 2;
  return hit(k._k)?1:0;
}
/* ---------- cards ---------- */
const HEART='<svg viewBox="0 0 24 24"><path d="M12 20.5 4.6 13A5 5 0 0 1 11.7 6l.3.3.3-.3a5 5 0 0 1 7.1 7z"/></svg>';
const pic=k=>PREVIEW?(k.local||''):'https://i.ytimg.com/vi/'+k.yt+'/hqdefault.jpg';
function title(k){return k.urdu?`<p class="${/Sindhi|Arabic|Balochi/.test(k.lang[0])?'naskh':'ur'}" dir="rtl">${esc(k.urdu)}</p><p class="rom">${esc(k.roman)}</p>`:`<p class="rom first">${esc(k.roman)}</p>`}
function card(k){const p=pic(k);return `<li class="card"><a href="${ROOT}kalam/${k.id}/index.html"><div class="thumb">${p?`<img src="${p}" alt="" loading="lazy" width="480" height="270">`:`<span class="noimg">${esc(k.roman)}</span>`}${k.len?`<span class="len">${k.len}</span>`:''}</div>${title(k)}<p class="sub">${esc([k.cat,...k.lang].filter(Boolean).join(', '))}</p></a><button class="save" data-save="${k.id}" aria-label="Save ${esc(k.roman)}">${HEART}</button></li>`}
function paint(){const f=store.get('saved');$$('[data-save]').forEach(b=>{const on=f.includes(b.dataset.save);b.setAttribute('aria-pressed',on);const t=$('span',b);if(t)t.textContent=on?'Saved':'Save'})}
function rows(){[['recent','#recent'],['saved','#saved']].forEach(([n,s])=>{const r=$(s);if(!r)return;const l=store.get(n);r.hidden=!l.length;$('.strip',r).innerHTML=l.slice(0,20).map(i=>card(byId[i])).join('')});paint()}
let tt;function toast(m){const t=$('.toast')||document.body.appendChild(Object.assign(document.createElement('div'),{className:'toast'}));t.setAttribute('role','status');t.textContent=m;t.hidden=false;clearTimeout(tt);tt=setTimeout(()=>t.hidden=true,2200)}
/* ---------- search panel ---------- */
const P=$('#panel'),F={category:'cat',language:'lang',zikr:'zikr',live:'live',year:'year',album:'album',lyrics:'lyr'};let mode='all',back,more=[],shown=0;
function grow(){$('#results').insertAdjacentHTML('beforeend',more.slice(shown,shown+48).map(x=>card(x[1])).join(''));shown+=48;paint()}
P.addEventListener('scroll',()=>{if(shown<more.length&&P.scrollTop+P.clientHeight>P.scrollHeight-700)grow()});
function open(m,set){mode=m;back=document.activeElement;P.hidden=false;document.body.style.overflow='hidden';$('#q').value='';$$('select',P).forEach(s=>s.value=(set||{})[s.name]||'');$('#ptitle').textContent=m==='saved'?'Saved kalam':'Search';list();if(!set&&m==='all')$('#q').focus();P.scrollTop=0}
function shut(){P.hidden=true;document.body.style.overflow='';if(back)back.focus()}
function list(){
  const q=$('#q').value.trim(),f=$$('select',P).filter(s=>{s.classList.toggle('on',!!s.value);return s.value}),sv=store.get('saved');
  let r=K.filter(k=>(mode!=='saved'||sv.includes(k.id))&&f.every(s=>[].concat(k[F[s.name]]).includes(s.value))).map(k=>[score(k,q),k]).filter(x=>x[0]);
  r.sort((a,b)=>b[0]-a[0]||b[1].views-a[1].views);
  more=r;shown=0;$('#results').innerHTML='';grow();
  $('#count').textContent=r.length?r.length+' kalam':'';
  const e=$('#none');e.hidden=!!r.length;
  e.textContent=mode==='saved'&&!sv.length?'Nothing saved yet. Tap the heart on any kalam and it will stay here, in this browser.':'No kalam matches this. Try fewer words, or clear the filters.';
  $('#clear').hidden=!f.length&&!q;paint();
}
/* ---------- share: the phone's own share menu, or a small list on a computer ---------- */
const web=to=>(PREVIEW||location.protocol==='file:'?(window.SITE||'').replace(/\/$/,'')+'/'+to:new URL(ROOT+to,location.href.split('#')[0]).href).replace(/index\.html(?=#|$)/,'');
function give(title,to){
  const url=web(to);
  if(navigator.share&&matchMedia('(pointer:coarse)').matches){navigator.share({title,text:title,url}).catch(()=>{});return}
  let d=$('.sharebox');if(!d){d=document.createElement('dialog');d.className='sharebox';d.setAttribute('aria-labelledby','sharet');d.innerHTML='<div><h2>Share</h2><p id="sharet"></p><ul></ul><label>Link<input readonly></label><div class="acts"><button class="btn solid" data-copy>Copy link</button><button class="btn line" data-shut>Close</button></div></div>';document.body.append(d);
    d.addEventListener('click',e=>{if(e.target===d||e.target.closest('[data-shut],a'))d.close();if(e.target.closest('[data-copy]')){const i=$('input',d),ok=()=>{d.close();toast('Link copied')};i.select();if(navigator.clipboard)navigator.clipboard.writeText(i.value).then(ok,()=>{document.execCommand('copy');ok()});else{document.execCommand('copy');ok()}}})}
  const t=encodeURIComponent(title),u=encodeURIComponent(url);$('#sharet').textContent=title;$('input',d).value=url;
  $('ul',d).innerHTML=[['WhatsApp','https://wa.me/?text='+t+'%0A'+u],['Facebook','https://www.facebook.com/sharer/sharer.php?u='+u],['Telegram','https://t.me/share/url?url='+u+'&text='+t],['X','https://twitter.com/intent/tweet?text='+t+'&url='+u],['Email','mailto:?subject='+t+'&body='+u]].map(([n,h])=>`<li><a class="btn line" href="${h}" target="_blank" rel="noopener">${n}</a></li>`).join('');
  d.showModal()}
/* ---------- gallery and schedule ---------- */
let want='',shots=[],at=0;
function light(i){
  let d=$('.light');if(!d){d=document.createElement('dialog');d.className='light';d.setAttribute('aria-label','Photo');d.innerHTML='<img alt=""><p></p><button class="icon x" aria-label="Close"><svg viewBox="0 0 24 24"><path d="m6.400 5 5.600 5.600L17.600 5 19 6.400 13.400 12l5.600 5.600-1.400 1.400-5.600-5.600L6.400 19 5 17.600l5.600-5.600L5 6.400z"/></svg></button><button class="icon s" aria-label="Share this photo"><svg viewBox="0 0 24 24"><path d="M17.500 15.300c-.9 0-1.700.4-2.300 1l-6-3.500a3.300 3.300 0 0 0 0-1.600l6-3.500a3.200 3.200 0 1 0-.8-1.500L8.300 9.700a3.200 3.200 0 1 0 0 4.600l6.100 3.500a3.200 3.200 0 1 0 3.100-2.500z"/></svg></button><button class="icon p" aria-label="Previous photo"><svg viewBox="0 0 24 24"><path d="m15.500 4.500-7.500 7.500 7.500 7.500 1.800-1.800-5.700-5.700 5.700-5.700z"/></svg></button><button class="icon n" aria-label="Next photo"><svg viewBox="0 0 24 24"><path d="m8.500 4.500 7.500 7.500-7.500 7.500-1.800-1.800 5.700-5.700-5.700-5.700z"/></svg></button>';document.body.append(d);
    d.addEventListener('click',e=>{if(e.target.closest('.s'))give(shots[at].dataset.cap+', '+document.title.split(' | ').pop(),'share/photo-'+shots[at].dataset.name+'/index.html');else if(e.target.closest('.p'))light(at-1);else if(e.target.closest('.n'))light(at+1);else if(e.target.closest('.x')||e.target===d)d.close()});
    d.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')light(at-1);if(e.key==='ArrowRight')light(at+1)})}
  at=(i+shots.length)%shots.length;const b=shots[at];$('img',d).src=b.dataset.photo;$('img',d).alt=b.dataset.cap;$('p',d).textContent=b.dataset.cap;if(!d.open)d.showModal();
}
/* live posts: each feed is the page's own official box, loaded when it comes into view, so new posts show by themselves */
function feeds(root){
  const L=$$('.feed>div',root);if(!L.length)return;
  const load=b=>{if(PREVIEW){b.innerHTML='<p>On the live site the newest posts show here by themselves.</p>';return}const w=Math.min(500,Math.max(180,Math.floor(b.clientWidth)));b.innerHTML=`<iframe src="${b.dataset.src.replace(/([?&]width=)\d+/,'$1'+w)}" title="${b.dataset.title}" allow="encrypted-media; fullscreen; clipboard-write"></iframe>`};
  if(!('IntersectionObserver' in window)){L.forEach(load);return}
  const o=new IntersectionObserver(E=>E.forEach(e=>{if(e.isIntersecting){o.unobserve(e.target);load(e.target)}}),{rootMargin:'300px'});L.forEach(b=>o.observe(b));
}
function extras(root){
  feeds(root);
  shots=$$('[data-photo]',root);shots.forEach((b,i)=>b.addEventListener('click',()=>light(i)));
  if(!PREVIEW&&shots.length){const i=shots.findIndex(b=>b.dataset.name===location.hash.slice(1));if(i>=0)light(i)}
  const c=$('#coming',root);if(c){const t=new Date(Date.now()-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,10);$$('#past li',root).filter(l=>l.dataset.date>=t).forEach(l=>c.prepend(l));$('.none',root).hidden=!!c.children.length}
}
/* ---------- kalam page ---------- */
function setup(root){
  extras(root);
  let size=1;
  const T=$$('[role=tab]',root);
  T.forEach((t,i)=>{t.addEventListener('click',()=>T.forEach(x=>{const on=x===t;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;$('#'+x.getAttribute('aria-controls'),root).hidden=!on}));
    t.addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d){const n=T[(i+d+T.length)%T.length];n.focus();n.click()}})});
  $$('[data-size]',root).forEach(b=>b.addEventListener('click',()=>{size=Math.min(1.8,Math.max(.8,size+ +b.dataset.size));$$('.lyric,.tale',root).forEach(l=>l.style.setProperty('--s',size))}));
  const pl=$('.player',root);if(!pl)return;const id=pl.dataset.id;
  pl.addEventListener('click',e=>{if(e.target.closest('button'))play(pl.dataset.yt)});
  function play(yt,at){
    if(id)store.set('recent',[id,...store.get('recent').filter(i=>i!==id)].slice(0,20));
    const web='https://www.youtube.com/watch?v='+yt+(at?'&t='+at+'s':'');
    if(PREVIEW||location.protocol==='file:'){pl.innerHTML=`<div class="msg"><p>${PREVIEW?'On the live site the video plays here.':'Videos play when the site is opened through START or on the internet.'}</p><a class="btn solid" href="${web}" target="_blank" rel="noopener">Watch on YouTube</a></div>`;return}
    pl.innerHTML=`<iframe src="https://www.youtube.com/embed/${yt}?autoplay=1&rel=0&playsinline=1${at?'&start='+at:''}" title="YouTube video player" allow="autoplay; encrypted-media; fullscreen; picture-in-picture" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>`;
  }
  const V=$$('.versions button,.clips button,.episode>button',root),E=$('.eps',root);
  function pick(b,go,at){V.forEach(x=>x.setAttribute('aria-current',x===b));pl.dataset.yt=b.dataset.yt;const u=$('.under a',root),n=$('.now',root);u.href='https://www.youtube.com/watch?v='+b.dataset.yt;u.textContent=b.dataset.ch+' on YouTube';if(n)n.textContent=$('b',b).textContent;
    if(E){const w=$('.ep [data-wa]',E),c=$('.nowasks',E);$('.when',E).textContent=$('small',b).textContent;c.replaceChildren(...$$('.asks',b.parentNode).map(x=>x.cloneNode(true)));w.dataset.wa=w.dataset.wa.replace(/^.*(?=, )/,()=>$('b',b).textContent)}
    if(!id){const g=$('.watch [data-share],.stagebox [data-share]',root);if(g){g.dataset.share='share/'+b.dataset.yt+'/index.html';g.dataset.title=g.dataset.title.replace(/^.*(?=, )/,()=>$('b',b).textContent)}}share();
    if(go){play(b.dataset.yt,at);pl.scrollIntoView({block:'center'})}else{const h=$('button>.thumb,button>img',pl),t=$('.thumb',b).cloneNode(true);const l=$('.len',t);if(l)l.remove();if(h)h.replaceWith(t)}}
  V.forEach(b=>b.addEventListener('click',()=>pick(b,true)));
  const h0=want||(PREVIEW?'':location.hash.slice(1)),w0=h0&&V.find(b=>b.dataset.yt===h0);want='';if(w0)pick(w0,false);
  function share(){const w=$('[data-wa]',root);if(w&&!PREVIEW)w.href='https://wa.me/?text='+encodeURIComponent(w.dataset.wa+'\n'+(E?web('share/'+pl.dataset.yt+'/index.html'):web('kalam/'+id+'/index.html')))}
  share();
  if(!E)return;
  /* vlogs and interviews: a question starts the video at its minute */
  E.addEventListener('click',e=>{
    const q=e.target.closest('[data-ask]');if(q){pick(V.find(b=>b.dataset.yt===q.dataset.ask),true,+q.dataset.at);return}
    const t=e.target.closest('[data-tongue]');if(t){E.dataset.show=t.dataset.tongue;$$('[data-tongue]',E).forEach(x=>x.setAttribute('aria-pressed',x===t))}});
  const I=$$('.episode',E).map(li=>{const s=li.textContent;return{li,u:urdu(s),l:s.toLowerCase(),k:words(s).map(key).filter(Boolean)}});
  $('.epfind',E).addEventListener('input',e=>{
    const q=words(e.target.value.trim().toLowerCase());let n=0;
    I.forEach(x=>{const ok=q.every(w=>/[^\x00-\u024f]/.test(w)?x.u.includes(urdu(w)):x.l.includes(w)||(w.length>3&&key(w).length>1&&x.k.includes(key(w))));x.li.hidden=!ok;n+=ok});
    $$('.yr',E).forEach(y=>{let s=y.nextElementSibling,any=false;while(s&&!s.matches('.yr')){any=any||!s.hidden;s=s.nextElementSibling}y.hidden=!any});
    $('.epnone',E).hidden=!!n});
}
/* the two arrows of a row: gone when everything fits, dim at either end */
function ends(st){const a=st.parentElement.querySelector('.arrows');if(!a)return;const m=st.scrollWidth-st.clientWidth;a.hidden=m<9;a.children[0].disabled=st.scrollLeft<5;a.children[1].disabled=st.scrollLeft>m-5}
const allEnds=()=>$$('.row:not([hidden]) .strip').forEach(ends);
document.addEventListener('scroll',e=>{if(e.target.classList&&e.target.classList.contains('strip'))ends(e.target)},true);addEventListener('resize',allEnds);
/* ---------- wiring ---------- */
document.addEventListener('click',e=>{
  const s=e.target.closest('[data-save]');
  if(s){e.preventDefault();const id=s.dataset.save;let l=store.get('saved');const on=l.includes(id);l=on?l.filter(i=>i!==id):[id,...l];store.set('saved',l);toast(on?'Removed from saved':'Saved in this browser');rows();if(!P.hidden&&mode==='saved')list();return}
  const g=e.target.closest('[data-share]');if(g){give(g.dataset.title,g.dataset.share);return}
  const o=e.target.closest('[data-open]');if(o){e.preventDefault();$('#menu').hidden=true;open(o.dataset.open||'all',o.dataset.set?JSON.parse(o.dataset.set):null);return}
  const mn=$('#menu');if(e.target.closest('[data-menu]')){mn.hidden=!mn.hidden;return}mn.hidden=true;
  if(e.target.closest('#look')){const R=document.documentElement,l=R.dataset.look==='light'?'':'light';if(l)R.dataset.look=l;else delete R.dataset.look;try{localStorage.setItem('look',l)}catch(x){}return}
  const a=e.target.closest('[data-go]');if(a){const st=a.closest('.row').querySelector('.strip');st.scrollBy({left:a.dataset.go*(st.clientWidth+8)});return}
  const h=e.target.closest('[data-slide]');if(h){const t=$('.slides'),n=t.children.length,i=Math.round(t.scrollLeft/t.clientWidth);t.scrollTo({left:((i+ +h.dataset.slide+n)%n)*t.clientWidth});return}
  if(PREVIEW){const l=e.target.closest('a[href*="index.html"]');if(l){e.preventDefault();const m=l.getAttribute('href').match(/(?:kalam\/)?([a-z0-9-]+)\/index/),y0=l.getAttribute('href').split('#')[1]||'';if(!P.hidden)shut();want=y0;show(m?m[1]:'');if(/#lyrics$/.test(l.getAttribute('href'))){const y=$('#lyrics',main);if(y)y.scrollIntoView()}}}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!P.hidden)shut();if(e.key==='/'&&P.hidden&&!/INPUT|SELECT/.test(document.activeElement.tagName)){e.preventDefault();open('all')}});
$('#q').addEventListener('input',list);$$('select',P).forEach(s=>s.addEventListener('change',list));
$('#close').addEventListener('click',shut);$('#clear').addEventListener('click',()=>{$('#q').value='';$$('select',P).forEach(s=>s.value='');list()});
/* in-chat preview keeps every page in one file and swaps them */
const main=$('main'),home=PREVIEW?main.innerHTML:'';
function show(id){const t=id&&document.getElementById('page-'+id);main.innerHTML=t?t.innerHTML:home;scrollTo(0,0);try{history.replaceState(null,'','#'+(t?id:'home'))}catch(e){}setup(main);rows();allEnds()}
if(PREVIEW&&location.hash.length>1&&document.getElementById('page-'+location.hash.slice(1)))show(location.hash.slice(1));else{setup(document);rows()}
allEnds();
/* YouTube answers with a small grey box when a video has no large picture: use the normal one instead */
const grey=i=>{if(i.naturalWidth&&i.naturalWidth<200&&/maxresdefault/.test(i.src)){i.src=i.src.replace('maxresdefault','hqdefault');const g=i.closest('.slide')&&$('.glow',i.closest('.slide'));if(g)g.style.backgroundImage=`url(${i.src})`}};
$$('img[src*="maxresdefault"]').forEach(i=>i.complete?grey(i):i.addEventListener('load',()=>grey(i),{once:true}));
/* red dot on Social Media: blinks three times once per visit, and goes away for the day after the page is opened */
if(!PREVIEW)try{const d=new Date().toDateString();if(/\/posts\//.test(location.pathname))localStorage.setItem('posts-seen',d);const on=localStorage.getItem('posts-seen')!==d,calm=sessionStorage.getItem('blinked');$$('[data-dot]').forEach(x=>x.hidden=!on);if(calm)document.documentElement.classList.add('calm');sessionStorage.setItem('blinked','1')}catch(e){}
})();
