(function(){
var en=document.documentElement.lang==='en',T=function(a,b){return en?b:a};
var tp=document.querySelector('.top');if(tp){var on=function(){tp.classList.toggle('scrolled',scrollY>8)};on();addEventListener('scroll',on,{passive:true});}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-copy]');if(!b)return;var t=b.getAttribute('data-copy'),ok=function(){b.classList.add('did');setTimeout(function(){b.classList.remove('did')},1600)},sel=function(){var c=b.parentNode.querySelector('code'),r=document.createRange(),s=getSelection();if(c){r.selectNodeContents(c);s.removeAllRanges();s.addRange(r)}var ta=document.createElement('textarea');ta.value=t;ta.setAttribute('readonly','');ta.style.cssText='position:fixed;opacity:0;top:0';document.body.appendChild(ta);ta.select();var done=false;try{done=document.execCommand('copy')}catch(x){}document.body.removeChild(ta);if(done){s.removeAllRanges();ok()}else if(c){s.removeAllRanges();s.addRange(r)}};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,sel);else sel();});
document.addEventListener('click',function(e){if(document.documentElement.classList.contains('sand-on'))return;var o=e.target.closest&&e.target.closest('[data-etym]');if(!o)return;e.preventDefault();document.documentElement.classList.toggle('etym-open');});
// 滚轮窗(文章页的右侧目录与左栏的文章一组):高 15 行;当前一项停在正中,内容在窗里跟着滚;第一条或最后一条进了窗就停住,当前一项随之离开中线;
// 窗外还有条目的那一头渐隐、边上几条微微模糊;鼠标在窗上可以自己滚着看,当前一项换了再回到它;放不下时按屏幕剩下的高度收窄
function wheelOf(w,reset){var i=w.firstChild,as=i.querySelectorAll('a');if(!as.length||!w.offsetParent)return;
if(!w.__b){w.__b=1;w.addEventListener('wheel',function(e){var mx=Math.max(0,i.scrollHeight-w.clientHeight);if(!mx)return;e.preventDefault();w.__man=Math.max(0,Math.min(mx,(w.__o||0)+e.deltaY));wheelOf(w,false)},{passive:false})}
if(reset)w.__man=null;var cs=getComputedStyle(as[0]),row=parseFloat(cs.lineHeight)+10,pin=getComputedStyle(w.closest('.side,.toc')).position=='sticky',room=pin?innerHeight-w.getBoundingClientRect().top-28:1e9,H=Math.min(Math.round(15*row),i.scrollHeight,Math.max(Math.round(6*row),room)),mx=Math.max(0,i.scrollHeight-H),a=i.querySelector('a.on'),o=w.__man!=null?w.__man:(a?a.offsetTop+a.offsetHeight/2-H/2:0);
o=Math.max(0,Math.min(mx,o));w.__o=o;w.style.height=H+'px';i.style.transform='translateY('+(-o)+'px)';var mt=o>1,mb=o<mx-1,F=Math.min(64,H/4);w.classList.toggle('mt',mt);w.classList.toggle('mb',mb);
[].forEach.call(as,function(x){var y=x.offsetTop-o+x.offsetHeight/2,b=0;if(mt&&y<F)b=1-Math.max(0,y)/F;if(mb&&y>H-F)b=Math.max(b,1-Math.max(0,H-y)/F);x.style.filter=b>.05?'blur('+(b*1.4).toFixed(2)+'px)':''})}
var sd=document.querySelector('[data-side]');if(sd)sd.addEventListener('click',function(){var o=sd.parentNode.classList.toggle('open');sd.setAttribute('aria-expanded',o);if(o)setTimeout(function(){sideWheel(true)},330)});
// 文档侧栏:产品一组可折叠,折叠与否记在本机(每个空间各记各的);当前页所在的一组总是展开。当前一项在侧栏里露出来
var side=document.querySelector('.side[data-space]');function sideWheel(r){var w=side&&side.querySelector('.wheel');if(w)wheelOf(w,r)}
if(side){var sk='side:'+side.getAttribute('data-space');side.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.sp-h'))setTimeout(function(){sideWheel(true)},330)});addEventListener('resize',function(){sideWheel(false)});requestAnimationFrame(function(){sideWheel(true)});
side.addEventListener('click',function(e){var h=e.target.closest&&e.target.closest('.sp-h');if(!h)return;var g=h.parentNode,o=!g.classList.toggle('closed');h.setAttribute('aria-expanded',o);try{var m=JSON.parse(localStorage.getItem(sk)||'{}');m[g.getAttribute('data-proj')]=o?1:0;localStorage.setItem(sk,JSON.stringify(m))}catch(x){}});
var cur=side.querySelector('.side-ii a.on');if(cur&&side.scrollHeight>side.clientHeight+4){var r=cur.getBoundingClientRect(),q=side.getBoundingClientRect();if(r.bottom>q.bottom-24||r.top<q.top+24)side.scrollTop+=r.top-q.top-side.clientHeight*.4}}
// 按产品分的选项卡:选中的产品记在本机,各页共用;地址里带着产品名的,选中那一项;底下一块滑到选中的那一项;本页目录跟着换
var PK='proj';
function pmove(box,anim){var b=box.querySelector('.ptabs [role=tab][aria-selected=true]'),ind=box.querySelector('.pind');if(!b||!ind)return;if(!anim)ind.style.transition='none';ind.style.width=b.offsetWidth+'px';ind.style.transform='translateX('+b.offsetLeft+'px)';ind.style.opacity=1;if(!anim){void ind.offsetWidth;ind.style.transition=''}}
function pset(box,p,anim){var ts=[].slice.call(box.querySelectorAll('.ptabs [role=tab]'));if(!ts.some(function(b){return b.getAttribute('data-p')===p}))return;
ts.forEach(function(b){var s=b.getAttribute('data-p')===p;b.setAttribute('aria-selected',s);b.tabIndex=s?0:-1});
[].forEach.call(box.querySelectorAll('.pane'),function(pn){var s=pn.getAttribute('data-p')===p;if(s&&pn.hidden){pn.hidden=false;if(anim){pn.classList.remove('in');void pn.offsetWidth;pn.classList.add('in')}}else if(!s)pn.hidden=true});
[].forEach.call(document.querySelectorAll('.toc a[data-p]'),function(a){a.hidden=a.getAttribute('data-p')!==p});pmove(box,anim)}
function pfixed(box){var fx=box.getAttribute('data-fixed');try{localStorage.setItem(PK,fx)}catch(e){}pmove(box,false);box.querySelector('.ptabs').addEventListener('click',function(e){var b=e.target.closest('[role=tab]');if(!b||b.getAttribute('data-p')===fx)return;var h=location.hash.slice(1);location.href=b.getAttribute('data-href')+(/^(agent|desktop|macos|windows|linux)$/.test(h)?'#'+h:'')})}
function pinit(root){[].forEach.call(root.querySelectorAll('.proj'),function(box){if(box.hasAttribute('data-fixed'))return pfixed(box);var st=null;try{st=localStorage.getItem(PK)}catch(e){}var first=box.querySelector('.ptabs [role=tab]'),hp=location.hash.slice(1),he=hp&&document.getElementById(hp),hpn=he&&he.closest&&he.closest('.pane');if(!first)return;var hs=hp&&box.querySelector('.ptabs [role=tab][data-p="'+hp+'"]')?hp:hpn&&box.contains(hpn)?hpn.getAttribute('data-p'):null;if(hs){st=hs;try{localStorage.setItem(PK,hs)}catch(e){}}pset(box,st||first.getAttribute('data-p'),false);
var bar=box.querySelector('.ptabs');bar.addEventListener('click',function(e){var b=e.target.closest('[role=tab]');if(!b)return;var p=b.getAttribute('data-p');pset(box,p,true);try{localStorage.setItem(PK,p)}catch(x){}});
bar.addEventListener('keydown',function(e){var ts=[].slice.call(bar.querySelectorAll('[role=tab]')),i=ts.indexOf(document.activeElement);if(i<0)return;var j=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:e.key==='Home'?0:e.key==='End'?ts.length-1:null;if(j==null)return;e.preventDefault();j=(j+ts.length)%ts.length;ts[j].focus();ts[j].click()})})}
pinit(document);
// 原理各页:一屏主干,一屏说明。视口正中落在哪一屏,那一屏的字淡入,离开时淡出;说明屏的画框挂在字的右边
var PIO=null;
function psInit(root){var ss=root.querySelectorAll('.ps');if(!ss.length)return;
if(!('IntersectionObserver' in window)){[].forEach.call(ss,function(x){x.classList.add('on')});return}
if(!PIO)PIO=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('on',e.isIntersecting)})},{rootMargin:'-50% 0px -50% 0px'});
[].forEach.call(ss,function(x){PIO.observe(x)})}
// 画框挂在字的右沿与窗口右沿之间的正中,中心对齐顶栏下沿到窗口底边的正中;两边各留至少 48,宽度最多 340;放不下 220 的窄窗口,画框改放在字的下面
function psGeo(){var R=document.documentElement,i=document.querySelector('.ps-i');if(!i)return;var r=i.getBoundingClientRect(),x0=r.left+r.width,gap=innerWidth-x0,w=Math.min(340,Math.round(gap-96));R.classList.toggle('fr-side',w>=220);R.style.setProperty('--gw',w+'px');R.style.setProperty('--gx',Math.round(x0+(gap-w)/2)+'px')}
document.documentElement.classList.add('ps-live');psInit(document);psGeo();addEventListener('resize',psGeo);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(psGeo);
function prelay(){[].forEach.call(document.querySelectorAll('.proj'),function(b){pmove(b,false)})}
addEventListener('resize',prelay);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(prelay);
// 文档连读:读到一页末尾之前,把下一页取来接在后面,中间留一段空白;滑进哪一页,地址、标题、侧栏、语言键就换成哪一页,右侧目录淡出换新再淡入
var stream=document.querySelector('.stream');if(stream&&window.fetch&&window.DOMParser&&'IntersectionObserver' in window)(function(){
var first=stream.querySelector('.art'),tocEl=document.querySelector('.toc'),langA=document.querySelector('.dtop .lang'),sideT=document.querySelector('.side-t b');if(!first)return;
first.__toc=tocEl?tocEl.innerHTML:'';first.__title=document.title;first.__lang=langA?langA.getAttribute('href'):null;
var arts=[first],curA=first,busy=false,done=!first.getAttribute('data-next'),busyUp=false,doneUp=!first.getAttribute('data-prev'),tocOn=null;
if('scrollRestoration' in history)history.scrollRestoration='manual';
document.body.classList.add('streaming');
function tocMark(id){if(!tocEl)return;var a=tocEl.querySelector('a[href="#'+id+'"]');if(a===tocOn)return;if(tocOn)tocOn.classList.remove('on');tocOn=a;if(a)a.classList.add('on');wheel(true)}
function tocNow(){var hs=curA.querySelectorAll('h2[id]'),id=null;for(var i=0;i<hs.length;i++){if(hs[i].getBoundingClientRect().top<innerHeight*.3)id=hs[i].id}if(id)tocMark(id);else{if(tocOn){tocOn.classList.remove('on');tocOn=null}wheel(true)}}
// 文章页的目录滚轮窗:高 15 行;当前一章停在正中,目录在窗里跟着滚;第一条或最后一条进了窗就停住,当前一章随之离开中线;
// 窗外还有条目的那一头渐隐、边上几条微微模糊;鼠标在窗上可以自己滚着看,换章时回到当前一章
function wheel(reset){if(!tocEl)return;var w=tocEl.querySelector('.wheel');if(w)wheelOf(w,reset)}
function tocProj(){var b=curA.querySelector('.proj .ptabs [role=tab][aria-selected=true]'),p=b&&b.getAttribute('data-p');if(p&&tocEl)[].forEach.call(tocEl.querySelectorAll('a[data-p]'),function(x){x.hidden=x.getAttribute('data-p')!==p})}
function setCur(a){if(a===curA)return;curA=a;var slug=a.getAttribute('data-slug');
try{history.replaceState(null,'',slug+'.html')}catch(e){}
document.title=a.__title;if(langA&&a.__lang)langA.setAttribute('href',a.__lang);
if(side){var on=side.querySelector('.side-ii a.on');if(on){on.classList.remove('on');on.removeAttribute('aria-current')}
var n=side.querySelector('.side-ii a[href="'+slug+'.html"]');if(n){n.classList.add('on');n.setAttribute('aria-current','page');if(sideT){var nc=n.cloneNode(true),ne=nc.querySelector('.ed');if(ne)ne.remove();sideT.innerHTML=nc.innerHTML}
var g=n.closest('.sp');if(g&&g.classList.contains('closed')){g.classList.remove('closed');g.firstChild.setAttribute('aria-expanded','true')}sideWheel(true);
if(side.scrollHeight>side.clientHeight+4){var r=n.getBoundingClientRect(),q=side.getBoundingClientRect();if(r.bottom>q.bottom-24||r.top<q.top+24)side.scrollTo({top:side.scrollTop+r.top-q.top-side.clientHeight*.4,behavior:'smooth'})}}}
if(tocEl){tocEl.classList.add('fade');clearTimeout(tocEl.__t);tocEl.__t=setTimeout(function(){tocEl.innerHTML=curA.__toc;tocOn=null;tocProj();tocNow();tocEl.scrollTop=0;void tocEl.offsetWidth;tocEl.classList.remove('fade')},230)}}
// 换页的淡出淡入,跟着滚动走:上一页正文的末尾从屏高四成处滑到顶端,整页由实到透明;下一页的页眉从屏底升到屏高五成半处,由透明到实,并从下方轻轻浮上来
var calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
function sm(x){x=x<0?0:x>1?1:x;return x*x*(3-2*x)}
function endOf(a){for(var c=a.lastElementChild;c;c=c.previousElementSibling)if(c.offsetHeight)return c.getBoundingClientRect().bottom;return a.getBoundingClientRect().bottom}
function fade(){if(calm)return;var H=innerHeight;for(var i=0;i<arts.length;i++){var a=arts[i],r=a.getBoundingClientRect(),o=1,ty=0;if(r.bottom<-H||r.top>2*H){if(a.__o!==1){a.__o=1;a.style.opacity='';a.style.transform=''}continue}
if(i>0){var f=sm((H*.95-a.querySelector('.kick').getBoundingClientRect().top)/(H*.4));o=f;ty=(1-f)*28}
if(i<arts.length-1)o=Math.min(o,sm(endOf(a)/(H*.4)));
a.__ty=ty;o=Math.round(o*1000)/1000;if(o===a.__o&&!ty)continue;a.__o=o;a.style.opacity=o<1?o:'';a.style.transform=ty>.2?'translateY('+ty.toFixed(1)+'px)':''}}
function pick(){fade();var y=innerHeight*.35,c=arts[0];for(var i=0;i<arts.length;i++)if(arts[i].getBoundingClientRect().top<=y)c=arts[i];setCur(c);if(!tocEl||!tocEl.classList.contains('fade'))tocNow();if(!busy&&!done&&sent.getBoundingClientRect().top<innerHeight+1600)more();if(!busyUp&&!doneUp&&arts[0].getBoundingClientRect().top>-2*innerHeight)less()}
// 前后几页:先取来接上;页内的 id 与页内链接加上页名作前缀,免得和别的页重名
var sent=document.createElement('div');sent.className='sent';stream.appendChild(sent);
var raf=0;addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(function(){raf=0;pick()})},{passive:true});addEventListener('resize',function(){fade();wheel(false)});tocNow();wheel(true);
function grab(url){return fetch(url).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){var d=new DOMParser().parseFromString(h,'text/html'),a=d.querySelector('.stream .art');if(!a)throw 0;
var pre=a.getAttribute('data-slug')+'--',fix=function(root){[].forEach.call(root.querySelectorAll('a[href^="#"]'),function(x){x.setAttribute('href','#'+pre+x.getAttribute('href').slice(1))})};
[].forEach.call(a.querySelectorAll('[id]'),function(x){x.id=pre+x.id});
[].forEach.call(a.querySelectorAll('[aria-controls],[aria-labelledby]'),function(x){['aria-controls','aria-labelledby'].forEach(function(k){var v=x.getAttribute(k);if(v)x.setAttribute(k,pre+v)})});
fix(a);var t=d.querySelector('.toc');if(t)fix(t);var l=d.querySelector('.dtop .lang');
a=document.adoptNode(a);a.__toc=t?t.innerHTML:'';a.__title=d.title;a.__lang=l?l.getAttribute('href'):null;return a})}
function jump(y){try{scrollTo({top:y,behavior:'instant'})}catch(e){scrollTo(0,y)}}
// 地址带小节的:先落到那一节,再接前后页;接页、字体载入与浏览器自己的那次滚动都会挪开,随即校回;读者一动手,或载入后两秒,就不再校。位置照版面量,不受入场动画的位移影响
var goal=null;try{goal=document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch(e){}if(goal&&!first.contains(goal))goal=null;
function land(){if(!goal||!goal.getClientRects().length)return;var y=-(parseFloat(getComputedStyle(goal).scrollMarginTop)||0);for(var e=goal;e;e=e.offsetParent)y+=e.offsetTop;if(Math.abs(y-scrollY)>1)jump(y)}
if(goal){['wheel','touchstart','pointerdown','keydown'].forEach(function(t){addEventListener(t,function(){goal=null},{passive:true,once:true,capture:true})});addEventListener('scroll',land,{passive:true});addEventListener('load',function(){land();setTimeout(function(){goal=null},2000)});if(document.fonts&&document.fonts.ready)document.fonts.ready.then(land)}
function more(){if(busy||done)return;var last=arts[arts.length-1],nx=last.getAttribute('data-next');if(!nx){done=true;return}busy=true;
grab(nx).then(function(a){last.classList.add('gap');stream.insertBefore(a,sent);arts.push(a);pinit(a);psInit(a);psGeo();prelay();fade();land();busy=false;if(!a.getAttribute('data-next'))done=true;
if(sent.getBoundingClientRect().top<innerHeight+1600)more()}).catch(function(){busy=false;done=true;last.classList.add('keep')})}
// 前一页接在上方:插进去之后把滚动位置补回来,眼前的画面一动不动
function less(){if(busyUp||doneUp)return;var f=arts[0],pv=f.getAttribute('data-prev');if(!pv){doneUp=true;return}busyUp=true;
grab(pv).then(function(a){var k=f.querySelector('.kick'),ref=k.getBoundingClientRect().top;a.classList.add('gap');stream.insertBefore(a,f);arts.unshift(a);pinit(a);psInit(a);psGeo();prelay();var dy=k.getBoundingClientRect().top-ref;if(dy)jump(scrollY+dy);fade();land();busyUp=false;if(!a.getAttribute('data-prev'))doneUp=true;
if(arts[0].getBoundingClientRect().top>-2*innerHeight)less()}).catch(function(){busyUp=false;doneUp=true})}
new IntersectionObserver(function(es){if(es[0].isIntersecting)more()},{rootMargin:'0px 0px 1600px 0px'}).observe(sent);
// 目录里点一节:平滑滚过去,地址写成那一页自己的锚点;侧栏里点已接上来的页,滚过去,不重新打开
function goTo(el){var a=el.closest('.art'),t=(a&&a.__ty)||0,y=el.getBoundingClientRect().top,off=el.classList.contains('ps')?60:76;if(el.classList.contains('kick')&&a&&a.querySelector('.pr')){y=a.getBoundingClientRect().top;off=60}scrollTo({top:y-t+scrollY-off,behavior:'smooth'})}
if(tocEl)tocEl.addEventListener('click',function(e){var x=e.target.closest('a[href^="#"]');if(!x)return;var id=x.getAttribute('href').slice(1),el=document.getElementById(id);if(!el)return;e.preventDefault();goTo(el);var slug=curA.getAttribute('data-slug'),pre=slug+'--';try{history.replaceState(null,'',slug+'.html#'+(id.indexOf(pre)===0?id.slice(pre.length):id))}catch(z){}});
// 点侧栏、卡片或正文里指向本空间别的页的链接:那一页已接在阅读流里,就平滑滚过去;还没接上的,照常打开,由页面过渡淡出淡入
document.addEventListener('click',function(e){if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;var x=e.target.closest&&e.target.closest('a[href]');if(!x||x.target)return;var h=x.getAttribute('href')||'';if(!h||h.charAt(0)==='#'||h.indexOf('/')>=0||h.indexOf(':')>=0)return;
var q=h.split('#'),slug=q[0].replace('.html',''),frag=q[1]||'';for(var i=0;i<arts.length;i++)if(arts[i].getAttribute('data-slug')===slug){e.preventDefault();if(side)side.classList.remove('open');var el=frag?document.getElementById(arts[i]===first?frag:slug+'--'+frag):null;if(el)goTo(el);else if(i===0)scrollTo({top:0,behavior:'smooth'});else goTo(arts[i].querySelector('.kick'));return}});
land();pick();
})();
// 沙画的几页:一次手势翻一页,不论滑多滑少;同一次手势余下的惯性吞掉。页里只有固定在屏上的字与沙,翻页直接跳到下一页的位置。
// 最后一页就是页面的底;拖滚动条停在两页之间的,落到最近的一页
// 页与页之间可以夹一段照常滚动的正文(.flow):翻进来停在它的上沿(从下面翻回来停在下沿),在里面照常滚,滚到上下两头即停;下一次手势先让它淡出,再翻到相邻的一页
var th=document.querySelector('.theater');if(th)(function(){
var R=document.documentElement,bs=[].slice.call(th.children).filter(function(b){return b.classList.contains('beat')}),fl=th.querySelector('.flow'),F=null,FI=-1,out=0,wasIn=false,tT=0,turnAt=-1e9,stops=null,cur=0,prevY=scrollY,gT=0,used=false,acc=0,peak=0,last=0,rs=false,sg=0,hq=[],t0=null,tDir=0,tMode=0,st=null,pT=-1e9,pDt=1e9;
if(!bs.length)return;
function on(){return R.classList.contains('sand-on')}
function S(){if(!stops){var y=scrollY;stops=bs.map(function(b,k){return k?Math.round(b.getBoundingClientRect().top+y):0});
if(fl){var r=fl.getBoundingClientRect(),a=Math.round(r.top+y);F=[a,Math.max(a,Math.round(r.bottom+y-innerHeight))];FI=0;while(FI<stops.length&&stops[FI]<a)FI++}}return stops}
function L(){var s=S();return s[s.length-1]}
function inF(y){S();return !!F&&y>F[0]-2&&y<F[1]+2}
function near(y){var s=S(),b=0;for(var k=1;k<s.length;k++)if(Math.abs(s[k]-y)<Math.abs(s[b]-y))b=k;return b}
function jump(y){try{scrollTo({top:y,behavior:'instant'})}catch(e){scrollTo(0,y)}}
function leave(k){var s=S();if(k<0||k>=s.length)return;out=1;fl.classList.add('away');setTimeout(function(){cur=k;wasIn=false;jump(S()[k]);prevY=scrollY;fl.classList.remove('away');out=0},460)}
function page(d){var s=S(),y=scrollY,k;
if(F){if(inF(y)){leave(d>0?FI:FI-1);return}k=near(y);if(d>0&&k===FI-1&&y<F[0]){cur=-1;jump(F[0]);return}if(d<0&&k===FI&&y>F[1]){cur=-1;jump(F[1]);return}}
k=Math.max(0,Math.min(s.length-1,near(y)+d));cur=k;jump(s[k])}
function inside(d){var y=scrollY,l=L();if(inF(y))return d>0?y>=F[1]-2:y<=F[0]+2;return y<l-2||(d<0&&y<=l+2)}
// 在正文一段里滚过它的上下两头:停在那一头,这次手势余下的吞掉
function edge(y,dy){if(!inF(y))return null;if(dy>0&&y<F[1]-2&&y+dy>F[1])return F[1];if(dy<0&&y>F[0]+2&&y+dy<F[0])return F[0];return null}
addEventListener('wheel',function(e){
if(!on()||e.ctrlKey)return;var dy=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?innerHeight:1);if(!dy)return;
// 新的一次手势:真停了一下;或翻页之后先停住,又重新快起来(惯性里再划一下)。停住有三种:慢到几乎不动;换了方向;事件突然断开(比上一个间隔长三倍以上、速度掉到一半以下,是手指搭上去按停了惯性)。
// 时刻取事件自己的时间戳(手指与滚轮实际动的那一刻)。翻页时沙画备下一幕,主线程忙,浏览器把这段时间的事件并成一个、位移相加:隔得久,速度却接着上一个;真停下来的,隔得久且速度掉下去。
// 所以「停了」要隔 0.18 秒以上、且速度(位移除以相隔的时间)不到上一个的一半;隔一秒以上的、或事件本来就稀疏的(鼠标滚轮一格一格拨)一律算停。翻页后 0.7 秒内、以及 1.6 秒内比这次峰值弱一截的,都算这次手势的惯性
// 快慢看最近 50 毫秒里滚过的总量:触控板每秒上百个事件,手指刚动时一个大一个小,逐个比会把同一下错认成两下;合在一段里看,只有真停住又快起来才算。最近 50 毫秒里滚得太慢的(手指刚搭上去的轻微挪动、惯性的尾巴)不翻页
var now=e.timeStamp||performance.now(),dt=now-pT,a=Math.abs(dy)*16/Math.max(8,dt),v=0,k;pT=now;
hq.push([now,Math.abs(dy)]);while(hq[0][0]<=now-50)hq.shift();for(k=0;k<hq.length;k++)v+=hq[k][1];v=v*16/50;
var paused=dt>180&&(dt>1000||a<last*.5||pDt>100),tailing=used&&(now-turnAt<700||(now-turnAt<1600&&a<peak*.6));
if(used&&(v<2||(dy>0)!==(sg>0)||(dt>=30&&dt>=3*pDt&&a<last*.5)))rs=true;
if((paused&&!tailing)||(used&&rs&&v>=8)){used=false;acc=0;peak=0;rs=false}
gT=now;pDt=dt;peak=Math.max(peak,a);last=a;
// 正文一段淡出、还没翻过去:这次手势照样记着,余下的惯性吞掉,翻过去以后也不会再翻一页
if(out){e.preventDefault();used=true;return}
var y=scrollY,l=L(),cross=dy<0&&y>l+2&&y+dy<l,ed=edge(y,dy);
if(!inside(dy)&&!cross&&ed==null&&!used)return;
e.preventDefault();if(used)return;
if(cross){cur=S().length-1;jump(l);used=true;return}
if(ed!=null){jump(ed);used=true;return}
acc+=dy;if(Math.abs(acc)<12||v<4)return;page(acc>0?1:-1);used=true;turnAt=now;rs=false;sg=acc>0?1:-1;
},{passive:false});
addEventListener('touchstart',function(e){t0=on()&&e.touches.length===1?e.touches[0].clientY:null;tDir=0;tMode=0;tT=performance.now()},{passive:true});
addEventListener('touchmove',function(e){
if(t0==null||e.touches.length!==1)return;var d=t0-e.touches[0].clientY;
if(out){if(e.cancelable)e.preventDefault();return}
if(!tMode){var y=scrollY,l=L();if(y<l-2&&!inF(y))tMode=1;else{if(Math.abs(d)<6)return;tMode=inside(d)?1:2}}
if(tMode===1){if(e.cancelable)e.preventDefault();tDir=d}
},{passive:false});
addEventListener('touchend',function(){if(tMode===1&&Math.abs(tDir)>30)page(tDir>0?1:-1);t0=null;tMode=0;tT=performance.now()});
addEventListener('keydown',function(e){
if(!on()||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey)return;var g=e.target;if(g&&(g.isContentEditable||/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(g.tagName)))return;
var k=e.key,d=k==='ArrowDown'||k==='PageDown'||(k===' '&&!e.shiftKey)?1:k==='ArrowUp'||k==='PageUp'||(k===' '&&e.shiftKey)?-1:0;
if(d&&out){e.preventDefault();return}
if(d&&inside(d)){e.preventDefault();page(d)}
});
function settle(){if(!on()||out)return;var s=S(),y=scrollY,l=s[s.length-1];
if(y>=l-2||y<=2){if(y<=2)cur=0;else if(y<=l+2)cur=s.length-1;prevY=y;return}
if(inF(y)){cur=-1;prevY=y;return}
var b=prevY>l+2?s.length-1:near(y),to=s[b];cur=b;
if(F){[F[0],F[1]].forEach(function(f){if(Math.abs(f-y)<Math.abs(to-y)){to=f;cur=-1}})}
if(Math.abs(to-y)>2)jump(to);prevY=scrollY}
// 滚轮与手指带着的滚动(浏览器平滑滚动、惯性)冲过正文一段的上下沿:停在沿上,这次手势余下的吞掉;拖滚动条的不管,由 settle 落位
addEventListener('scroll',function(){if(F&&on()&&!out){var y=scrollY,now=performance.now();if(wasIn&&(now-gT<400||now-tT<1200)&&(y>F[1]+2||y<F[0]-2)){jump(y>F[1]?F[1]:F[0]);used=true;gT=now}wasIn=inF(scrollY)}clearTimeout(st);st=setTimeout(settle,160)},{passive:true});
var rt=null;addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){var was=scrollY<=L()+2;stops=null;if(on()&&was&&cur>=0)jump(S()[cur])},220)});
if(window.ResizeObserver)new ResizeObserver(function(){stops=null}).observe(th);
setTimeout(function(){cur=inF(scrollY)?-1:near(scrollY);settle()},300);
})();
// 下载页:三个系统的标志切换整页;macOS 里再在 dmg 与 pkg 之间切换,安装步骤跟着换
// 使用页:两种用法。地址带 #agent 或 #desktop 选中那一种;带系统名的进桌面客户端;默认通过 AI Agent
var mm=document.querySelector('main[data-mode]');if(mm)(function(){var mb=mm.querySelectorAll('.modes [data-mode]'),bars=mm.querySelectorAll('.modes'),plat=['macos','windows','linux','android'];
function xin(els){[].forEach.call(els,function(x){x.classList.remove('x-out','x-in');void x.offsetWidth;x.classList.add('x-in')})}
var busy=0;function setm(m,mark,anim){[].forEach.call(mb,function(b){b.setAttribute('aria-selected',b.getAttribute('data-mode')===m)});[].forEach.call(bars,function(x){x.style.setProperty('--i',m==='desktop'?1:0)});if(mark&&location.hash!=='#'+m)history.replaceState(null,'','#'+m);
var cur=mm.getAttribute('data-low');mm.setAttribute('data-mode',m);clearTimeout(busy);
if(!anim||cur===m||!cur){mm.setAttribute('data-low',m);return}
var lo=mm.querySelectorAll('.mlow[data-m="'+cur+'"]');[].forEach.call(lo,function(x){x.classList.add('x-out')});
busy=setTimeout(function(){mm.setAttribute('data-low',m);[].forEach.call(lo,function(x){x.classList.remove('x-out')});xin(mm.querySelectorAll('.mlow[data-m="'+m+'"]'))},170)}
function fromHash(){var h=location.hash.slice(1);h=h.slice(h.lastIndexOf('-')+1);if(h==='desktop'||plat.indexOf(h)>=0||h==='files'||h==='install'||h==='check')return'desktop';if(h==='agent')return'agent';return null}
setm(fromHash()||'agent',false);
mm.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-mode]');if(!b||b===mm)return;setm(b.getAttribute('data-mode'),true,true);if(b.classList.contains('tomode'))scrollTo({top:0,behavior:'smooth'})});
addEventListener('hashchange',function(){var m=fromHash();if(m)setm(m,false)})})();
// 使用页:模拟和 AI Agent 的一段对话,一句句浮现,旧的往上推走;看不见时停,播完一轮从头再来;偏好减少动效的只给静态的几句
(function(){var ws=[].slice.call(document.querySelectorAll('.chatw'));if(!ws.length)return;var still=matchMedia('(prefers-reduced-motion:reduce)').matches,gate=[];
function seen(w){var r=w.getBoundingClientRect();return r.height>0&&r.bottom>0&&r.top<innerHeight}
[].forEach.call(document.querySelectorAll('.chat2'),function(c){new IntersectionObserver(function(){flush()},{threshold:[0,.25]}).observe(c)});
function flush(){gate=gate.filter(function(g){if(g.w.classList.contains('on')&&seen(g.w)){g.r();return false}return true})}
function esc(s){return s.replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
function play(w){var box=w.querySelector('.chat'),st=box.querySelector('.stream'),cv=JSON.parse(box.getAttribute('data-convo'));
function nap(ms){return new Promise(function(r){setTimeout(function(){gate.push({w:w,r:r});flush()},ms)})}
function el(cls,h){var d=document.createElement('div');d.className='msg '+cls;d.innerHTML=h;st.appendChild(d);void d.offsetWidth;d.classList.add('in');while(st.children.length>9)st.removeChild(st.firstElementChild);return d}
(async function(){await nap(400);for(;;){st.classList.add('out');await nap(500);st.innerHTML='';st.classList.remove('out');await nap(500);
for(var i=0;i<cv.length;i++){var u=cv[i];el('me','<p>'+esc(u[0])+'</p>'+u[1]);await nap(900);
var ty=el('ai typing','<span class="who">AI Agent</span><p><i></i><i></i><i></i></p>');await nap(1100+Math.min(1400,(u[2].length+u[3].length/12)*18));
ty.innerHTML='<span class="who">AI Agent</span><p>'+esc(u[2])+'</p>'+u[3];ty.classList.remove('typing');await nap(2000+Math.min(1800,(u[2].length+u[3].length/10)*22))}
await nap(1800)}})()}
function pick(w){[].forEach.call(w.parentNode.querySelectorAll('.chatw'),function(x){var on=x===w;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)});flush()}
var narrow=matchMedia('(max-width:860px)');window.__chatPick=pick;
ws.forEach(function(w){w.addEventListener('click',function(){if(!narrow.matches&&!w.classList.contains('on'))pick(w)});w.addEventListener('keydown',function(e){if(!narrow.matches&&(e.key==='Enter'||e.key===' ')){e.preventDefault();pick(w)}})});
addEventListener('scroll',flush,{passive:true});addEventListener('resize',flush);document.addEventListener('click',function(){setTimeout(flush,60)});
[].forEach.call(document.querySelectorAll('.chat2.rail'),function(r){var wr=r.parentNode,c=r.querySelectorAll('.chatw'),f=c[0],l=c[c.length-1],t=0;
function upd(){var m=r.scrollWidth-r.clientWidth,p=m>1?r.scrollLeft/m:0;wr.style.setProperty('--a',m>1?p.toFixed(3):0);wr.style.setProperty('--b',m>1?(1-p).toFixed(3):0);f.classList.toggle('peek',m>1&&p>.5);l.classList.toggle('peek',m>1&&p<=.5)}
function end(){var m=r.scrollWidth-r.clientWidth;if(m<=1||narrow.matches)return;if(r.scrollLeft>=m-2){if(!l.classList.contains('on'))pick(l)}else if(r.scrollLeft<=2&&l.classList.contains('on'))pick(f)}
r.addEventListener('scroll',function(){upd();clearTimeout(t);t=setTimeout(end,160);flush()},{passive:true});
r.addEventListener('click',function(e){var w=e.target.closest&&e.target.closest('.chatw');if(!w||narrow.matches||!w.classList.contains('peek'))return;r.scrollTo({left:w===l?r.scrollWidth:0,behavior:'smooth'})});
addEventListener('resize',upd);upd()});
if(!still)ws.forEach(play)})();
// 使用页:视口里正在看的那一节实,其余几节淡成半透明;按视口 45% 那条线落在哪一节判断,滚到底时取最后一节
(function(){var main=document.querySelector('main.dl');if(!main)return;main.classList.add('focus');var cur=null,tk=0;
main.addEventListener('animationend',function(e){if(e.target.classList.contains('rise'))e.target.classList.add('done')});
function S(x){return x.getAttribute('data-s')}
function pick(){tk=0;var nar=matchMedia('(max-width:860px)').matches,all=[].filter.call(main.querySelectorAll('.herog,.sec'),function(x){return x.offsetParent}),ss=[];all.forEach(function(x){if(S(x)==='next'||S(x)==='files')return;if(nar&&S(x)==='talk')[].push.apply(ss,x.querySelectorAll('.chatw'));else ss.push(x)});if(!ss.length)return;var y=innerHeight*.45,best=ss[0],bd=1e9;
if(innerHeight+scrollY>=document.documentElement.scrollHeight-4)best=ss[ss.length-1];else var fl=all.filter(function(x){return S(x)==='files'})[0],nx=all.filter(function(x){return S(x)==='next'})[0];ss.forEach(function(x,i){var r=x.getBoundingClientRect(),top=r.top,bot=r.bottom;if(i===0&&fl)bot=fl.getBoundingClientRect().bottom;if(i===ss.length-1&&nx)bot=nx.getBoundingClientRect().bottom;var d=top>y?top-y:bot<y?y-bot:0;if(d<bd){bd=d;best=x}});
if(best!==cur){var tail=ss[ss.length-1],chat=best.classList.contains('chatw');all.forEach(function(x){x.classList.toggle('cur',x===best||(S(x)==='next'&&best===tail)||(S(x)==='files'&&best===ss[0])||(S(x)==='talk'&&chat))});if(chat&&window.__chatPick)window.__chatPick(best);cur=best}}
function ask(){if(!tk)tk=requestAnimationFrame(pick)}
addEventListener('scroll',ask,{passive:true});addEventListener('resize',ask);main.addEventListener('click',function(){setTimeout(function(){cur=null;pick()},260)});pick()})();
// 使用页:提示词分云端电脑与本机两份,卡片上切换,全文跟着换;选中的记在本机
(function(){var m=document.querySelector('main[data-pv]');if(!m)return;var k='pv';function set(v){m.setAttribute('data-pv',v);[].forEach.call(m.querySelectorAll('.pvsw [data-pv]'),function(b){b.setAttribute('aria-selected',b.getAttribute('data-pv')===v)})}
try{var s=localStorage.getItem(k);if(s==='local'||s==='cloud')set(s)}catch(e){}
m.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.pvsw [data-pv]');if(!b)return;e.stopPropagation();set(b.getAttribute('data-pv'));try{localStorage.setItem(k,b.getAttribute('data-pv'))}catch(x){}})})();
var pb=document.querySelectorAll('.plats [data-plat]');if(pb.length)(function(){
var have=[].map.call(pb,function(b){return b.getAttribute('data-plat')});
function guess(){var u=((navigator.userAgentData&&navigator.userAgentData.platform)||navigator.platform||'')+' '+navigator.userAgent;if(/android/i.test(u))return'android';if(/mac|iphone|ipad/i.test(u))return'macos';if(/win/i.test(u))return'windows';return'linux'}
var pt=0;function set(p,mark,anim){if(have.indexOf(p)<0)p=p==='android'&&have.indexOf('linux')>=0?'linux':have[0];[].forEach.call(pb,function(b){b.setAttribute('aria-selected',b.getAttribute('data-plat')===p)});[].forEach.call(document.querySelectorAll('.plats'),function(bar){var bs=[].map.call(bar.querySelectorAll('[data-plat]'),function(b){return b.getAttribute('data-plat')});bar.style.setProperty('--i',Math.max(0,bs.indexOf(p)))});var all=document.querySelectorAll('.pl[data-plat]');
if(anim){var out=[].filter.call(all,function(x){return !x.hidden&&x.getAttribute('data-plat')!==p});out.forEach(function(x){x.classList.add('x-out')});clearTimeout(pt);pt=setTimeout(function(){[].forEach.call(all,function(x){x.classList.remove('x-out');var s=x.getAttribute('data-plat')===p;if(s&&x.hidden){x.hidden=false;x.classList.remove('x-in');void x.offsetWidth;x.classList.add('x-in')}else if(!s)x.hidden=true})},170)}
else[].forEach.call(all,function(x){x.hidden=x.getAttribute('data-plat')!==p});if(mark&&location.hash!=='#'+p)history.replaceState(null,'','#'+p)}
var h=location.hash.slice(1);set(have.indexOf(h)>=0?h:guess(),false);
[].forEach.call(pb,function(b){b.addEventListener('click',function(){set(b.getAttribute('data-plat'),true,true)})});
addEventListener('hashchange',function(){var h=location.hash.slice(1);if(have.indexOf(h)>=0)set(h,false)});
})();
var gv=document.querySelectorAll('.get [data-f]');if(gv.length)(function(){
function pk(o){var q=o.split(':')[0];[].forEach.call(document.querySelectorAll('.seg'),function(g){if(!g.querySelector('[data-pk="'+q+'"]'))return;[].forEach.call(g.querySelectorAll('[data-pk]'),function(b){b.setAttribute('aria-selected',b.getAttribute('data-pk')===q)});[].forEach.call(g.parentNode.querySelectorAll('.osp[data-pk]'),function(p){p.hidden=p.getAttribute('data-pk')!==q})});
[].forEach.call(document.querySelectorAll('.get .pl'),function(pl){var v=pl.querySelector('.get-v[data-pk="'+o+'"]');if(v)[].forEach.call(pl.querySelectorAll('.get-v'),function(x){x.hidden=x!==v})})}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-to]');if(b){e.preventDefault();var v=document.querySelector('.get [data-f="'+b.getAttribute('data-to')+'"]');if(v)pk(v.getAttribute('data-pk'));return}
var s=e.target.closest&&e.target.closest('.seg [data-pk]');if(s)pk(s.getAttribute('data-pk'))});
})();
[].forEach.call(document.querySelectorAll('.drop[data-verify]'),function(z){
var inp=z.querySelector('input'),out=z.parentNode.querySelector('.out'),list={};
[].forEach.call((z.closest('.pane')||document).querySelectorAll('[data-sha]'),function(e){list[e.getAttribute('data-file')]=e.getAttribute('data-sha')});
z.addEventListener('dragover',function(e){e.preventDefault();z.classList.add('hot')});
z.addEventListener('dragleave',function(){z.classList.remove('hot')});
z.addEventListener('drop',function(e){e.preventDefault();z.classList.remove('hot');if(e.dataTransfer.files[0])run(e.dataTransfer.files[0])});
inp.addEventListener('change',function(){if(inp.files[0])run(inp.files[0])});
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function row(k,v){return '<div><span class="k">'+k+'</span>'+v+'</div>'}
function run(f){out.hidden=false;out.innerHTML=row(T('结果','Result'),'<span>'+T('正在计算…','Computing…')+'</span>');
f.arrayBuffer().then(function(b){return crypto.subtle.digest('SHA-256',b)}).then(function(d){var h=Array.prototype.map.call(new Uint8Array(d),function(x){return('0'+x.toString(16)).slice(-2)}).join(''),w=list[f.name],same=Object.keys(list).filter(function(k){return list[k]===h})[0];
var v=w===h?'<span class="ok">'+T('与发布清单一致','Matches the release list')+'</span>':same?'<span class="ok">'+T('与发布清单里的 ','Matches ')+esc(same)+T(' 一致',' in the release list')+'</span>':w===undefined?'<span class="bad">'+T('这个文件在发布清单之外','This file is outside the release list')+'</span>':'<span class="bad">'+T('与发布清单不一致。请删掉它，重新下载。','Does not match the release list. Delete it and download again.')+'</span>';
out.innerHTML=row(T('结果','Result'),v)+row(T('文件','File'),'<span>'+esc(f.name)+'</span>')+row('SHA-256','<span class="hash">'+h+'</span>');},function(){out.innerHTML=row(T('结果','Result'),'<span class="bad">'+T('这个文件读取失败','This file could not be read')+'</span>');});}
});
})();
