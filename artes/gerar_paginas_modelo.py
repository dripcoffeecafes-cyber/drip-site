# Gera as páginas de cada modelo (modelos/<slug>/index.html) a partir do index.html do site.
# Cabeçalho, estilos, Pixel, rodapé e WhatsApp saem do index; mudou lá, rode de novo:
#   python3 artes/gerar_paginas_modelo.py
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from galeria_deslizar import GAL
from pagina_produto import CSS, fotos, galeria, faixas, garantias, secoes
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()

def entre(a, b):
    i = H.index(a); return H[i:H.index(b, i) + len(b)]

estilo = entre('<style>', '</style>')
pixel = entre('<!-- Meta Pixel -->', '</noscript>')
fontes = '\n'.join(l for l in H[:H.index('<style>')].splitlines() if 'fonts.g' in l)
topo = entre('<div class="aviso">', '</div>') + '\n' + entre('<header>', '</header>')
rodape = entre('<footer>', '</footer>')
zap = entre('<a class="zap-fixo', '</a>')

def rel(x):
    x = re.sub(r'(src|href)="assets/', r'\1="../../assets/', x)
    x = re.sub(r'href="#([a-z]+)"', r'href="../../#\1"', x)
    x = re.sub(r'href="(modelos|empresas|casamentos|formaturas|maternidade|aniversarios|eventos|fim-de-ano|consultorios-e-escritorios|sobre|contato|trocas-e-devolucoes|privacidade|condicoes-de-compra)/', r'href="../../\1/', x)
    return x.replace('class="logo" href="../../#"', 'class="logo" href="../../"').replace('class="logo" href="#"', 'class="logo" href="../../"')

topo, rodape, zap = rel(topo), rel(rodape), rel(zap)

# Galeria: artes da pasta "Arte ML" do Drive (geradas por drip-acervo/identidade/scripts/2026-11-15/ml_imagens.py e
# 2026-11-22/ml_capa_v6.py), convertidas para assets/img/ml/. Ficam fora a 05 e a 06, que falam do prazo de 24 h do Mercado Livre.
def ML(sl, alts):
    # A 07 ("O que vem no kit: 50 drips") saiu em 24/11: a venda passou a ser por unidade, a partir de 50
    return [('ml/%s-%s.webp' % (sl, n), 1, a) for n, a in zip(['01', '02', '03', '04', '07', '08'], alts) if n != '07']

# Fotos reais de clientes (Adriano, 22/11), em assets/img/real/ (recorte quadrado *-q.webp): entram logo depois da capa.
def MIX(ml, reais):
    return ml[:1] + [('real/%s-q.webp?v=3' % f, 1, a) for f, a in reais] + ml[1:]

M = {
 'kraft':  dict(sl='kraft-classico', n='Kraft Clássico', v='33', f=[[50,5.9],[100,5.8],[150,5.7],[200,5.6],[250,5.5],[300,5.4],[400,5.15],[500,4.9]], med='10 × 12 cm · impressão em preto',
   res='Sachê de café em kraft natural, com a sua marca impressa em preto. O mais pedido para empresas e eventos.',
   fotos=MIX(ML('kraft-classico', ['Kraft Clássico com a sua marca', 'Diferenciais da Drip', 'Impressão em preto direto no kraft', 'Também temos a linha Premium', 'O que vem no kit', 'Marcas que já servem o Kraft Clássico']), [('floema', 'Drip Kraft Clássico da Floema Arquitetura'), ('binotto', 'Drip Kraft Clássico da Binotto & Zanette'), ('necta', 'Drip Kraft Clássico da Necta Negócios')]),
   ficha=[('Tamanho','10 × 12 cm'),('Material','Kraft natural'),('Impressão','Preto, 1 cor'),('Café','10 g · 80+ pontos SCA'),('Origem','Sul de Minas, Região Vulcânica'),('Produção','5 dias úteis após a arte')]),
 'kraftp': dict(sl='kraft-premium', n='Kraft Premium', v='281', f=[[50,6.9],[100,6.8],[150,6.7],[200,6.6],[250,6.5],[300,6.4],[400,6.15],[500,5.9]], med='10 × 15 cm · preto ou colorido',
   res='Sachê de café no formato maior, produzido só por nós, com 25% mais área para a sua arte. Em preto ou colorido, pelo mesmo preço.',
   fotos=MIX(ML('kraft-premium', ['Kraft Premium com a sua marca', 'Diferenciais da Drip', 'Impressão em preto ou colorida', 'Formato 10 x 15 cm exclusivo da Drip', 'O que vem no kit', 'Marcas que já servem o Kraft Premium']), [('dkj', 'Drip Kraft Premium da DKJ Psicologia'), ('matrikem', 'Drip Kraft Premium da MatriKem')]),
   ficha=[('Tamanho','10 × 15 cm'),('Material','Kraft premium'),('Impressão','Preto ou colorido'),('Café','10 g · 80+ pontos SCA'),('Origem','Sul de Minas, Região Vulcânica'),('Produção','5 dias úteis após a arte')]),
 'branco': dict(sl='branco-premium', n='Branco Premium', v='278', f=[[50,6.9],[100,6.8],[150,6.7],[200,6.6],[250,6.5],[300,6.4],[400,6.15],[500,5.9]], med='10 × 15 cm · preto ou colorido',
   res='O sachê branco no formato maior, para marcas que pedem um visual limpo. Em preto ou colorido, pelo mesmo preço.',
   fotos=ML('branco-premium', ['Branco Premium com a sua marca', 'Diferenciais da Drip', 'Impressão em preto ou colorida', 'Formato 10 x 15 cm exclusivo da Drip', 'O que vem no kit', 'Marcas que já servem o Branco Premium']),
   ficha=[('Tamanho','10 × 15 cm'),('Material','Branco premium'),('Impressão','Preto ou colorido'),('Café','10 g · 80+ pontos SCA'),('Origem','Sul de Minas, Região Vulcânica'),('Produção','5 dias úteis após a arte')]),
}

PARA_QUEM = {
 'kraft': ['Brinde para clientes e fornecedores', 'Brinde de fim de ano e de Natal para a equipe', 'Kit de boas-vindas, onboarding e endomarketing', 'Lembrancinha de casamento, formatura, aniversário e chá de bebê', 'Brinde de feira, congresso e evento corporativo'],
 'kraftp': ['Brinde corporativo para clientes, parceiros e fornecedores', 'Brinde de fim de ano e de Natal para a equipe', 'Kit de boas-vindas, onboarding e endomarketing', 'Lembrancinha de casamento, formatura, aniversário e chá de bebê', 'Brinde de feira, congresso e evento corporativo'],
 'branco': ['Lembrancinha de casamento, bodas, formatura, aniversário e chá de bebê', 'Brinde corporativo para clientes, parceiros e fornecedores', 'Brinde de fim de ano e de Natal para a equipe', 'Kit de boas-vindas, onboarding e endomarketing', 'Brinde de feira, congresso e evento corporativo'],
}
SACHE = {
 'kraft': ('O sachê kraft 10 × 12 cm', ['Impressão direta na embalagem, em 1 cor, preto sólido, sem etiqueta ou adesivo colado.', 'Pode levar logo, nome, frase ou data.', 'O fundo é sempre o próprio kraft: não fazemos fundo colorido nem foto ou arte cobrindo o sachê.', 'Quer impressão colorida ou mais espaço para a arte? Veja a linha Premium 10 × 15 cm, em kraft ou branco.']),
 'kraftp': ('O sachê kraft premium 10 × 15 cm', ['Papel mais liso e cantos arredondados.', '25% mais área para a sua arte que o drip tradicional de 10 × 12 cm. Formato produzido só pela Drip Coffee Label.', 'Impressão em preto sólido ou colorida, direto na embalagem, sem etiqueta colada. O preço é o mesmo.', 'A cor vai na logo, no nome, na frase ou na ilustração. O fundo é sempre o próprio kraft: sem fundo colorido nem foto cobrindo o sachê.']),
 'branco': ('O sachê branco premium 10 × 15 cm', ['Branco que dá contraste e nitidez à sua marca. É o modelo que indicamos para casamentos.', '25% mais área para a sua arte que o drip tradicional de 10 × 12 cm. Formato produzido só pela Drip Coffee Label.', 'Impressão em preto sólido ou colorida, direto na embalagem, sem etiqueta colada. O preço é o mesmo.', 'A cor vai na logo, no nome, na frase ou na ilustração. O fundo é sempre o próprio branco do sachê: sem fundo colorido nem foto cobrindo.']),
}
KIT = {'kraft': 'sachê kraft 10 × 12 cm', 'kraftp': 'sachê kraft premium 10 × 15 cm', 'branco': 'sachê branco premium 10 × 15 cm'}
COR_FAQ = {
 'kraft': 'Neste modelo a impressão é em preto, direto no kraft. Para impressão colorida, temos a linha Premium 10 × 15 cm, em kraft ou branco, com o mesmo café e pelo mesmo preço entre preto e colorido.',
 'kraftp': 'Você escolhe preto ou colorida, pelo mesmo preço, na aprovação da arte. A cor vai na sua logo e na sua arte; o fundo é sempre o próprio sachê.',
 'branco': 'Você escolhe preto ou colorida, pelo mesmo preço, na aprovação da arte. A cor vai na sua logo e na sua arte; o fundo é sempre o próprio sachê.',
}
def faq(k, d):
    q = [('A impressão pode ser colorida?', COR_FAQ[k]),
         ('Posso colocar uma foto ou um fundo colorido?', 'Não fazemos fundo colorido nem foto ou arte cobrindo o sachê. Imprimimos a sua logo, nome, frase ou data sobre o próprio sachê.'),
         ('Qual arquivo da logo devo enviar?', 'De preferência em vetor: AI, EPS, SVG ou PDF vetorial, o arquivo original da sua marca. PNG ou JPG também servem, com pelo menos 1.000 pixels no lado maior. Print, foto da logo ou imagem menor não servem. Você envia pelo WhatsApp depois da compra.'),
         ('Não tenho a logo em vetor. E agora?', 'PNG ou JPG também servem, com pelo menos 1.000 pixels no lado maior. Se a sua imagem for menor, peça o arquivo original a quem criou a sua marca (designer ou gráfica). Se não conseguir, ou se você não tem logo nem arte, criamos a arte do seu sachê sem custo. Fale com a gente pelo WhatsApp.'),
         ('Não tenho logo nem arte. Vocês criam?', 'Sim, sem custo. Criamos a arte do sachê com o nome, uma frase ou uma data que você escolher, e mandamos a prova digital para você aprovar, com 2 ajustes incluídos.'),
         ('Posso usar mais de uma arte?', 'Não. Cada pedido leva uma arte só, em qualquer quantidade. Para outra arte, faça outro pedido.'),
         ('Qual é o prazo?', 'Produzimos em 5 dias úteis depois da aprovação da arte. Em seguida vem o prazo da transportadora, calculado pelo CEP no carrinho.'),
         ('Qual é a validade do café?', '6 meses. O café é 100% arábica, torra média, moído na medida para o preparo em drip.'),
         ('Precisa de cafeteira?', 'Não. Abra o sachê, encaixe as abas na borda da xícara, despeje água quente aos poucos e aguarde coar.')]
    return ''.join('<details><summary>%s</summary><p>%s</p></details>' % x for x in q), q

SKU = {'kraft': '4001', 'kraftp': '5005', 'branco': '5001'}
CARD = {'kraft': 'p-kraft-cut.webp?v=7', 'kraftp': 'p-kraft-premium-cor-cut.webp?v=7', 'branco': 'p-branco-cor-cut.webp?v=7'}
brl = lambda v: ('R$ %.2f' % v).replace('.', ',')
OK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

# Estilo da página de produto: artes/pagina_produto.py (o mesmo em todos os produtos)

for k, d in M.items():
    fs = fotos(d['sl'], [(f, f, a) for f, c, a in d['fotos']])
    f0 = fs[0]
    # Faixas por quantidade (Adriano, 24/11): por unidade, mínimo 50, R$ 0,10 a menos a cada 50 até 300, R$ 0,25 de 300 a 400 e de 400 a 500 (Precificação 31)
    fx = faixas(d['f'])
    cor = [] if k == 'kraft' else ['Preto ou colorido pelo mesmo preço, escolhido na aprovação da arte. Colorido para logo ou texto, sem foto nem fundo cheio.']
    outros = ''.join('''<a class="prod mini" href="../%s/"><div class="img"><img src="../../assets/img/%s" alt="Drip %s" loading="lazy"></div><div class="tx"><h3>%s</h3><p class="med">%s</p><p class="de">a partir de <b>%s</b>/sachê</p><span class="ver">Ver modelo</span></div></a>'''
                     % (d2['sl'], CARD[k2], d2['n'], d2['n'], d2['med'], brl(d2['f'][-1][1])) for k2, d2 in M.items() if k2 != k)
    url = 'https://driplabel.bloomingclub.com.br/modelos/%s/' % d['sl']
    compare = '<section class="sec cinza">\n  <div class="wrap">\n    <div class="cab"><span class="olho">Outros modelos</span><h2>Compare com</h2></div>\n    <div class="outros">%s</div>\n  </div>\n</section>\n' % outros
    abaixo, perg = secoes('Drip coffee personalizado ' + d['n'], 'personalizado', PARA_QUEM[k], SACHE[k], d['ficha'], faq(k, d)[1],
        extra='<h3 style="margin-top:22px">O que vem no pedido</h3><ul class="lst"><li>Os drips personalizados em %s, na quantidade escolhida (a partir de 50, de 10 em 10), enviados em caixa.</li><li>Arte criada por nós, sem custo, mesmo para quem não tem logo, com prova digital e 2 ajustes incluídos.</li></ul>' % KIT[k],
        depois=compare)
    desc = 'Drip coffee %s personalizado com a sua marca, café especial 80+ SCA. A partir de 50 sachês, de %s a %s por sachê. Arte sem custo.' % (d['n'], brl(d['f'][-1][1]), brl(d['f'][0][1]))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Product", "@id": url + "#produto", "url": url, "sku": SKU[k], "name": "Drip coffee personalizado " + d['n'], "description": d['res'],
         "category": "Café especial personalizado", "material": d['ficha'][1][1],
         "image": ["https://driplabel.bloomingclub.com.br/assets/img/" + f[0].split('?')[0] for f in fs],
         "brand": {"@type": "Brand", "name": "Drip Coffee Label"},
         "offers": {"@type": "Offer", "priceCurrency": "BRL", "price": "%.2f" % (d['f'][0][0] * d['f'][0][1]), "eligibleQuantity": {"@type": "QuantitativeValue", "minValue": d['f'][0][0], "unitText": "sachês"}, "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition", "url": url, "seller": {"@id": "https://driplabel.bloomingclub.com.br/#organization"}}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in perg]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": "https://driplabel.bloomingclub.com.br/"},
            {"@type": "ListItem", "position": 2, "name": "Modelos", "item": "https://driplabel.bloomingclub.com.br/#modelos"},
            {"@type": "ListItem", "position": 3, "name": d['n'], "item": url}]}]}
    pg = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Drip coffee personalizado {d['n']} {d['med'].split(' · ')[0]} | Drip Coffee Label</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Drip Coffee Label">
<meta property="og:url" content="{url}">
<meta property="og:title" content="Drip coffee personalizado {d['n']} | Drip Coffee Label">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://driplabel.bloomingclub.com.br/assets/img/og/{d['sl']}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta property="product:price:amount" content="{d['f'][-1][1]:.2f}">
<meta property="product:price:currency" content="BRL">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Drip coffee personalizado {d['n']} | Drip Coffee Label">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="https://driplabel.bloomingclub.com.br/assets/img/og/{d['sl']}.jpg">
<link rel="preload" as="image" href="../../assets/img/{f0[0]}" fetchpriority="high">
<link rel="icon" href="../../favicon.ico">
{fontes}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{estilo}
{CSS}
{pixel}
</head>
<body>
{topo}
<main class="wrap">
  <nav class="migalha" aria-label="Você está em"><a href="../../">Início</a> / <a href="../">Modelos</a> / {d['n']}</nav>
  <div class="pp" data-modelo="{k}">
    {galeria(fs)}{GAL}
    <div class="info">
      <span class="olho">Drip coffee personalizado</span>
      <h1>{d['n']}</h1>
      <p class="med">{d['med']}</p>
      <p class="res">{d['res']}</p>
      <div class="fx" role="group" aria-label="Preço por quantidade">{fx}</div>
      <div class="linha-q">
        <div class="stepper"><button type="button" data-passo="-1" aria-label="Menos 10 sachês">−</button><output class="js-n tnum">50 sachês</output><button type="button" data-passo="1" aria-label="Mais 10 sachês">+</button></div>
        <div class="tot"><span class="js-un">{brl(d['f'][0][1])} por sachê</span><b class="js-tot tnum">{brl(d['f'][0][1]*50)}</b></div>
      </div>
      <a class="btn btn-cafe js-comprar" data-produto="{k}" href="#">Comprar</a>
      <a class="btn btn-linha js-zap" data-origem="pagina-{k}" href="#" target="_blank" rel="noopener">Falar com a gente</a>
      {garantias(['Você manda a logo e nós montamos a arte, sem custo. Não tem logo nem arte? Criamos do zero, também sem custo. Nada é impresso antes do seu ok.'] + cor + ['Uma arte por pedido, a partir de 50 sachês.', 'Pronto em 5 dias úteis depois da aprovação. Frete calculado pelo CEP no carrinho.'])}
    </div>
  </div>
</main>
{abaixo}{rodape}
{zap}
<script>
(function(){{
  var M={json.dumps({k: dict(n=d['n'], f=d['f'], v=d['v'])}, ensure_ascii=False)}['{k}'];
  var UTM='utm_source=drip-landing&utm_medium=site&utm_campaign=brindes&utm_content=pagina-{k}';
  var ZAP='https://wa.me/5554997081666?text='+encodeURIComponent('Olá! Vim pelo site da Drip Coffee Label e quero falar com um especialista sobre o drip '+M.n+'.');
  var brl=function(v){{return v.toLocaleString('pt-BR',{{style:'currency',currency:'BRL'}})}};
  document.querySelectorAll('.js-zap').forEach(function(a){{a.href=ZAP}});
  // Quantidade em sachês: mínimo 50, de 10 em 10 (o carrinho trava no mínimo pelo campo Tamanho do produto)
  var c=document.querySelector('.pp'),MIN=50,PASSO=10,q=MIN,menos=c.querySelector('[data-passo="-1"]'),mais=c.querySelector('[data-passo="1"]'),fx=c.querySelectorAll('.fx button');
  function preco(n){{var p=M.f[0][1];M.f.forEach(function(x){{if(n>=x[0])p=x[1]}});return p}}
  function mostra(){{var u=preco(q);
    c.querySelector('.js-n').textContent=q+' sachês';c.querySelector('.js-un').textContent=brl(u)+' por sachê';c.querySelector('.js-tot').textContent=brl(u*q);
    menos.disabled=q<=MIN;mais.disabled=q>=5000;
    fx.forEach(function(b,j){{var de=M.f[j][0],ate=j+1<M.f.length?M.f[j+1][0]:1e9;b.setAttribute('aria-pressed',String(q>=de&&q<ate))}});
    c.querySelector('.js-comprar').href='https://www.bloomingclub.com.br/checkout/cart/item/add/'+M.v+'?quantity='+q+'&'+UTM}}
  c.addEventListener('click',function(e){{
    var b=e.target.closest('[data-passo]');if(b){{q=Math.max(MIN,Math.min(5000,q+(+b.dataset.passo)*PASSO));mostra();return}}
    var f=e.target.closest('.fx button');if(f){{q=+f.dataset.q;mostra();return}}
    var t=e.target.closest('.mi button');if(t){{var im=document.getElementById('foto'),tj=c.querySelector('.pr .tarja');im.src=t.dataset.src;im.alt=t.dataset.alt;im.className=t.dataset.cena==='1'?'cena':'';
      if(tj)tj.style.display=t.dataset.cena==='1'?'none':'';
      c.querySelectorAll('.mi button').forEach(function(x){{x.setAttribute('aria-current',String(x===t))}})}}}});
  mostra();
  // Pixel: igual ao da inicial. Aqui a pessoa já está vendo o produto, então o WhatsApp também conta como Lead.
  var PX_DRIP='1636404041306148',PX_NUVEM='29552796950978987';
  function ev(nome,dados){{try{{if(!window.fbq)return;dados=dados||{{}};
    if(nome==='InitiateCheckout'){{fbq('trackSingle',PX_DRIP,nome,dados);fbq('trackSingleCustom',PX_NUVEM,'IrParaLoja',dados)}}
    else{{fbq('track',nome,dados)}}}}catch(e){{}}}}
  try{{sessionStorage.setItem('drip_viu','1')}}catch(x){{}}
  ev('ViewContent',{{content_type:'product',content_ids:['{k}'],content_name:'pagina-{k}'}});
  var leadFeito=false;
  function lead(nome){{try{{if(leadFeito)return;try{{if(sessionStorage.getItem('drip_lead')){{leadFeito=true;return}}}}catch(x){{}}
    if(!window.fbq)return;fbq('trackSingle',PX_NUVEM,'Lead',{{content_name:nome}});leadFeito=true;
    try{{sessionStorage.setItem('drip_lead','1')}}catch(x){{}}}}catch(e){{}}}}
  document.addEventListener('click',function(e){{
    var a=e.target.closest&&e.target.closest('a');if(!a)return;
    if(a.classList.contains('js-zap')){{var o=a.getAttribute('data-origem')||'whatsapp';ev('Contact',{{content_name:o}});lead('whatsapp-'+o)}}
    else if(a.hasAttribute('data-produto')){{var pr=a.getAttribute('data-produto');ev('InitiateCheckout',{{content_type:'product',content_ids:[pr],content_name:'pagina-'+pr}});lead('loja-'+pr)}}
  }},true);
}})();
</script>
</body>
</html>
'''
    os.makedirs(os.path.join(RAIZ, 'modelos', d['sl']), exist_ok=True)
    open(os.path.join(RAIZ, 'modelos', d['sl'], 'index.html'), 'w', encoding='utf-8').write(pg)
    print('modelos/%s/' % d['sl'])

# Arquivo de produtos do catálogo da Meta
import gerar_feed_meta
gerar_feed_meta.main()
