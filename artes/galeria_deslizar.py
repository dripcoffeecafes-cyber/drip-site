# Galeria das páginas de produto (Adriano, 28/11): no celular a foto acompanha o dedo; setas, contador e troca lateral.
# Usa os botões das miniaturas (.mi button): cada passo é um clique na miniatura seguinte, então o resto da página não muda.
# 06/12: a foto que sai e a vizinha que entra vão numa camada do tamanho do quadro, com fundo areia, e andam a largura
# inteira do quadro. Assim a arte do sachê liso (menor, centralizada) e as fotos (quadro todo) não mudam de tamanho nem
# de lugar no meio da troca. Na arte com o seu texto, a arte viva (.arte-viva) anda junto com o sachê.
GAL = """<style>.gal .pr{position:relative;touch-action:pan-y pinch-zoom;user-select:none;-webkit-user-select:none}.gal .pr img{-webkit-user-drag:none}.gal .pr .gal-cam{position:absolute;left:0;top:0;width:100%;height:100%;margin:0;display:flex;align-items:center;justify-content:center;background:#EDE6DC;z-index:2;overflow:hidden}.gal .gal-bt{position:absolute;top:50%;transform:translateY(-50%);z-index:3;width:34px;height:34px;border-radius:50%;border:0;background:rgba(30,20,16,.22);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0;opacity:.85;transition:opacity .2s,background .2s}.gal .gal-bt:hover{opacity:1;background:rgba(30,20,16,.4)}.gal .gal-ant{left:8px}.gal .gal-prox{right:8px}.gal .gal-bt svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}.gal .gal-n{position:absolute;bottom:10px;left:50%;transform:translateX(-50%);z-index:3;background:rgba(30,20,16,.35);color:#fff;font-size:10.5px;letter-spacing:.06em;padding:3px 10px}</style>
<script>(function(){var im=document.getElementById('foto');if(!im)return;var pr=im.closest('.pr'),bs=[].slice.call(document.querySelectorAll('.mi button'));if(!pr||bs.length<2)return;
pr.style.overflow='hidden';
function at(){for(var i=0;i<bs.length;i++){if(bs[i].getAttribute('aria-current')==='true')return i}return 0}
var n=document.createElement('span');n.className='gal-n';pr.appendChild(n);function conta(){n.textContent=(at()+1)+' / '+bs.length}
var calmo=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,dir=0,cl=null,T='transform .42s cubic-bezier(.22,.7,.2,1)';
function pre(i){var b=bs[(i+bs.length)%bs.length];if(b&&b.dataset.src){var x=new Image();x.src=b.dataset.src}}
function va(){var v=pr.querySelector(':scope>.arte-viva');return v&&!v.hidden?v:null}
function tira(e){if(e&&e.parentNode)e.parentNode.removeChild(e)}
/* camada do tamanho do quadro com uma foto; na arte escolhida, leva junto uma cópia da arte viva no mesmo lugar */
function camada(src,cena,x,comViva){var w=document.createElement('div'),i=new Image();w.className='gal-cam';w.setAttribute('aria-hidden','true');i.alt='';i.decoding='sync';if(cena)i.className='cena';i.src=src;w.appendChild(i);
  w.style.transition='none';w.style.transform='translateX('+x+'px)';pr.appendChild(w);
  var v=comViva&&pr.querySelector(':scope>.arte-viva');if(v){var c=v.cloneNode(true);c.hidden=false;c.style.transform='none';c.style.transition='none';w.appendChild(c);
    var cola=function(){c.style.left=i.offsetLeft+'px';c.style.top=i.offsetTop+'px';c.style.width=i.offsetWidth+'px';c.style.height=i.offsetHeight+'px';if(window.dripArteViva)window.dripArteViva(c)};
    if(i.complete&&i.naturalWidth)cola();else i.addEventListener('load',cola,{once:true})}
  return w}
/* antes de a miniatura trocar a foto: cobre o quadro com a foto atual, para ela sair pelo lado enquanto a nova entra */
function copia(){if(calmo)return;tira(cl);cl=camada(im.currentSrc||im.src,/\\bcena\\b/.test(im.className),0,!!va())}
function mexe(x,t){[im,pr.querySelector(':scope>.arte-viva')].forEach(function(e){if(e){e.style.transition=t;e.style.transform='translateX('+x+'px)'}})}
function corre(){if(calmo||!dir)return;var d=dir,c=cl,W=pr.clientWidth;dir=0;mexe(d*W,'none');void im.offsetWidth;
requestAnimationFrame(function(){mexe(0,T);if(c){c.style.transition=T;c.style.transform='translateX('+(-d*W)+'px)';setTimeout(function(){tira(c);if(cl===c)cl=null},460)}})}
var arr=false;bs.forEach(function(b,i){b.addEventListener('click',function(){var a=at();if(i!==a&&!arr){dir=i>a?1:-1;copia()}setTimeout(function(){conta();if(im.complete)corre();else im.addEventListener('load',corre,{once:true});pre(i+1);pre(i-1)},0)})});
function vai(d){var a=at(),k=(a+d+bs.length)%bs.length;bs[k].click();if(!calmo){dir=d}}
[['gal-ant',-1,'M15 5l-7 7 7 7','Foto anterior'],['gal-prox',1,'M9 5l7 7-7 7','Próxima foto']].forEach(function(s){var b=document.createElement('button');b.type='button';b.className='gal-bt '+s[0];b.setAttribute('aria-label',s[3]);b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+s[2]+'"/></svg>';b.addEventListener('click',function(e){e.preventDefault();vai(s[1])});pr.appendChild(b)});
/* Celular: a foto acompanha o dedo; a vizinha aparece ao lado e, ao soltar, completa a troca ou volta */
var x0=null,y0=0,dx=0,modo=0,viz={},W=0,t0=0,tu=0,xu=0,vel=0,EM='transform .3s cubic-bezier(.22,.7,.2,1)';
function lado(d){var b=bs[(at()+d+bs.length)%bs.length];return camada(b.dataset.src,b.dataset.cena!=='0',d*W,!!b.dataset.previa)}
function poe(x,t){mexe(x,t);[-1,1].forEach(function(d){if(viz[d]){viz[d].style.transition=t;viz[d].style.transform='translateX('+(x+d*W)+'px)'}})}
function limpa(){[-1,1].forEach(function(d){tira(viz[d])});viz={}}
/* Zoom de pinça: liberado na foto; com a página ampliada o dedo arrasta a foto, sem trocar */
var vv=window.visualViewport;function amp(){return vv&&vv.scale>1.05}function ta(){pr.style.touchAction=amp()?'auto':''}if(vv)vv.addEventListener('resize',ta);
function solta(){if(x0===null)return;x0=null;if(modo===1){poe(0,EM);setTimeout(limpa,320)}modo=0}
pr.addEventListener('touchstart',function(e){if(e.touches.length>1||amp()){solta();return}var t=e.touches[0];x0=t.clientX;y0=t.clientY;dx=0;modo=0;W=pr.clientWidth;t0=tu=Date.now();xu=x0;vel=0},{passive:true});
pr.addEventListener('touchmove',function(e){if(x0===null)return;if(e.touches.length>1){solta();return}var t=e.touches[0],mx=t.clientX-x0,my=t.clientY-y0;
if(!modo){if(Math.abs(mx)<8&&Math.abs(my)<8)return;modo=Math.abs(mx)>Math.abs(my)?1:2;if(modo===1){tira(cl);cl=null;limpa();viz[-1]=lado(-1);viz[1]=lado(1)}}
if(modo!==1)return;if(e.cancelable)e.preventDefault();var ag=Date.now();if(ag>tu){vel=0.6*vel+0.4*(t.clientX-xu)/(ag-tu)}tu=ag;xu=t.clientX;dx=mx;poe(dx,'none')},{passive:false});
pr.addEventListener('touchcancel',solta,{passive:true});
pr.addEventListener('touchend',function(){if(x0===null)return;x0=null;if(modo!==1){modo=0;return}modo=0;
var rap=Math.abs(vel)>0.25&&(vel<0)===(dx<0)&&Date.now()-tu<120;if(Math.abs(dx)>W*0.12||(rap&&Math.abs(dx)>12)){var d=dx<0?1:-1,falta=W-Math.abs(dx),ms=Math.max(180,Math.min(380,rap?falta/Math.max(Math.abs(vel),0.8):falta*0.9));poe(-d*W,'transform '+ms+'ms cubic-bezier(.15,.75,.25,1)');setTimeout(function(){
/* a vizinha (camada por cima) fica parada no lugar enquanto a foto principal troca por baixo e carrega */
var v=viz[d];delete viz[d];limpa();viz[d]=v;arr=true;bs[(at()+d+bs.length)%bs.length].click();arr=false;dir=0;mexe(0,'none');
var fim=function(){setTimeout(limpa,30)};if(im.complete)fim();else im.addEventListener('load',fim,{once:true});conta();pre(at()+d)},ms+20)}
else{poe(0,EM);setTimeout(limpa,320)}},{passive:true});
pre(1);pre(-1);conta()})();</script>"""
