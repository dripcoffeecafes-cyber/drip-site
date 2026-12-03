#!/usr/bin/env python3
"""Gera /modelos/<tema>/ da linha arte pronta adaptável a partir de catalogo/adaptaveis.json.

Cabeçalho, estilos e rodapé vêm da página do Pitágoras (mesmo padrão das artes prontas).
Cada modelo é um SVG em assets/img/adaptaveis/<tema>/<modelo>.svg; os textos editáveis têm
id="t-<campo>" (n1, n2, i1, i2, nn, data, dd, mm). A prévia muda enquanto o cliente digita.
Rodar: python3 artes/gerar_paginas_adaptavel.py
"""
import json, re, html
from pathlib import Path

R = Path(__file__).resolve().parent.parent
CFG = json.loads((R / 'catalogo/adaptaveis.json').read_text())
BASE = (R / 'modelos/pitagoras/index.html').read_text()

head_end = BASE.index('<main class="wrap">')
foot_ini = BASE.index('<footer>')
foot_fim = BASE.rindex('<script>')
CAB = BASE[:head_end]
ROD = BASE[foot_ini:foot_fim]

# o cabeçalho do Pitágoras traz SEO e dados estruturados próprios: troca pelos do tema
CAB = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', CAB, flags=re.S)
CAB = re.sub(r'<link rel="preload" as="image"[^>]*>\n', '', CAB)
CAB = re.sub(r'<meta property="product:price:[^>]*>\n', '', CAB)


def svg_modelo(tema, m):
    s = (R / f'assets/img/adaptaveis/{tema}/{m}.svg').read_text().strip()
    return s.replace('{IMG}', f'../../assets/img/adaptaveis/{tema}/')


from PIL import Image as _I
BASES = {k: ['../../assets/img/adaptaveis/bases/' + k + '.webp', round(_I.open(R / f'assets/img/adaptaveis/bases/{k}.webp').width / 1000, 4)]
         for k in ('kraft-classico', 'kraft-premium', 'branco-premium')}
CSS = """<style>
.saq{position:relative;width:min(100%,340px);margin:0 auto;isolation:isolate;filter:drop-shadow(0 12px 18px rgba(40,25,15,.25))}
.saq .base{display:block;width:100%;height:100%;object-fit:fill}
.saq .arte{position:absolute;inset:4%;mix-blend-mode:multiply;opacity:.93}
.saq .arte svg{display:block;width:100%;height:100%;filter:none}
.mods .saq{width:100%;filter:drop-shadow(0 3px 4px rgba(40,25,15,.2))}
@media(max-width:900px){.ad .previa .saq{width:auto;height:34vh;height:34svh}}
.ad{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:start;padding:8px 0 56px}
@media(max-width:900px){.ad{grid-template-columns:1fr;gap:22px}}
.ad .previa{position:sticky;top:90px;background:linear-gradient(#f3eee7,#e9e2d8);padding:28px;display:flex;justify-content:center}
@media(max-width:900px){.ad .previa{top:58px;z-index:30;padding:10px;margin:0 -20px;box-shadow:0 6px 12px -8px rgba(0,0,0,.25)}}

.ad .previa .selo-p{position:absolute;z-index:2;left:12px;top:12px;font:500 11px 'Outfit',sans-serif;letter-spacing:.14em;text-transform:uppercase;background:#fff;padding:5px 9px;color:var(--cafe)}
.mods{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:6px 0 20px}.mods small{display:block;font-size:11px;color:var(--apoio);line-height:1.3;margin-top:2px}.mods .mini{display:flex;align-items:center;justify-content:center;aspect-ratio:2/3;margin-bottom:6px;background:#f3eee7;padding:6px}.mods .mini .saq{width:auto;height:100%}
.mods button{border:1px solid var(--borda);background:#fff;padding:8px 8px 6px;cursor:pointer;font:400 13px/1.3 'Outfit',sans-serif;color:var(--texto)}
.mods button svg{width:100%;height:auto;display:block;margin-bottom:6px}
.mods button[aria-pressed="true"]{border-color:var(--cafe);box-shadow:inset 0 0 0 1px var(--cafe);color:var(--ink)}
.rot{display:block;font:500 12px 'Outfit',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--ink);margin:0 0 8px}
.cps{display:grid;gap:12px;margin-bottom:18px}
.cp label{display:flex;justify-content:space-between;font:400 14px 'Outfit',sans-serif;color:var(--texto);margin-bottom:5px}
.cp label small{color:var(--apoio)}
.cp input{width:100%;padding:13px 14px;border:1px solid var(--borda);border-radius:0;font:400 16px 'Open Sans',sans-serif;color:var(--ink);background:#fff}
.cp input:focus{outline:2px solid var(--cafe);outline-offset:-1px;border-color:var(--cafe)}
.conf{display:flex;gap:10px;align-items:flex-start;padding:14px;background:var(--papel);border:1px solid var(--borda);font-size:14px;line-height:1.5;cursor:pointer;margin:4px 0 6px}
.conf input{width:20px;height:20px;margin:1px 0 0;accent-color:var(--cafe);flex:none}
.conf.erro{border-color:#b3261e;background:#fdf3f2}
.msg-erro{color:#b3261e;font-size:13.5px;min-height:20px;margin:2px 0 4px}
.preco-nota{font-size:14px;color:var(--apoio);margin:6px 0 0}
.ad .previa .selo-p{}@media(max-width:900px){.ad .previa .selo-p{display:none}}
.teste{background:#fff4d6;border:1px dashed #c99a1e;padding:10px 12px;font-size:13px;margin-bottom:14px}
</style>
"""


def pagina(t):
    tema = t['slug']
    mods = t['modelos']
    svgs = {m['slug']: svg_modelo(tema, m['slug']) for m in mods}
    url = f'https://driplabel.bloomingclub.com.br/modelos/{tema}/'
    e = html.escape

    cab = CAB
    cab = re.sub(r'<title>.*?</title>', f'<title>{e(t["titulo_seo"])}</title>', cab)
    cab = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + e(t['descricao_seo']), cab)
    cab = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + e(t['descricao_seo']), cab)
    cab = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + e(t['nome']) + ' | Drip Coffee Label', cab)
    cab = cab.replace('/modelos/pitagoras/', f'/modelos/{tema}/')
    if t.get('teste'):
        cab = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex, nofollow">', cab)
    cab = cab.replace('</head>', '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,400&family=Cormorant+SC:wght@500&family=Great+Vibes&family=Pinyon+Script&family=Lora:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">\n' + CSS + '</head>', 1)

    campos = ''.join(
        f'<div class="cp"><label for="c-{c["id"]}"><span>{e(c["rotulo"])}</span>'
        + ('' if c.get('tipo') == 'data' else f'<small class="js-conta" data-c="{c["id"]}">0/{c["max"]}</small>')
        + '</label>'
        + (f'<input id="c-{c["id"]}" type="date" required>' if c.get('tipo') == 'data'
           else f'<input id="c-{c["id"]}" type="text" maxlength="{c["max"]}" autocomplete="off" placeholder="Ex.: {e(c["exemplo"])}" required>')
        + '</div>' for c in t['campos'])
    botoes = ''.join(f'<button type="button" data-m="{m["slug"]}" aria-pressed="{str(i == 0).lower()}"><span class="mini"></span>{e(m["nome"])}<small>{e(CFG["saches"][m["sache"]])}</small></button>' for i, m in enumerate(mods))

    tem_preco = any((t.get('faixas') or {}).values())
    preco_html = ('<div class="tot"><span class="js-un"></span><b class="js-tot tnum"></b></div>' if tem_preco
                  else '<div class="tot"><span>Preço por sachê</span><b class="tnum">no carrinho</b></div>')
    teste_html = ('<p class="teste"><b>Protótipo (ramo de teste).</b> Preço ainda sem tabela; o carrinho usa os produtos da arte pronta do mesmo sachê e o pedido vai marcado TESTE.</p>'
                  if t.get('teste') else '')

    main = f'''<main class="wrap">
  <nav class="migalha" aria-label="Você está em"><a href="../../">Início</a> / <a href="../">Modelos</a> / {e(t["nome"])}</nav>
  <div class="ad pp" data-modelo="{tema}">
    <div class="previa" aria-live="polite"><span class="selo-p">Prévia da sua arte</span><div class="js-previa" role="img" aria-label="Prévia do sachê com os textos digitados"></div></div>
    <div class="info">
      {teste_html}<span class="olho">{e(t["olho"])}</span>
      <h1>{e(t["nome"])}</h1>
      <p class="med"><span class="js-sache">{e(CFG["saches"][mods[0]["sache"]])} cm</span> · a partir de {CFG["min"]} sachês</p>
      <p class="res">{e(t["resumo"])}</p>
      <span class="rot">1. Escolha a arte</span>
      <div class="mods" role="group" aria-label="Modelos">{botoes}</div>
      <span class="rot">2. Escreva os textos</span>
      <div class="cps">{campos}</div>
      <label class="conf"><input type="checkbox" class="js-ok"><span>Conferi os nomes e a data. A arte será impressa <b>exatamente como na prévia</b>, sem prova antes da produção.</span></label>
      <p class="msg-erro js-erro" role="alert"></p>
      <span class="rot">3. Quantidade</span>
      <div class="linha-q">
        <div class="stepper"><button type="button" data-passo="-1" aria-label="Menos {CFG["passo"]} sachês">−</button><output class="js-n tnum">{CFG["min"]} sachês</output><button type="button" data-passo="1" aria-label="Mais {CFG["passo"]} sachês">+</button></div>
        {preco_html}
      </div>
      <a class="btn btn-cafe js-comprar" data-produto="{tema}" href="#">Comprar</a>
      <a class="btn btn-linha js-zap" data-origem="pagina-{tema}" href="#" target="_blank" rel="noopener">Falar com a gente</a>
      <ul class="gar">
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Você vê a arte pronta antes de comprar. Sem arquivo, sem espera de prova.</span></li>
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Pronto em {CFG["prazo_dias"]} dias úteis depois da confirmação do pagamento, mais o prazo da transportadora, calculado pelo CEP no carrinho.</span></li>
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Café especial 80+ pontos SCA, de origem única.</span></li>
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Quer monograma, outra fonte ou a sua própria arte? Veja os <a href="../" style="text-decoration:underline">modelos personalizados</a>.</span></li>
      </ul>
    </div>
  </div>
</main>
<section class="sec cinza">
  <div class="wrap">
    <div class="cab"><span class="olho">Dúvidas</span><h2>Antes de pedir</h2></div>
    <div class="faq"><details><summary>O que posso alterar na arte?</summary><p>Os nomes e a data. Desenho, fonte e cores são os do modelo escolhido. Para monograma ou arte própria, veja os modelos personalizados.</p></details><details><summary>Tem prova antes de produzir?</summary><p>Não precisa: a prévia da página já é a arte final. Imprimimos exatamente o que você digitou, por isso confira com calma antes de comprar.</p></details><details><summary>Qual é a quantidade mínima?</summary><p>A partir de {CFG["min"]} sachês, de {CFG["passo"]} em {CFG["passo"]}.</p></details><details><summary>Qual é o prazo?</summary><p>Produzimos em {CFG["prazo_dias"]} dias úteis depois da confirmação do pagamento. Em seguida vem o prazo da transportadora, que aparece no carrinho depois de informar o CEP.</p></details><details><summary>Tem nota fiscal?</summary><p>Sim, em todos os pedidos, para empresa ou pessoa física.</p></details></div>
  </div>
</section>
'''

    js_cfg = {
        'n': t['nome'], 'tema': tema, 'teste': bool(t.get('teste')),
        'prod': CFG['produtos'], 'sn': CFG['saches'], 'fx': t.get('faixas') or {}, 'min': CFG['min'], 'passo': CFG['passo'],
        'svg': svgs, 'bases': BASES, 'nomes': {m['slug']: m['nome'] for m in mods}, 'sache': {m['slug']: m['sache'] for m in mods},
        'campos': t['campos'],
    }
    script = '<script>\n(function(){\nvar A=' + json.dumps(js_cfg, ensure_ascii=False) + ''';
var MES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
var UTM='utm_source=drip-landing&utm_medium=site&utm_campaign=brindes&utm_content=pagina-'+A.tema;
var brl=function(v){return v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'})};
document.querySelectorAll('.js-zap').forEach(function(a){a.href='https://wa.me/5554997081666?text='+encodeURIComponent('Olá! Vim pelo site da Drip Coffee Label e tenho uma dúvida sobre o '+A.n+'.')});
var c=document.querySelector('.pp'),pv=c.querySelector('.js-previa'),mod=Object.keys(A.svg)[0],q=A.min,menos=c.querySelector('[data-passo="-1"]');
function val(id){var i=document.getElementById('c-'+id);return i?i.value.trim():''}
function ex(id){for(var k=0;k<A.campos.length;k++)if(A.campos[k].id===id)return A.campos[k].exemplo;return ''}
function vd(){var v=val('data')||ex('data');var p=v.split('-');return p.length===3?{d:+p[2],m:+p[1],a:p[0]}:null}
function z(n){return (n<10?'0':'')+n}
function up(s){return s.toLocaleUpperCase('pt-BR')}
function svgDe(m){var b=A.bases[A.sache[m]];return '<div class="saq" style="aspect-ratio:'+b[1]+'"><img class="base" src="'+b[0]+'" alt=""><div class="arte">'+A.svg[m]+'</div></div>'}
function cabe(el){var w=+el.getAttribute('data-w');if(!w)return;var f=+el.getAttribute('data-f0')||+el.getAttribute('font-size');el.setAttribute('data-f0',f);el.setAttribute('font-size',f);
  try{var l=el.getComputedTextLength();if(l>w)el.setAttribute('font-size',(f*w/l).toFixed(2))}catch(e){}}
function preenche(raiz){var n1=val('n1')||ex('n1'),n2=val('n2')||ex('n2'),d=vd();
  raiz.querySelectorAll('[data-t]').forEach(function(el){var t=el.getAttribute('data-t');if(t==='par')return;var ls=el.getAttribute('letter-spacing'),cx=ls&&ls!=='0',s='';
    if(t==='n1')s=cx?up(n1):n1;else if(t==='n2')s=cx?up(n2):n2;else if(t==='e_n2')s='e '+n2;
    else if(t==='i1')s=up(n1.charAt(0));else if(t==='i2')s=up(n2.charAt(0));
    else if(t==='data'&&d)s=z(d.d)+' · '+z(d.m)+' · '+d.a;
    el.textContent=s});
  raiz.querySelectorAll('[data-w]').forEach(cabe)}
function desenha(){pv.innerHTML=svgDe(mod,'v');preenche(pv);c.querySelectorAll('.mods button').forEach(function(b){preenche(b)})}
c.querySelectorAll('.mods button').forEach(function(b,k){b.querySelector('.mini').innerHTML=svgDe(b.dataset.m,k)});
function fx(){return A.fx[A.sache[mod]]||[]}
function preco(n){var f=fx(),p=f.length?f[0][1]:0;f.forEach(function(x){if(n>=x[0])p=x[1]});return p}
function texto(){var d=vd();return A.n+' · '+A.nomes[mod]+' | '+val('n1')+' e '+val('n2')+' | '+(d?z(d.d)+'/'+z(d.m)+'/'+d.a:'')}
function falta(){if(!val('n1')||!val('n2'))return 'Escreva os dois nomes.';if(!val('data'))return 'Escolha a data do casamento.';if(!c.querySelector('.js-ok').checked)return 'Marque a confirmação de que os textos estão corretos.';return ''}
function mostra(){c.querySelector('.js-n').textContent=q+' sachês';menos.disabled=q<=A.min;c.querySelector('.js-sache').textContent=A.sn[A.sache[mod]]+' cm';
  var un=c.querySelector('.js-un');if(un&&fx().length){var u=preco(q);un.textContent=brl(u)+' por sachê';c.querySelector('.js-tot').textContent=brl(u*q)}
  c.querySelectorAll('.js-conta').forEach(function(s){var i=document.getElementById('c-'+s.dataset.c);s.textContent=i.value.length+'/'+i.maxLength})}
c.addEventListener('input',function(e){if(e.target.matches('.cp input')){desenha();mostra()}if(e.target.matches('.js-ok,.cp input')){c.querySelector('.js-erro').textContent='';c.querySelector('.conf').classList.remove('erro')}});
c.addEventListener('change',function(e){if(e.target.matches('.js-ok')){c.querySelector('.js-erro').textContent='';c.querySelector('.conf').classList.remove('erro')}});
c.addEventListener('click',function(e){
  var m=e.target.closest('.mods button');if(m){mod=m.dataset.m;c.querySelectorAll('.mods button').forEach(function(b){b.setAttribute('aria-pressed',String(b===m))});desenha();mostra();if(innerWidth<900)pv.scrollIntoView({behavior:'smooth',block:'center'});return}
  var b=e.target.closest('[data-passo]');if(b){q=Math.max(A.min,Math.min(5000,q+(+b.dataset.passo)*A.passo));mostra();return}
  var bt=e.target.closest('.js-comprar');if(bt){var f=falta();if(f){e.preventDefault();e.stopImmediatePropagation();var er=c.querySelector('.js-erro');er.textContent=f;if(/confirma/.test(f))c.querySelector('.conf').classList.add('erro');er.scrollIntoView({behavior:'smooth',block:'center'});return}
    var arte=(A.teste?'TESTE ADAPTÁVEL · ':'')+texto(),sa=A.sache[mod],p=A.prod[sa];
    if(p){bt.href='https://www.bloomingclub.com.br/checkout/cart?drip_artes='+encodeURIComponent(JSON.stringify([{p:p,s:A.sn[sa],q:q,a:[[arte,q]]}]))+'&'+UTM;bt.removeAttribute('target')}
    else{bt.href='https://wa.me/5554997081666?text='+encodeURIComponent('Olá! Quero o '+arte+' ('+A.sn[sa]+'), '+q+' sachês.');bt.target='_blank'}}
},true);
desenha();mostra();
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(desenha);
var PX_DRIP='1636404041306148',PX_NUVEM='29552796950978987';
function ev(nome,dados){try{if(!window.fbq)return;dados=dados||{};if(nome==='InitiateCheckout'){fbq('trackSingle',PX_DRIP,nome,dados);fbq('trackSingleCustom',PX_NUVEM,'IrParaLoja',dados)}else{fbq('track',nome,dados)}}catch(e){}}
try{sessionStorage.setItem('drip_viu','1')}catch(x){}
ev('ViewContent',{content_type:'product',content_ids:[A.tema],content_name:'pagina-'+A.tema});
var leadFeito=false;function lead(nome){try{if(leadFeito)return;try{if(sessionStorage.getItem('drip_lead')){leadFeito=true;return}}catch(x){}if(!window.fbq)return;fbq('trackSingle',PX_NUVEM,'Lead',{content_name:nome});leadFeito=true;try{sessionStorage.setItem('drip_lead','1')}catch(x){}}catch(e){}}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;
  if(a.classList.contains('js-zap')){var o=a.getAttribute('data-origem')||'whatsapp';ev('Contact',{content_name:o});lead('whatsapp-'+o)}
  else if(a.hasAttribute('data-produto')&&a.getAttribute('href')!=='#'){var pr=a.getAttribute('data-produto');ev('InitiateCheckout',{content_type:'product',content_ids:[pr],content_name:'pagina-'+pr});lead('loja-'+pr)}});
})();
</script>
</body>
</html>
'''
    out = R / f'modelos/{tema}/index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(cab + main + ROD + script)
    print('ok', out.relative_to(R))


for t in CFG['temas']:
    pagina(t)
