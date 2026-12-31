#!/usr/bin/env python3
"""Galeria das páginas de produto da Drip (Adriano, 06/12): imagens feitas para o site, iguais em todos os produtos.

Regra: primeiro as fotos reais do produto; depois os cartões de informação, sempre na mesma ordem:
O sachê, Preto ou colorido (só personalizado premium), As artes (só tema), Como funciona, O café, Como preparar.
Cartões no visual do site (fundo areia, Cormorant Garamond e Outfit), sem texto de anúncio. A Shopee e o Mercado Livre
servem só de fonte de informação, nunca de imagem.

Saída: assets/img/produto/<slug>/NN.webp (cartões 1100 px; fotos até 1600 px, com o perfil de cor do original) e NN-p.webp (240 px). Fotos reais são só copiadas (recorte quadrado feito por artes/recortar_fotos.py, com o drip inteiro).
Rodar: python3 artes/imagens_produto.py [slug ...]   (sem slug: todos do PRODUTOS)
Precisa do Playwright com o Chromium (python3 -m playwright install chromium).
"""
import asyncio, json, shutil, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
IMG = R / 'assets/img'
FONTES = R / 'artes/fontes'
C = json.loads((R / 'catalogo/modelos.json').read_text())
AD = json.loads((R / 'catalogo/adaptaveis.json').read_text())

MED = {'kraft-classico': ('Kraft Clássico', '10 × 12 cm', 10, 12, 'Kraft natural, aspecto rústico'),
       'kraft-premium': ('Kraft Premium', '10 × 15 cm', 10, 15, 'Kraft liso, cantos arredondados'),
       'branco-premium': ('Branco Premium', '10 × 15 cm', 10, 15, 'Papel branco')}
IMPRESSAO = {'kraft-classico': 'Preto sólido', 'kraft-premium': 'Preto ou colorida', 'branco-premium': 'Preto ou colorida'}

from pagina_produto import PASSOS  # textos dos passos: um lugar só (a página e a imagem dizem o mesmo)

# Cada produto: tipo, sachês e fotos reais (arquivo em assets/img, texto alternativo). Capa = 1ª foto (também a do cartão do catálogo).
PRODUTOS = {
    'kraft-classico': {'tipo': 'personalizado', 'saches': ['kraft-classico'], 'capa': (['kraft-classico'], 'Drip Kraft Clássico com a sua marca impressa em preto'), 'fotos': [
        ('real/floema-q.webp', 'Drip Kraft Clássico da Floema Arquitetura, foto real'),
        ('real/binotto-q.webp', 'Drip Kraft Clássico da Binotto & Zanette, foto real'),
        ('real/brastelha-q.webp', 'Drip Kraft Clássico da Brastelha, foto real'),
        ('real/carol-fardo-q.webp', 'Drip Kraft Clássico de formatura ao lado da xícara, foto real'),
        ('real/casa-yoni-q.webp', 'Drip Kraft Clássico da Casa Yoni com a xícara, foto real')]},
    'kraft-premium': {'tipo': 'personalizado', 'saches': ['kraft-premium'], 'capa': (['kraft-premium', 'kraft-premium-colorido'], 'Drip Kraft Premium com a sua marca, em preto e colorido'), 'fotos': [
        ('real/dkj-q.webp', 'Drip Kraft Premium da DKJ Psicologia, foto real'),
        ('real/clrd-q.webp', 'Drip Kraft Premium colorido da CLRD, foto real'),
        ('real/matrikem-q.webp', 'Drip Kraft Premium da MatriKem, foto real'),
        ('real/carina-acioly-q.webp', 'Drip Kraft Premium colorido de fim de ano com a xícara, foto real')]},
    'branco-premium': {'tipo': 'personalizado', 'saches': ['branco-premium'], 'capa': (['branco-premium', 'branco-premium-colorido'], 'Drip Branco Premium com a sua marca, em preto e colorido'), 'fotos': [
        ('real/nieto-branco-q.webp', 'Drip Branco Premium da Nieto, foto real'),
        ('real/conceito-q.webp', 'Drip Branco Premium da Conceito Joias, foto real')]},
    'pitagoras': {'tipo': 'pronta_uma', 'saches': ['branco-premium'], 'impressao': 'Colorida, frente e verso', 'capa': (['pitagoras-frente', 'pitagoras-verso'], 'Drip Pitágoras: frente e verso do sachê branco'), 'fotos': [
        ('real/pitagoras-frente-q.webp', 'Drip Pitágoras, frente do sachê, foto real'),
        ('real/pitagoras-verso-q.webp', 'Drip Pitágoras, verso do sachê, foto real')]},
    'kit-natal': {'tipo': 'kit', 'saches': ['kraft-premium', 'branco-premium'], 'fotos': [
        ('artes/kit-natal/05.webp', 'Drip de Natal Gratidão, foto real'),
        ('real/natal-noel-q.webp', 'Drip de Natal Papai Noel, foto real'),
        ('real/natal-arvore-q.webp', 'Drip de Natal Árvore Boas Festas ao lado do drip na xícara, foto real'),
        ('real/natal-laco-q.webp', 'Drip de Natal Laço de Natal, foto real'),
        ('real/natal-caneca-q.webp', 'Drip de Natal Caneca Feliz Natal, foto real')]},
    'cafe-e-cafe': {'tipo': 'pronta', 'tema': True, 'saches': ['kraft-classico', 'kraft-premium', 'branco-premium'], 'fotos': [
        ('real/cafe-e-cafe-cafe-e-vida-q.webp', 'Drip Café é Vida em sachê branco ao lado do drip na caneca, foto real'),
        ('real/cafe-e-cafe-ta-bao-q.webp', 'Drip Tá Bão em kraft premium, foto real'),
        ('real/cafe-e-cafe-cafe-cafe-e-mais-cafe-q.webp', 'Drip Café, Café e Mais Café em kraft clássico, foto real'),
        ('real/cafe-e-cafe-uai-so-q.webp', 'Drip Uai, Sô em sachê branco, foto real'),
        ('real/cafe-e-cafe-formulario-mineiro-q.webp', 'Drip Formulário Mineiro em kraft premium, foto real')]},
    'casamento': {'tipo': 'adaptavel', 'tema': True, 'saches': ['kraft-classico', 'kraft-premium', 'branco-premium'], 'fotos': [
        ('real/casamento-chuva-de-graos_kraft-premium-q.webp', 'Drip de casamento Chuva de Grãos em kraft premium ao lado da caneca, foto real'),
        ('real/casamento-votos_branco-premium-q.webp', 'Drip de casamento Votos em sachê branco, foto real'),
        ('real/casamento-guirlanda-de-florada_branco-premium-q.webp', 'Drip de casamento Guirlanda de Florada em sachê branco, foto real'),
        ('real/casamento-pombinhos_kraft-premium-q.webp', 'Drip de casamento Pombinhos em kraft premium, foto real'),
        ('real/casamento-ramo-de-cafeeiro_kraft-classico-q.webp', 'Drip de casamento Ramo de Cafeeiro em kraft clássico, foto real'),
        ('real/casamento-chuva-de-graos_branco-premium-q.webp', 'Drip de casamento Chuva de Grãos em sachê branco, foto real')],
        'mockups': [(['casamento-bem-casado'], 'Simulação da arte Bem-casado em kraft clássico')]},
    'formatura': {'tipo': 'adaptavel', 'tema': True, 'saches': ['kraft-classico', 'kraft-premium', 'branco-premium'], 'fotos': [
        ('real/formatura-medicina_branco-premium-q.webp', 'Drip de formatura de Medicina em sachê branco, foto real'),
        ('real/formatura-direito_kraft-classico-q.webp', 'Drip de formatura de Direito em kraft clássico, foto real'),
        ('real/formatura-odontologia_kraft-premium-q.webp', 'Drip de formatura de Odontologia em kraft premium, foto real'),
        ('real/formatura-pedagogia_branco-premium-q.webp', 'Drip de formatura de Pedagogia em sachê branco, foto real'),
        ('real/formatura-fisioterapia_kraft-premium-q.webp', 'Drip de formatura de Fisioterapia em kraft premium, foto real'),
        ('real/formatura-administracao_kraft-classico-q.webp', 'Drip de formatura de Administração em kraft clássico, foto real')],
        'mockups': [(['formatura-microlote-do-formando'], 'Simulação da arte Microlote do Formando em kraft clássico')]},
    # Artes ainda sem foto real (Adriano, 31/12: a foto é sugestão e não segura a publicação): a galeria abre com a simulação
    # da arte sobre o sachê liso oficial (artes/importar_pdf.py), sempre com o aviso na imagem. Chegou foto real: pôr em 'fotos'.
    'aniversario-infantil': {'tipo': 'adaptavel', 'tema': True, 'saches': ['kraft-classico', 'kraft-premium', 'branco-premium'], 'fotos': [], 'mockups': [
        (['aniversario-infantil-jardim-encantado', 'aniversario-infantil-abraco-de-recife'], 'Simulação das artes Jardim Encantado e Abraço de Recife em sachês brancos'),
        (['aniversario-infantil-safari-baby', 'aniversario-infantil-grande-premio'], 'Simulação das artes Safari Baby e Grande Prêmio em kraft premium'),
        (['aniversario-infantil-super-heroi', 'aniversario-infantil-astronauta'], 'Simulação das artes Super-herói e Astronauta em kraft clássico')]},
    'maternidade': {'tipo': 'adaptavel', 'tema': True, 'saches': ['kraft-classico', 'kraft-premium', 'branco-premium'], 'fotos': [], 'mockups': [
        (['maternidade-concha-berco', 'maternidade-aviao-de-papel'], 'Simulação das artes Concha Berço e Avião de Papel em sachês brancos'),
        (['maternidade-safari', 'maternidade-mobile-de-cafeeiro'], 'Simulação das artes Safári e Móbile de Cafeeiro em kraft premium'),
        (['maternidade-ursinho-com-bule', 'maternidade-coelhinho-na-manta'], 'Simulação das artes Ursinho com Bule e Coelhinho na Manta em kraft clássico')]},
    'aniversario': {'tipo': 'adaptavel', 'tema': True, 'saches': ['kraft-premium', 'branco-premium'], 'fotos': [], 'mockups': [
        (['aniversario-xicara-de-porcelana', 'aniversario-boas-conversas'], 'Simulação das artes Xícara de Porcelana e Boas Conversas em sachês brancos'),
        (['aniversario-lado-b', 'aniversario-decada-nova'], 'Simulação das artes Lado B e Década Nova em kraft premium')]},
}

CSS = f"""
@font-face{{font-family:Cormorant;src:url({(FONTES/'cormorant-garamond-latin-300-normal.woff2').as_uri()});font-weight:300}}
@font-face{{font-family:Cormorant;src:url({(FONTES/'cormorant-garamond-latin-400-normal.woff2').as_uri()});font-weight:400}}
@font-face{{font-family:Cormorant;src:url({(FONTES/'cormorant-garamond-latin-500-normal.woff2').as_uri()});font-weight:500}}
@font-face{{font-family:Cormorant;src:url({(FONTES/'cormorant-garamond-latin-400-italic.woff2').as_uri()});font-style:italic}}
@font-face{{font-family:Outfit;src:url({(FONTES/'outfit-latin-300-normal.woff2').as_uri()});font-weight:300}}
@font-face{{font-family:Outfit;src:url({(FONTES/'outfit-latin-400-normal.woff2').as_uri()});font-weight:400}}
@font-face{{font-family:Outfit;src:url({(FONTES/'outfit-latin-500-normal.woff2').as_uri()});font-weight:500}}
@font-face{{font-family:Outfit;src:url({(FONTES/'outfit-latin-600-normal.woff2').as_uri()});font-weight:600}}
*{{box-sizing:border-box;margin:0;padding:0;font-variant-numeric:lining-nums !important}}
html,body{{width:1100px;height:1100px;overflow:hidden}}
body{{background:#F0EEEC;font-family:Outfit;font-weight:300;color:#3F3D3B;position:relative;font-variant-numeric:lining-nums}}
.c{{position:absolute;inset:0;padding:84px 84px 0}}
.olho{{font:500 26px Outfit;letter-spacing:.24em;text-transform:uppercase;color:#854734}}
h2{{font:400 92px/1 Cormorant;color:#1D1D1B;margin-top:20px;letter-spacing:-.01em}}
.sub{{font:300 36px/1.35 Outfit;margin-top:20px;max-width:900px}}
.marca{{position:absolute;right:84px;bottom:64px;height:70px;opacity:.9}}

.rows{{margin-top:36px}}
.rows div{{display:flex;justify-content:space-between;align-items:baseline;gap:30px;padding:22px 0;border-bottom:1px solid #CDCCCC}}
.rows div:first-child{{border-top:1px solid #CDCCCC}}
.rows span{{font:500 22px Outfit;letter-spacing:.16em;text-transform:uppercase;color:#716F6E;white-space:nowrap}}
.rows b{{font:400 48px/1.1 Cormorant;color:#1D1D1B;text-align:right}}
"""


def pag(corpo, logo=False):
    lg = f'<img class="marca" src="{(IMG/"logo.png").as_uri()}">' if logo else ''
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{corpo}{lg}</body></html>'


def u(p):
    return (IMG / p).as_uri()


def card_sache(saches, impressao=None):
    if len(saches) == 1:
        s = saches[0]; nome, med, w, h, mat = MED[s]
        alt = 470; larg = round(alt * w / h)
        return pag(f'''<div class="c"><span class="olho">O sachê</span><h2>{nome}</h2>
<div style="display:flex;gap:56px;margin-top:44px;align-items:flex-start">
 <div style="flex:1;font:300 36px/1.3 Outfit">
  <p style="font:400 54px/1 Cormorant;color:#1D1D1B">{med}</p><p style="margin-top:10px">{mat}</p>
  <p style="font:400 54px/1 Cormorant;color:#1D1D1B;margin-top:40px">{impressao or IMPRESSAO[s]}</p><p style="margin-top:10px">Impressão direto no sachê</p>
  <p style="font:400 54px/1 Cormorant;color:#1D1D1B;margin-top:40px">10 g</p><p style="margin-top:10px">De café, com filtro de papel</p></div>
 <div style="position:relative;width:{larg+60}px;height:{alt+60}px;flex:none">
  <img src="{u('adaptaveis/bases/'+s+'.webp')}" style="position:absolute;left:0;top:0;width:{larg}px;height:{alt}px;object-fit:fill;filter:drop-shadow(0 14px 18px rgba(40,25,15,.18))">
  <div style="position:absolute;left:8px;width:{larg-16}px;top:{alt+22}px;border-top:1px solid #716F6E"></div>
  <div style="position:absolute;left:0;width:{larg}px;top:{alt+30}px;text-align:center;font:500 24px Outfit;letter-spacing:.12em;color:#716F6E">{w} CM</div>
  <div style="position:absolute;left:{larg+22}px;top:8px;height:{alt-16}px;border-left:1px solid #716F6E"></div>
  <div style="position:absolute;left:{larg+30}px;top:{alt//2-30}px;font:500 24px Outfit;letter-spacing:.12em;color:#716F6E;writing-mode:vertical-rl">{h} CM</div>
 </div></div></div><div class="fio"></div>''')
    # vários sachês (tema): lado a lado, na escala real
    esc = 34  # px por cm
    cols = ''.join(f'''<div style="text-align:center;width:310px"><div style="height:{15*esc}px;display:flex;align-items:flex-end;justify-content:center">
<img src="{u('adaptaveis/bases/'+s+'.webp')}" style="width:{MED[s][2]*esc}px;height:{MED[s][3]*esc}px;object-fit:fill;filter:drop-shadow(0 12px 16px rgba(40,25,15,.18))"></div>
<p style="font:400 44px/1.05 Cormorant;color:#1D1D1B;margin-top:30px;white-space:nowrap">{MED[s][0]}</p><p style="font:300 32px Outfit;margin-top:8px">{MED[s][1]}</p></div>''' for s in saches)
    return pag(f'''<div class="c"><span class="olho">O sachê</span><h2>Cada arte no seu sachê</h2>
<p class="sub">Todos com filtro e 10 g de café.</p>
<div style="display:flex;justify-content:space-between;margin-top:60px">{cols}</div></div>''')


def card_capa(arqs, aviso=''):
    """Capa com o mockup padrão sobre a base oficial (assets/img/sua-marca/, do artes/importar_bases.py): um sachê ou dois lado a lado."""
    if len(arqs) == 1:
        corpo = f'<img src="{u("sua-marca/" + arqs[0] + ".webp")}" style="position:absolute;left:50%;top:52%;height:860px;transform:translate(-50%,-50%);filter:drop-shadow(0 24px 30px rgba(40,25,15,.22))">'
    else:
        corpo = (f'<img src="{u("sua-marca/" + arqs[1] + ".webp")}" style="position:absolute;left:500px;top:130px;height:780px;transform:rotate(6deg);filter:drop-shadow(0 20px 26px rgba(40,25,15,.2))">'
                 f'<img src="{u("sua-marca/" + arqs[0] + ".webp")}" style="position:absolute;left:90px;top:190px;height:780px;transform:rotate(-5deg);filter:drop-shadow(0 24px 30px rgba(40,25,15,.25))">')
    return f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;width:1100px;height:1100px;overflow:hidden;background:#EDE6DC;position:relative}}</style></head><body>{corpo}{aviso}</body></html>'


AVISO = '<p style="position:absolute;left:0;right:0;bottom:34px;margin:0;text-align:center;font:300 26px Outfit,sans-serif;color:#716F6E">Simulação da arte sobre o sachê</p>'


def card_cores(s):
    pre = 'sua-marca/' + s
    im = lambda f, t: f'''<div style="text-align:center"><img src="{u(f)}" style="height:500px;filter:drop-shadow(0 14px 18px rgba(40,25,15,.18))">
<p style="font:500 26px Outfit;letter-spacing:.2em;text-transform:uppercase;color:#716F6E;margin-top:24px">{t}</p></div>'''
    return pag(f'''<div class="c"><span class="olho">Impressão</span><h2>Preto ou colorido,<br>pelo mesmo preço</h2>
<div style="display:flex;justify-content:center;gap:90px;margin-top:40px">{im(pre+'.webp', 'Preto')}{im(pre+'-colorido.webp', 'Colorido')}</div>
<p style="font:300 32px/1.35 Outfit;margin-top:30px;text-align:center">O fundo é sempre o próprio sachê.</p></div>''', logo=False)


def card_artes(tema):
    t = next(x for x in AD['temas'] if x['slug'] == tema)
    ms = t['modelos']
    n = len(ms); cols = 3 if n == 6 else n if n < 6 else 5 if n <= 10 else 6
    alt_mini, larg_mini = (240, 190) if n == 6 else (300, 190) if n < 6 else (200, 136) if n <= 12 else (160, 120)
    sub = t.get('sub_artes', 'Com os seus textos.') if t.get('tipo') != 'pronta' else 'Impressas exatamente como nas imagens.'
    cel = ''.join(f'''<div style="text-align:center"><div style="height:{alt_mini}px;display:flex;align-items:center;justify-content:center">
<img src="{u('adaptaveis/'+tema+'/mini/'+m['slug']+'_'+(m.get('saches') or [m['sache']])[0]+'.webp')}" style="max-height:{alt_mini}px;max-width:{larg_mini}px;filter:drop-shadow(0 8px 10px rgba(40,25,15,.16))"></div>
<p style="font:500 28px Outfit;letter-spacing:.08em;color:#854734;margin-top:12px">{k+1:02d}</p></div>'''
                  for k, m in enumerate(ms))
    return pag(f'''<div class="c"><span class="olho">As artes</span><h2>{n} artes para escolher</h2>
<p class="sub">{sub}</p>
<div style="display:grid;grid-template-columns:repeat({cols},1fr);gap:34px 22px;margin-top:56px">{cel}</div></div>''', logo=False)


def card_passos(tipo):
    tit, ps = PASSOS[tipo]
    li = ''.join(f'''<div style="display:flex;gap:40px;align-items:baseline;padding:26px 0;border-bottom:1px solid #CDCCCC">
<b style="font:300 84px/1 Cormorant;color:#854734;width:110px;flex:none">{k+1:02d}</b>
<div><p style="font:400 52px/1.05 Cormorant;color:#1D1D1B">{a}</p><p style="font:300 30px/1.3 Outfit;margin-top:8px">{b}</p></div></div>''' for k, (a, b) in enumerate(ps))
    return pag(f'''<div class="c"><span class="olho">Como funciona</span><h2>{tit}</h2><div style="margin-top:30px;border-top:1px solid #CDCCCC">{li}</div></div>''')


def card_cafe():
    return pag(f'''<div class="c"><span class="olho">O café</span>
<div style="display:flex;align-items:center;gap:40px;margin-top:10px"><b style="font:300 300px/1 Cormorant;color:#854734;letter-spacing:-.03em">80+</b>
<p style="font:400 58px/1.05 Cormorant;color:#1D1D1B">pontos SCA,<br>avaliado por<br>Q-Grader</p></div>
<div class="rows" style="margin-top:20px"><div><span>Origem</span><b>Única, Sul de Minas</b></div><div><span>Grão</span><b>100% arábica</b></div>
<div><span>Torra</span><b>Média</b></div><div><span>Produção</span><b>Selado um a um</b></div><div><span>Validade</span><b>6 meses</b></div></div></div>''')


def card_preparo():
    ps = [('Abra', 'o sachê'), ('Encaixe', 'na xícara'), ('Despeje', 'água quente')]
    co = ''.join(f'''<div style="flex:1"><b style="font:300 80px/1 Cormorant;color:#854734">{k+1:02d}</b><p style="font:400 50px/1.05 Cormorant;color:#1D1D1B;margin-top:10px">{a}</p>
<p style="font:300 32px/1.3 Outfit;margin-top:4px">{b}</p></div>''' for k, (a, b) in enumerate(ps))
    return pag(f'''<img src="{u('preparo.webp')}" style="position:absolute;left:0;top:0;width:1100px;height:520px;object-fit:cover;object-position:50% 55%">
<div class="c" style="top:520px;padding-top:50px"><span class="olho">Como preparar</span><h2 style="font-size:74px;margin-top:12px">Sem cafeteira</h2>
<div style="display:flex;gap:40px;margin-top:30px">{co}</div></div>''', logo=False)


def lista(slug):
    p = PRODUTOS[slug]
    itens = ([('html', card_capa(p['capa'][0]), p['capa'][1])] if p.get('capa') else []) + [('foto', f, a) for f, a in p['fotos']]
    itens += [('html', card_capa(x, AVISO), a) for x, a in p.get('mockups', [])]
    itens.append(('html', card_sache(p['saches'], p.get('impressao')), 'O sachê: ' + ', '.join(MED[s][0] + ' ' + MED[s][1] for s in p['saches'])))
    if p['tipo'] == 'personalizado' and p['saches'][0] != 'kraft-classico':
        itens.append(('html', card_cores(p['saches'][0]), 'Impressão em preto ou colorida, pelo mesmo preço'))
    if p.get('tema'):
        itens.append(('html', card_artes(slug), 'As artes para escolher'))
    tipo = p['tipo']
    itens.append(('html', card_passos(tipo), 'Como funciona: ' + ', '.join(a for a, b in PASSOS[tipo][1])))
    itens.append(('html', card_cafe(), 'Café especial 80+ pontos SCA, avaliado por Q-Grader, origem única do Sul de Minas'))
    itens.append(('html', card_preparo(), 'Como preparar o drip em 3 passos, sem cafeteira'))
    return itens


def quadrado(src, dst):
    """Foto real: recorte quadrado no tamanho dela (até 1600 px), com o perfil de cor do original e uma compressão leve."""
    im = Image.open(src); icc = im.info.get('icc_profile'); im = im.convert('RGB')
    w, h = im.size; s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    if s > 1600:
        im = im.resize((1600, 1600), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=92, method=6, **({'icc_profile': icc} if icc else {}))
    im.info['icc_profile'] = icc
    return im


async def gera(slugs):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={'width': 1100, 'height': 1100})
        for slug in slugs:
            out = IMG / 'produto' / slug
            shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
            meta = []
            for k, (tipo, x, alt) in enumerate(lista(slug), 1):
                dst = out / f'{k:02d}.webp'
                if tipo == 'foto':
                    im = quadrado(IMG / x, dst)
                else:
                    tmp = out / '_t.html'; tmp.write_text(x)
                    await pg.goto(tmp.as_uri(), wait_until='load')
                    await pg.evaluate('document.fonts.ready'); tmp.unlink()
                    png = out / '_t.png'
                    await pg.screenshot(path=str(png))
                    im = Image.open(png).convert('RGB'); png.unlink()
                    im.save(dst, 'WEBP', quality=86, method=6)
                p = im.copy(); p.thumbnail((240, 240)); icc = im.info.get('icc_profile')
                p.save(out / f'{k:02d}-p.webp', 'WEBP', quality=84, **({'icc_profile': icc} if icc else {}))
                if k == 1:  # capa leve para os cartões do catálogo e da inicial (a foto grande fica só na página)
                    c = im.copy(); c.thumbnail((700, 700)); icc = im.info.get('icc_profile')
                    c.save(out / '01-c.webp', 'WEBP', quality=88, method=6, **({'icc_profile': icc} if icc else {}))
                meta.append([f'{k:02d}', alt])
            (out / 'galeria.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))
            print('ok', slug, len(meta), 'imagens')
        await b.close()


if __name__ == '__main__':
    asyncio.run(gera(sys.argv[1:] or list(PRODUTOS)))
