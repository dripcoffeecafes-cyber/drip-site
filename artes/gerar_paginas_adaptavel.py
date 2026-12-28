#!/usr/bin/env python3
"""Gera as páginas de tema /modelos/<tema>/ a partir de catalogo/adaptaveis.json.

Dois tipos de tema, com a mesma página (cabeçalho, estilos e rodapé da página do Pitágoras):
- arte pronta adaptável (padrão): o cliente escolhe a arte e o sachê, escreve nomes e data e vê a arte mudar na tela.
  Cada modelo é um SVG em assets/img/adaptaveis/<tema>/<modelo>.svg. Textos com data-t (n1, n2, i1, i2, e_n2, data; do
  artes/importar_adaptavel.py) ou com data-tpl (modelo com {N} {D} {A} {A1}..{A3} {PROC} {G:fem|masc}; do artes/importar_vivo.py).
- arte pronta (tipo "pronta", ex.: Café&Café): sem campos; a prévia é a foto recortada do sachê impresso e o preço é o da
  tabela das artes prontas (catalogo/modelos.json, artes_prontas).
Página de produto única (artes/pagina_produto.py, Adriano 06/12): galeria no topo com a arte escolhida como 1ª imagem
(na adaptável, a arte viva por cima da foto do sachê liso), escolha da arte numa fileira de miniaturas, faixas, quantidade e Comprar.
Miniaturas em assets/img/adaptaveis/<tema>/mini/<modelo>_<sachê>.webp; galeria em assets/img/produto/<tema>/ (artes/imagens_produto.py)
ou, enquanto o tema não tem as imagens novas, em assets/img/temas/<tema>/ (artes/imagens_temas.py).
Rodar: python3 artes/gerar_paginas_adaptavel.py  (no main: só os temas sem "teste")
      python3 artes/gerar_paginas_adaptavel.py --teste  (no ramo: inclui os temas em teste, com noindex)
"""
import json, re, html, sys
from pathlib import Path
from PIL import Image as _I
sys.path.insert(0, str(Path(__file__).resolve().parent))
from galeria_deslizar import GAL
from pagina_produto import fotos, galeria, garantias, secoes, SACHE as SACHE_TXT, SACHE_CURTO

R = Path(__file__).resolve().parent.parent
CFG = json.loads((R / 'catalogo/adaptaveis.json').read_text())
AP = json.loads((R / 'catalogo/modelos.json').read_text())['artes_prontas']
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
e = html.escape


def svg_modelo(tema, m):
    s = (R / f'assets/img/adaptaveis/{tema}/{m}.svg').read_text().strip()
    return s.replace('{IMG}', f'../../assets/img/adaptaveis/{tema}/')


BASES = {k: ['../../assets/img/adaptaveis/bases/' + k + '.webp', round(_I.open(R / f'assets/img/adaptaveis/bases/{k}.webp').width / 1000, 4)]
         for k in ('kraft-classico', 'kraft-premium', 'branco-premium')}
CSS = """<style>
.gal .pr .arte-viva .arte{position:absolute;inset:4%;mix-blend-mode:multiply;opacity:.93}
.gal .pr .arte-viva svg{display:block;width:100%;height:100%}
.gal .pr .arte-viva[hidden]{display:none}
@media(max-width:899px){.pp.viva .gal{position:sticky;top:58px;z-index:30;background:#EDE6DC;margin:0 -20px;box-shadow:0 6px 12px -8px rgba(0,0,0,.25)}
 .pp.viva .gal .pr{aspect-ratio:auto;height:36vh;height:36svh}.pp.viva .gal .mi{display:none}
 /* faixa baixa do celular: a foto aparece inteira, sem cortar o drip (06/12) */
 .pp.viva .gal .pr img.cena{object-fit:contain}}
</style>
"""


def mini(tema, m, sa):
    return f'../../assets/img/adaptaveis/{tema}/mini/{m["slug"]}_{sa}.webp'


def pagina(t):
    tema = t['slug']
    pronta = t.get('tipo') == 'pronta'
    mods = t['modelos']
    for m in mods:
        m.setdefault('saches', [m['sache']])
        m.setdefault('opcoes', {})
    svgs = {} if pronta else {m['slug']: svg_modelo(tema, m['slug']) for m in mods}
    tem_gen = any('{G:' in s for s in svgs.values())
    fontes = {m['slug']: m['fontes'] for m in mods if m.get('fontes')}
    url = f'https://driplabel.bloomingclub.com.br/modelos/{tema}/'

    cab = CAB
    cab = re.sub(r'<title>.*?</title>', f'<title>{e(t["titulo_seo"])}</title>', cab)
    cab = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + e(t['descricao_seo']), cab)
    cab = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + e(t['descricao_seo']), cab)
    cab = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + e(t['nome']) + ' | Drip Coffee Label', cab)
    cab = re.sub(r'(<meta property="og:image" content=")[^"]*', r'\g<1>' + f'https://driplabel.bloomingclub.com.br/assets/img/temas/{tema}/01.webp', cab)
    cab = cab.replace('/modelos/pitagoras/', f'/modelos/{tema}/')
    if t.get('teste'):
        cab = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex, nofollow">', cab)
    fonte_tema = '' if pronta or fontes else '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,400&family=Cormorant+SC:wght@500&family=Great+Vibes&family=Pinyon+Script&family=Lora:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">\n'
    cab = cab.replace('</head>', fonte_tema + CSS + '</head>', 1)

    campos = ''.join(
        f'<div class="cp"><label for="c-{c["id"]}"><span>{e(c["rotulo"])}</span>'
        + ('' if c.get('tipo') == 'data' else f'<small class="js-conta" data-c="{c["id"]}">0/{c["max"]}</small>')
        + '</label>'
        + (f'<input id="c-{c["id"]}" type="date" required>' if c.get('tipo') == 'data'
           else f'<input id="c-{c["id"]}" type="text" maxlength="{c["max"]}" autocomplete="off" placeholder="Ex.: {e(c["exemplo"])}" required>')
        + '</div>' for c in t['campos'])
    gen = ('<div class="gen" role="group" aria-label="Tratamento na arte" hidden><span>Na arte:</span>'
           '<button type="button" data-g="0" aria-pressed="true">Feminino</button><button type="button" data-g="1" aria-pressed="false">Masculino</button></div>') if tem_gen else ''

    def num(m):
        ns = [f'{m["opcoes"][s]:02d}' for s in m['saches'] if s in m['opcoes']]
        return ns[0] if ns else ''
    botoes = ''.join(f'<button type="button" data-m="{m["slug"]}" aria-pressed="{str(i == 0).lower()}" aria-label="{e(m["nome"])}"><span class="mini"><img src="{mini(tema, m, m["saches"][0])}" alt="" loading="lazy"></span>{num(m) or "%02d" % (i + 1)}</button>'
                     for i, m in enumerate(mods))

    fx = {s: AP['faixas'][s] for s in CFG['saches']} if pronta else (t.get('faixas') or {})
    tem_preco = any(fx.values())
    preco_html = ('<div class="tot"><span class="js-un"></span><b class="js-tot tnum"></b></div>' if tem_preco
                  else '<div class="tot"><span>Preço por sachê</span><b class="tnum">no carrinho</b></div>')
    teste_html = ('<p class="teste"><b>Protótipo (ramo de teste).</b> Preço ainda sem tabela; o carrinho usa os produtos da arte pronta do mesmo sachê e o pedido vai marcado TESTE.</p>'
                  if t.get('teste') else '')
    escolha = ('<span class="rot">Escolha a arte<b class="js-arte-nome"></b></span>\n'
               f'      <div class="mods" role="group" aria-label="Artes">{botoes}</div>')
    if pronta:
        gar = ['Arte pronta, exatamente como nas fotos. Você não precisa enviar nenhum arquivo.',
               f'A partir de {CFG["min"]} sachês por arte. Quer misturar? Coloque uma arte no carrinho, volte e escolha outra: artes do mesmo sachê somam para a faixa de preço.']
    else:
        escolha += ('\n      <div class="sas js-sas" role="group" aria-label="Sachê" hidden></div>'
                    '\n      <span class="rot">Escreva os textos</span>'
                    f'\n      <div class="cps">{campos}</div>{gen}'
                    '\n      <label class="conf"><input type="checkbox" class="js-ok"><span>Conferi os textos. A arte será impressa <b>exatamente como na prévia</b>, sem prova antes da produção.</span></label>'
                    '\n      <p class="msg-erro js-erro" role="alert"></p>')
        gar = ['Você vê a arte pronta antes de comprar. Sem arquivo, sem espera de prova.',
               'Quer outra fonte, monograma ou a sua própria arte? Veja os <a href="../" style="text-decoration:underline">modelos personalizados</a>.']
    gar.insert(1, f'Pronto em {CFG["prazo_dias"]} dias úteis depois da confirmação do pagamento, mais o prazo da transportadora, calculado pelo CEP no carrinho.')
    gar.insert(2, 'Café especial 80+ pontos SCA, de origem única do Sul de Minas.')
    fs = fotos(tema, [(f'temas/{tema}/{n}.webp', f'temas/{tema}/{n}-p.webp', a) for n, a in t.get('galeria', [])])

    if pronta:
        faq = [('Posso mudar a arte?', 'As artes prontas vão exatamente como nas fotos. Para uma arte com o seu nome, a sua marca ou do seu jeito, veja os <a href="../" style="text-decoration:underline">modelos personalizados</a>.'),
               ('Posso misturar artes no mesmo pedido?', f'Sim. Coloque uma arte no carrinho, volte e escolha outra, cada uma a partir de {CFG["min"]} sachês. Artes do mesmo sachê somam para a faixa de preço.')]
    else:
        faq = [('O que posso alterar na arte?', 'Os textos dos campos. Desenho, fonte e cores são os do modelo escolhido. Para monograma ou arte própria, veja os modelos personalizados.'),
               ('Tem prova antes de produzir?', 'Não precisa: a prévia da página já é a arte final. Imprimimos exatamente o que você digitou, por isso confira com calma antes de comprar.')]
    faq += [('Qual é a quantidade mínima?', f'A partir de {CFG["min"]} sachês, de {CFG["passo"]} em {CFG["passo"]}.'),
            ('Qual é o prazo?', f'Produzimos em {CFG["prazo_dias"]} dias úteis depois da confirmação do pagamento. Em seguida vem o prazo da transportadora, que aparece no carrinho depois de informar o CEP.')]
    usados = sorted({s for m in mods for s in m['saches']}, key=list(CFG['saches']).index)
    sache_txt = ('O sachê', [f'{SACHE_TXT[s][0]}: {SACHE_TXT[s][1].lower()}.' for s in usados] + ['Filtro interno e 10 g de café em cada sachê.', 'Arte da Drip Coffee Label, impressa direto no sachê.'])
    ficha = [('Tamanho', ' ou '.join(sorted({CFG['saches'][s].split(' ', 2)[-1] + ' cm' for s in usados}))), ('Material', ', '.join(SACHE_TXT[s][0].split(' 10')[0] for s in usados)),
             ('Café', '10 g · 80+ pontos SCA'), ('Origem', 'Sul de Minas, Região Vulcânica'), ('Validade', '6 meses'), ('Produção', f'{CFG["prazo_dias"]} dias úteis')]
    abaixo, perg = secoes(t['nome'], 'pronta' if pronta else 'adaptavel', t.get('para_quem', []), sache_txt, ficha, faq)
    m0 = mods[0]
    viva = '' if pronta else ' viva'
    fx_attr = '' if tem_preco else ' hidden'
    main = f'''<main class="wrap">
  <nav class="migalha" aria-label="Você está em"><a href="../../">Início</a> / <a href="../">Modelos</a> / {e(t["nome"])}</nav>
  <div class="pp{viva}" data-modelo="{tema}">
    {galeria(fs, previa=True)}{GAL}
    <div class="info">
      {teste_html}<span class="olho">{e(t["olho"])}</span>
      <h1>{e(t["nome"])}</h1>
      <p class="med"><span class="js-sache">{e(CFG["saches"][m0["sache"]])} cm</span> · a partir de {CFG["min"]} sachês</p>
      <p class="res">{e(t["resumo"])}</p>
      {escolha}
      <div class="fx js-fx" role="group" aria-label="Preço por quantidade"{fx_attr}></div>
      <div class="linha-q">
        <div class="stepper"><button type="button" data-passo="-1" aria-label="Menos {CFG["passo"]} sachês">−</button><output class="js-n tnum">{CFG["min"]} sachês</output><button type="button" data-passo="1" aria-label="Mais {CFG["passo"]} sachês">+</button></div>
        {preco_html}
      </div>
      <a class="btn btn-cafe js-comprar" data-produto="{tema}" href="#">Comprar</a>
      <a class="btn btn-linha js-zap" data-origem="pagina-{tema}" href="#" target="_blank" rel="noopener">Falar com a gente</a>
      {garantias(gar)}
    </div>
  </div>
</main>
{abaixo}'''

    js_cfg = {
        'n': t['nome'], 'cu': t.get('curto') or t['nome'], 'sc': SACHE_CURTO, 'tema': tema, 'teste': bool(t.get('teste')), 'pronta': pronta,
        'prod': AP['produtos'] if pronta else CFG['produtos'], 'sn': CFG['saches'], 'fx': fx, 'min': CFG['min'], 'passo': CFG['passo'],
        'svg': svgs, 'bases': BASES, 'nomes': {m['slug']: m['nome'] for m in mods}, 'saches': {m['slug']: m['saches'] for m in mods},
        'op': {m['slug']: m['opcoes'] for m in mods}, 'fontes': fontes,
        'foto': {m['slug']: f'../../assets/img/adaptaveis/{tema}/{m["img"]}' for m in mods if m.get('img')},
        'mini': {m['slug']: {s: mini(tema, m, s) for s in m['saches']} for m in mods},
        'campos': t['campos'],
    }
    script = '<script>\n(function(){\nvar A=' + json.dumps(js_cfg, ensure_ascii=False) + ''';
var UTM='utm_source=drip-landing&utm_medium=site&utm_campaign=brindes&utm_content=pagina-'+A.tema;
var brl=function(v){return v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'})};
document.querySelectorAll('.js-zap').forEach(function(a){a.href='https://wa.me/5554997081666?text='+encodeURIComponent('Olá! Vim pelo site da Drip Coffee Label e tenho uma dúvida sobre o '+A.n+'.')});
var c=document.querySelector('.pp'),im=document.getElementById('foto'),b0=c.querySelector('.mi button[data-previa]'),viva=null,mod=Object.keys(A.nomes)[0],sa=A.saches[mod][0],g=0,q=A.min,menos=c.querySelector('[data-passo="-1"]');
function val(id){var i=document.getElementById('c-'+id);return i?i.value.trim():''}
function ex(id){for(var k=0;k<A.campos.length;k++)if(A.campos[k].id===id)return A.campos[k].exemplo;return ''}
function vd(){var v=val('data')||ex('data');var p=v.split('-');return p.length===3?{d:+p[2],m:+p[1],a:p[0]}:null}
function z(n){return (n<10?'0':'')+n}
function up(s){return s.toLocaleUpperCase('pt-BR')}
var fonteOk={};
function fonte(m){var u=A.fontes[m];if(!u||fonteOk[u])return;fonteOk[u]=1;var l=document.createElement('link');l.rel='stylesheet';l.href=u;l.onload=function(){if(document.fonts&&document.fonts.ready)document.fonts.ready.then(desenha);setTimeout(desenha,400)};document.head.appendChild(l)}
function svgDe(m,s){if(A.pronta)return '<div class="saq foto"><img src="'+A.foto[m]+'" alt=""></div>';var b=A.bases[s];return '<div class="saq" style="aspect-ratio:'+b[1]+'"><img class="base" src="'+b[0]+'" alt=""><div class="arte">'+A.svg[m]+'</div></div>'}
function cabe(el){var w=+el.getAttribute('data-w');if(!w)return;var f=+el.getAttribute('data-f0')||+el.getAttribute('font-size');el.setAttribute('data-f0',f);el.setAttribute('font-size',f);
  try{var l=el.getComputedTextLength();if(l>w)el.setAttribute('font-size',(f*w/l).toFixed(2))}catch(e){}}
function nomeP(){return val('nome')||ex('nome')}
function tpl(s){var d=vd(),dd=d?z(d.d)+'.'+z(d.m)+'.'+d.a:'',a=d?+d.a:0,n=nomeP();
  return s.replace(/\\{PROC\\}/g,function(){var x=dd.replace(/\\./g,'');return 'Proc. nº '+x.slice(0,7)+'-'+x.charAt(7)+'0.'+d.a+'.8.21.0001'})
   .replace(/\\{N\\}/g,n).replace(/\\{D\\}/g,dd).replace(/\\{A(\\d?)\\}/g,function(_,k){return String(a-(+k||0))})
   .replace(/\\{G:([^|}]*)\\|([^}]*)\\}/g,function(_,f,m){return g?m:f})}
function preenche(raiz){var n1=val('n1')||ex('n1'),n2=val('n2')||ex('n2'),d=vd();
  raiz.querySelectorAll('[data-t]').forEach(function(el){var t=el.getAttribute('data-t');if(t==='par')return;var ls=el.getAttribute('letter-spacing'),cx=ls&&ls!=='0',s='';
    if(t==='n1')s=cx?up(n1):n1;else if(t==='n2')s=cx?up(n2):n2;else if(t==='e_n2')s='e '+n2;
    else if(t==='i1')s=up(n1.charAt(0));else if(t==='i2')s=up(n2.charAt(0));
    else if(t==='data'&&d)s=z(d.d)+' · '+z(d.m)+' · '+d.a;
    el.textContent=s});
  raiz.querySelectorAll('[data-tpl]').forEach(function(el){el.textContent=tpl(el.getAttribute('data-tpl'))});
  raiz.querySelectorAll('[data-w]').forEach(cabe);
  raiz.querySelectorAll('[data-apos]').forEach(function(r){var tx=r.parentNode.querySelector('[id="'+r.getAttribute('data-apos')+'"]');try{var b=tx.getBBox();r.setAttribute('x',(b.x+b.width+1).toFixed(2))}catch(e){}})}
if(!A.pronta){viva=document.createElement('div');viva.className='arte-viva';im.parentNode.appendChild(viva)}
function naPrevia(){return b0.getAttribute('aria-current')==='true'}
function encaixa(){if(!viva)return;viva.hidden=!naPrevia()||!im.complete||!im.naturalWidth;viva.style.left=im.offsetLeft+'px';viva.style.top=im.offsetTop+'px';viva.style.width=im.offsetWidth+'px';viva.style.height=im.offsetHeight+'px'}
im.addEventListener('load',function(){encaixa();if(viva&&!viva.hidden)preenche(viva)});addEventListener('resize',encaixa);
/* galeria: a cópia da arte viva que anda com a foto vizinha é preenchida aqui; bases e fotos dos modelos já carregadas,
   para a troca de modelo não mostrar a arte nova sobre o sachê antigo (06/12) */
window.dripArteViva=function(r){preenche(r)};
(function(){var u={};Object.keys(A.bases||{}).forEach(function(k){u[A.bases[k][0]]=1});Object.keys(A.foto||{}).forEach(function(k){u[A.foto[k]]=1});
  var vai=function(){Object.keys(u).forEach(function(s){var x=new Image();x.src=s})};if(document.readyState==='complete')vai();else addEventListener('load',vai)})();
function desenha(){var src=A.pronta?A.foto[mod]:A.bases[sa][0];b0.dataset.src=src;b0.dataset.alt=A.nomes[mod];b0.querySelector('img').src=A.mini[mod][sa];
  if(naPrevia()&&im.getAttribute('src')!==src){im.src=src;im.className='';im.alt=A.nomes[mod]}
  encaixa();if(viva){viva.innerHTML='<div class="arte">'+A.svg[mod]+'</div>';if(!viva.hidden)preenche(viva)}}
function sasDe(){var w=c.querySelector('.js-sas');if(!w)return;var l=A.saches[mod];w.hidden=l.length<2;
  w.innerHTML=l.length<2?'':l.map(function(s){return '<button type="button" data-s="'+s+'" aria-pressed="'+(s===sa)+'">'+A.sn[s]+'</button>'}).join('')}
function genDe(){var w=c.querySelector('.gen');if(w)w.hidden=!(A.svg[mod]&&A.svg[mod].indexOf('{G:')>=0)}
function fx(){return A.fx[sa]||[]}
function fxDe(){var w=c.querySelector('.js-fx');if(!w||w.hidden)return;var f=fx();w.innerHTML=f.map(function(x,k){var ate=k+1<f.length?f[k+1][0]-1:0;
  return '<button type="button" data-q="'+x[0]+'"><span>'+(ate?x[0]+' a '+ate+' sachês':x[0]+' sachês ou mais')+(k?'<small>'+(k==f.length-1?'melhor preço':'desconto')+'</small>':'')+'</span><b>'+brl(x[1])+'</b></button>'}).join('')}
function preco(n){var f=fx(),p=f.length?f[0][1]:0;f.forEach(function(x){if(n>=x[0])p=x[1]});return p}
function opn(){var o=A.op[mod][sa];return o?z(o)+' ':''}
// Campo "arte" do pedido, curto (Adriano, 06/12): tema curto, número da opção (já diz arte e sachê) e o nome da arte;
// depois os textos do cliente na ordem dos campos, separados por ' · ', sem rótulo. Ex.: Casamento 04 Votos · Ana e Pedro · 20/05/2027
function texto(){var b=A.cu+' '+opn()+A.nomes[mod];if(A.pronta)return b;var d=vd(),gn=c.querySelector('.gen'),dt=d?z(d.d)+'/'+z(d.m)+'/'+d.a:'',r=[];
  A.campos.forEach(function(f){if(f.id==='n2')return;var v=f.tipo==='data'?dt:f.id==='n1'?val('n1')+' e '+val('n2'):val(f.id);
    if(f.id==='nome'&&gn&&!gn.hidden)v+=' ('+(g?'masc.':'fem.')+')';r.push(v)});
  return b+' · '+r.join(' · ')}
function falta(){if(A.pronta)return '';for(var k=0;k<A.campos.length;k++){var f=A.campos[k];if(!val(f.id))return f.tipo==='data'?'Escolha a '+f.rotulo.toLowerCase()+'.':'Preencha o campo '+f.rotulo.toLowerCase()+'.'}
  if(!c.querySelector('.js-ok').checked)return 'Marque a confirmação de que os textos estão corretos.';return ''}
function mostra(){c.querySelector('.js-n').textContent=q+' sachês';var an=c.querySelector('.js-arte-nome');if(an)an.textContent=A.nomes[mod];c.querySelectorAll('.js-fx button').forEach(function(b,k){var f=fx(),de=f[k][0],ate=k+1<f.length?f[k+1][0]:1e9;b.setAttribute('aria-pressed',String(q>=de&&q<ate))});menos.disabled=q<=A.min;c.querySelector('.js-sache').textContent=A.sn[sa]+' cm';
  var un=c.querySelector('.js-un');if(un&&fx().length){var u=preco(q);un.textContent=brl(u)+' por sachê';c.querySelector('.js-tot').textContent=brl(u*q)}
  c.querySelectorAll('.js-conta').forEach(function(s){var i=document.getElementById('c-'+s.dataset.c);s.textContent=i.value.length+'/'+i.maxLength})}
function troca(){fonte(mod);sasDe();genDe();fxDe();desenha();mostra();var b=c.querySelector('.mods button[data-m="'+mod+'"] .mini img');if(b)b.src=A.mini[mod][sa]}
c.addEventListener('input',function(e){if(e.target.matches('.cp input')){desenha();mostra()}if(e.target.matches('.js-ok,.cp input')){var er=c.querySelector('.js-erro');if(er)er.textContent='';c.querySelector('.conf').classList.remove('erro')}});
c.addEventListener('change',function(e){if(e.target.matches('.js-ok')){c.querySelector('.js-erro').textContent='';c.querySelector('.conf').classList.remove('erro')}});
c.addEventListener('click',function(e){
  var m=e.target.closest('.mods button');if(m){mod=m.dataset.m;if(A.saches[mod].indexOf(sa)<0)sa=A.saches[mod][0];c.querySelectorAll('.mods button').forEach(function(b){b.setAttribute('aria-pressed',String(b===m))});troca();if(!naPrevia())b0.click();return}
  var s=e.target.closest('.js-sas button');if(s){sa=s.dataset.s;troca();return}
  var gb=e.target.closest('.gen button');if(gb){g=+gb.dataset.g;c.querySelectorAll('.gen button').forEach(function(b){b.setAttribute('aria-pressed',String(b===gb))});desenha();return}
  var b=e.target.closest('[data-passo]');if(b){q=Math.max(A.min,Math.min(5000,q+(+b.dataset.passo)*A.passo));mostra();return}
  var fb=e.target.closest('.js-fx button');if(fb){q=Math.max(A.min,Math.ceil(+fb.dataset.q/A.passo)*A.passo);mostra();return}
  var bt=e.target.closest('.js-comprar');if(bt){var f=falta();if(f){e.preventDefault();e.stopImmediatePropagation();var er=c.querySelector('.js-erro');er.textContent=f;if(/confirma/.test(f))c.querySelector('.conf').classList.add('erro');er.scrollIntoView({behavior:'smooth',block:'center'});return}
    var arte=(A.teste?'TESTE ADAPTÁVEL · ':'')+texto(),p=A.prod[sa];
    if(p){bt.href='https://www.bloomingclub.com.br/checkout/cart?drip_artes='+encodeURIComponent(JSON.stringify([{p:p,s:A.sc[sa],q:q,a:[[arte,q]]}]))+'&'+UTM;bt.removeAttribute('target')}
    else{bt.href='https://wa.me/5554997081666?text='+encodeURIComponent('Olá! Quero o '+arte+' ('+A.sn[sa]+'), '+q+' sachês.');bt.target='_blank'}}
},true);
/* galeria: a miniatura troca a foto; a 1ª é a arte escolhida (depois da animação da galeria, que ouve o mesmo clique) */
c.addEventListener('click',function(e){var t=e.target.closest('.mi button');if(!t)return;im.src=t.dataset.src;im.alt=t.dataset.alt;im.className=t.dataset.cena==='1'?'cena':'';
  c.querySelectorAll('.mi button').forEach(function(x){x.setAttribute('aria-current',String(x===t))});if(t===b0)desenha();else encaixa()});
troca();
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


TESTE = '--teste' in sys.argv
for t in CFG['temas']:
    if t.get('teste') and not TESTE:
        continue
    pagina(t)

# Arquivo de produtos do catálogo da Meta
if not TESTE:
    import gerar_feed_meta
    gerar_feed_meta.main()
