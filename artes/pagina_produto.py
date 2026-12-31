# Página de produto da Drip: a mesma para todos os produtos (Adriano, 06/12).
# Usada por gerar_paginas_modelo.py (personalizados), gerar_paginas_arte.py (artes prontas e kits) e
# gerar_paginas_adaptavel.py (páginas de tema: arte pronta com escolha da arte e arte pronta adaptável).
#
# Ordem da compra: galeria no topo (no tema, a 1ª imagem é a arte escolhida); olho, nome, linha e resumo;
# escolha (só quando existe: arte, sachê, textos); faixas de preço; quantidade e total; Comprar e Falar com a gente; garantias.
# Abaixo, na mesma ordem em todos: Como funciona, Sobre o produto (Para quem é, O sachê, O café, Como preparar), Ficha e Dúvidas.
# Galeria: assets/img/produto/<slug>/ (artes/imagens_produto.py). Textos de passo, café e preparo nascem aqui; as imagens leem daqui.
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

PASSOS = {
    'personalizado': ('Da sua marca ao sachê', [
        ('Escolha e pague', 'Quantidade no site e pagamento na loja: Pix, boleto ou cartão.'),
        ('Envie a sua logo', 'Pelo WhatsApp. Sem logo? Criamos a arte sem custo.'),
        ('Aprove a prova', 'Prova digital da arte, com 2 ajustes incluídos.'),
        ('Receba', 'Produção em 5 dias úteis depois da aprovação, mais a entrega.')]),
    'pronta': ('Do site à sua xícara', [
        ('Escolha a arte', 'Igual às imagens. Você não envia nenhum arquivo.'),
        ('Escolha a quantidade', 'A partir de 20 sachês, de 10 em 10.'),
        ('Pague na loja', 'Pix, boleto ou cartão, com o frete calculado pelo CEP.'),
        ('Receba', 'Produção em 2 dias úteis depois do pagamento, mais a entrega.')]),
    'pronta_uma': ('Do site à sua xícara', [
        ('Escolha a quantidade', 'A partir de 20 sachês, de 10 em 10.'),
        ('Pague na loja', 'Pix, boleto ou cartão, com o frete calculado pelo CEP.'),
        ('Produzimos', 'Em 2 dias úteis depois da confirmação do pagamento.'),
        ('Receba', 'No prazo da transportadora, mostrado no carrinho.')]),
    'kit': ('Do site à sua xícara', [
        ('Escolha os kits', 'Cada kit vem com todas as artes, na mesma quantidade.'),
        ('Pague na loja', 'Pix, boleto ou cartão, com o frete calculado pelo CEP.'),
        ('Produzimos', 'Em 2 dias úteis depois da confirmação do pagamento.'),
        ('Receba', 'No prazo da transportadora, mostrado no carrinho.')]),
    'adaptavel': ('Do site à sua xícara', [
        ('Escolha a arte', 'E o sachê, quando a arte tem mais de um.'),
        ('Escreva os textos', 'Nome, data e o que a arte pedir. A prévia já é a arte final.'),
        ('Pague na loja', 'Pix, boleto ou cartão, com o frete calculado pelo CEP.'),
        ('Receba', 'Produção em 2 dias úteis depois do pagamento, mais a entrega.')]),
}

CAFE = ['Café especial com laudo: 80+ pontos SCA, avaliado por Q-Grader.', 'Origem única: Sul de Minas, Região Vulcânica.',
        '100% arábica, torra média, moído na medida para o drip.', '10 g por sachê. Validade de 6 meses.',
        'Dosado, selado e conferido um a um, em pequenos lotes.']
PREPARO = 'Abra o sachê na linha indicada, encaixe as abas na borda da xícara, despeje água quente aos poucos e espere coar. Não precisa de cafeteira.'

# Nome curto do sachê no campo "arte" do pedido (o mínimo para a equipe identificar; sobra espaço para o texto do cliente)
SACHE_CURTO = {'kraft-classico': 'Kraft Clássico', 'kraft-premium': 'Kraft Premium', 'branco-premium': 'Branco'}

SACHE = {
    'kraft-classico': ('Kraft Clássico 10 × 12 cm', 'Kraft natural'),
    'kraft-premium': ('Kraft Premium 10 × 15 cm', 'Kraft premium, liso, cantos arredondados'),
    'branco-premium': ('Branco Premium 10 × 15 cm', 'Branco premium'),
}

# Perguntas que valem para todo produto: entram no fim das dúvidas de cada página
FAQ_FIM = [('Qual é a validade do café?', '6 meses. O café é 100% arábica, torra média, moído na medida para o preparo em drip.'),
           ('Precisa de cafeteira?', 'Não. Abra o sachê, encaixe as abas na borda da xícara, despeje água quente aos poucos e aguarde coar.'),
           ('Tem nota fiscal?', 'Sim, em todos os pedidos, para empresa ou pessoa física.')]

CSS = '''<style>
.migalha{font-size:13px;color:var(--apoio);padding:22px 0 8px}.migalha a:hover{color:var(--cafe)}
.pp{display:grid;gap:28px;padding-bottom:64px}.pp>*{min-width:0}
@media(min-width:900px){.pp{grid-template-columns:1.05fr 1fr;gap:56px;align-items:start}.pp .gal{position:sticky;top:96px}}
.gal .pr{position:relative;background:#EDE6DC;border-radius:0;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;overflow:hidden}
.gal .pr img{max-height:84%;max-width:84%;width:auto;height:auto;object-fit:contain}
.gal .pr img.cena{max-width:100%;max-height:100%;width:100%;height:100%;object-fit:cover}
.gal .mi{display:grid;grid-auto-flow:column;grid-auto-columns:62px;gap:6px;margin-top:8px;overflow-x:auto;scrollbar-width:none}.gal .mi::-webkit-scrollbar{display:none}
@media(min-width:900px){.gal .mi{grid-auto-flow:row;grid-template-columns:repeat(6,1fr);grid-auto-columns:auto;gap:8px;overflow:visible}}
.gal .mi button{background:#EDE6DC;border-radius:0;aspect-ratio:1/1;border:2px solid transparent;cursor:pointer;padding:0;overflow:hidden;display:flex;align-items:center;justify-content:center}
.gal .mi button[aria-current="true"]{border-color:var(--ink)}
.gal .mi img{max-height:80%;width:auto}.gal .mi img.cena{max-height:none;width:100%;height:100%;object-fit:cover}
.gal .pr .arte-viva{position:absolute;z-index:1;pointer-events:none}
.info h1{font-size:clamp(40px,4.6vw,58px);line-height:1.08;margin:10px 0 6px}
.info .med{color:var(--apoio);font-size:15px}
.info .res{font-size:16.5px;margin:18px 0 22px}
.rot{display:block;font:500 12px 'Outfit',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--ink);margin:0 0 10px}
.rot b{font-weight:500;color:var(--cafe);letter-spacing:.06em;text-transform:none;font-size:13px;margin-left:6px}
.mods{display:grid;grid-auto-flow:column;grid-auto-columns:84px;gap:8px;overflow-x:auto;scroll-snap-type:x proximity;margin:0 -20px 22px;padding:0 20px 6px;scrollbar-width:none}
.mods::-webkit-scrollbar{display:none}
@media(min-width:900px){.mods{grid-auto-flow:row;grid-template-columns:repeat(6,minmax(0,1fr));grid-auto-columns:auto;margin:0 0 22px;padding:0;overflow:visible}}
.mods button{scroll-snap-align:start;border:1px solid var(--borda);background:#fff;padding:6px 6px 5px;cursor:pointer;font:500 11px 'Outfit',sans-serif;letter-spacing:.06em;color:var(--apoio);text-align:center}
.mods .mini{display:flex;align-items:center;justify-content:center;aspect-ratio:3/4;margin-bottom:4px;background:#f3eee7;padding:5px}.mods .mini img{max-width:100%;max-height:100%;width:auto;height:auto}
.mods button[aria-pressed="true"]{border-color:var(--cafe);box-shadow:inset 0 0 0 1px var(--cafe);color:var(--cafe)}
.sas,.gen{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:-8px 0 20px}.sas[hidden],.gen[hidden]{display:none}
.sas button,.gen button{border:1px solid var(--borda);background:#fff;padding:10px 14px;cursor:pointer;font:400 14px 'Outfit',sans-serif;color:var(--texto)}
.sas button[aria-pressed="true"],.gen button[aria-pressed="true"]{border-color:var(--cafe);box-shadow:inset 0 0 0 1px var(--cafe);color:var(--ink)}
.gen span{font:400 14px 'Outfit',sans-serif;color:var(--texto);margin-right:4px}
.cps{display:grid;gap:12px;margin-bottom:18px}
.cp label{display:flex;justify-content:space-between;font:400 14px 'Outfit',sans-serif;color:var(--texto);margin-bottom:5px}
.cp label small{color:var(--apoio)}
.cp input{width:100%;padding:13px 14px;border:1px solid var(--borda);border-radius:0;font:400 16px 'Open Sans',sans-serif;color:var(--ink);background:#fff}
.cp input:focus{outline:2px solid var(--cafe);outline-offset:-1px;border-color:var(--cafe)}
.conf{display:flex;gap:10px;align-items:flex-start;padding:14px;background:var(--papel);border:1px solid var(--borda);font-size:14px;line-height:1.5;cursor:pointer;margin:4px 0 6px}
.conf input{width:20px;height:20px;margin:1px 0 0;accent-color:var(--cafe);flex:none}
.conf.erro{border-color:#b3261e;background:#fdf3f2}
.msg-erro{color:#b3261e;font-size:13.5px;min-height:20px;margin:2px 0 4px}
.teste{background:#fff4d6;border:1px dashed #c99a1e;padding:10px 12px;font-size:13px;margin-bottom:14px}
.fx{border:1px solid var(--borda);border-radius:0;overflow:hidden;margin-bottom:16px}
.fx button{display:flex;justify-content:space-between;align-items:center;gap:10px;width:100%;padding:14px 18px;background:#fff;border:0;border-bottom:1px solid var(--fundo);font:300 15px 'Outfit',sans-serif;color:var(--texto);cursor:pointer;text-align:left}
.fx button:last-child{border-bottom:0}
.fx button b{font-family:'Cormorant Garamond',Georgia,serif;font-weight:500;color:var(--ink);font-size:23px}
.fx button small{display:inline-block;margin-left:8px;font-size:12px;font-weight:500;color:var(--cafe)}
.fx button[aria-pressed="true"]{background:var(--papel);box-shadow:inset 4px 0 0 var(--cafe)}
.linha-q{display:flex;align-items:center;justify-content:space-between;gap:12px;background:var(--papel);border-radius:0;padding:12px 16px}
.linha-q .tot{text-align:right;font-size:13px;color:var(--apoio)}.linha-q .tot b{display:block;font-family:'Cormorant Garamond',Georgia,serif;font-weight:500;font-size:32px;color:var(--ink)}
.info .btn{width:100%;margin-top:12px}
.gar{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:10px}
.gar li{display:flex;gap:10px;font-size:14.5px}
.gar svg{flex:0 0 20px;width:20px;height:20px;fill:none;stroke:var(--cafe);stroke-width:2;margin-top:1px}
.aviso-humor{font-size:14px;color:var(--apoio);border-left:2px solid var(--cafe);padding:2px 0 2px 12px;margin:16px 0 0}
.ficha{display:grid;grid-template-columns:1fr 1fr;gap:0;border-top:1px solid var(--borda)}
@media(min-width:900px){.ficha{grid-template-columns:repeat(3,1fr)}}
.ficha div{padding:20px 16px 20px 0;border-bottom:1px solid var(--borda)}
.ficha span{display:block;font-size:11px;font-weight:400;letter-spacing:.16em;text-transform:uppercase;color:var(--apoio);margin-bottom:4px}
.ficha b{font-family:'Cormorant Garamond',Georgia,serif;font-weight:400;font-size:23px;color:var(--ink)}
.passos4{display:grid;gap:20px}
@media(min-width:900px){.passos4{grid-template-columns:repeat(4,1fr)}}
.passos4 div{background:#fff;border-radius:0;padding:22px}
@media(max-width:899px){.passos4{gap:10px}.passos4 div{display:grid;grid-template-columns:52px 1fr;column-gap:12px;padding:16px 18px}.passos4 b{grid-row:span 2;font-size:38px}.passos4 h3{margin:4px 0 4px}}
.passos4 b{display:block;font-family:'Cormorant Garamond',Georgia,serif;font-weight:400;font-size:44px;color:var(--cafe);line-height:1}
.passos4 h3{font-family:'Outfit',sans-serif;font-weight:500;letter-spacing:.14em;text-transform:uppercase;font-size:13px;margin:10px 0 6px}.passos4 p{font-size:14.5px;color:var(--apoio)}
.sobre2{display:grid;gap:34px}
@media(min-width:900px){.sobre2{grid-template-columns:1fr 1fr;gap:44px 64px}}
.sobre2 h3{font-size:26px;margin-bottom:12px}
.sobre2 p{font-size:15.5px}
.lst{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.lst li{position:relative;padding-left:20px;font-size:15.5px}
.lst li:before{content:"";position:absolute;left:0;top:.72em;width:8px;height:1px;background:var(--cafe)}
.outros{display:grid;gap:16px;max-width:760px;margin:0 auto}
@media(min-width:700px){.outros{grid-template-columns:1fr 1fr}}
</style>'''

esc = lambda s: (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def fotos(slug, velhas=None):
    """Galeria do produto: [(arquivo em assets/img, miniatura, alt)]. Usa assets/img/produto/<slug>/ quando já existe;
    senão, a lista antiga do gerador (enquanto o produto não ganhou as imagens novas)."""
    g = R / 'assets/img/produto' / slug / 'galeria.json'
    if g.exists():
        return [('produto/%s/%s.webp' % (slug, n), 'produto/%s/%s-p.webp' % (slug, n), a) for n, a in json.loads(g.read_text())]
    return velhas or []


def galeria(fs, previa=False):
    """Galeria no topo. previa=True (tema): a 1ª miniatura é a arte escolhida (a página troca a imagem e, na adaptável,
    põe a arte viva por cima)."""
    f0 = fs[0]
    bt = []
    if previa:
        bt.append('<button type="button" aria-current="true" data-src="" data-cena="0" data-previa="1" data-alt="Arte escolhida" aria-label="Arte escolhida"><img src="" alt="" width="120" height="120"></button>')
    bt += ['<button type="button" aria-current="%s" data-src="../../assets/img/%s" data-cena="1" data-alt="%s" aria-label="Foto %d"><img src="../../assets/img/%s" alt="" class="cena" width="120" height="120" loading="lazy"></button>'
           % ('false' if previa or k else 'true', g, esc(a), k + 1, p) for k, (g, p, a) in enumerate(fs)]
    img = ('<img id="foto" src="" alt="Arte escolhida" width="1100" height="1100">' if previa
           else '<img id="foto" src="../../assets/img/%s" alt="%s" width="1100" height="1100" class="cena">' % (f0[0], esc(f0[2])))
    return '<div class="gal">\n      <div class="pr">%s</div>\n      <div class="mi">%s</div>\n    </div>' % (img, ''.join(bt))


def faixas(f, rotulo=None):
    """Tabela de preço por quantidade: f = [[de, preço], ...]."""
    brl = lambda v: ('R$ %.2f' % v).replace('.', ',')
    rot = rotulo or (lambda k: ('%d a %d sachês' % (f[k][0], f[k + 1][0] - 1)) if k + 1 < len(f) else '%d sachês ou mais' % f[k][0])
    tag = lambda k: '' if k == 0 else ('<small>melhor preço</small>' if k == len(f) - 1 else '<small>desconto</small>')
    return ''.join('<button type="button" data-q="%d"><span>%s%s</span><b>%s</b></button>' % (f[k][0], rot(k), tag(k), brl(f[k][1])) for k in range(len(f)))


def garantias(itens):
    return '<ul class="gar">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (OK, x) for x in itens)


def secoes(nome, tipo, para_quem, sache, ficha, faq, extra='', depois=''):
    """Tudo abaixo da compra, igual em todos os produtos.
    sache = (título, [itens]); ficha = [(rótulo, valor)]; faq = [(pergunta, resposta)] (as de FAQ_FIM entram no fim);
    extra = html no fim da coluna de preparo (ex.: chamada para o personalizado); depois = seção a mais no fim (ex.: Compare com)."""
    tit, ps = PASSOS[tipo]
    passos = ''.join('<div><b>%02d</b><h3>%s</h3><p>%s</p></div>' % (k + 1, a, b) for k, (a, b) in enumerate(ps))
    lst = lambda xs: '<ul class="lst">%s</ul>' % ''.join('<li>%s</li>' % x for x in xs)
    perg = faq + [x for x in FAQ_FIM if x[0] not in {q for q, r in faq}]
    html = f'''<section class="sec cinza">
  <div class="wrap">
    <div class="cab"><span class="olho">Como funciona</span><h2>{tit}</h2></div>
    <div class="passos4">{passos}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="cab"><span class="olho">Sobre o produto</span><h2>{esc(nome)}</h2></div>
    <div class="sobre2">
      <div><h3>Para quem é</h3>{lst(para_quem)}</div>
      <div><h3>{sache[0]}</h3>{lst(sache[1])}</div>
      <div><h3>O café</h3>{lst(CAFE)}</div>
      <div><h3>Como preparar</h3><p>{PREPARO}</p>{extra}</div>
    </div>
  </div>
</section>
<section class="sec cinza">
  <div class="wrap">
    <div class="cab"><span class="olho">Detalhes</span><h2>Ficha do produto</h2></div>
    <div class="ficha">{''.join('<div><span>%s</span><b>%s</b></div>' % x for x in ficha)}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="cab"><span class="olho">Dúvidas</span><h2>Antes de pedir</h2></div>
    <div class="faq">{''.join('<details><summary>%s</summary><p>%s</p></details>' % x for x in perg)}</div>
  </div>
</section>
{depois}'''
    return html, perg
