# Arquivo de produtos para o catálogo da Meta (Instagram, Facebook e WhatsApp): meta-produtos.xml, na raiz do site.
# A Meta busca o arquivo em horário programado; mudou aqui, muda no catálogo. Roda sozinho no fim de gerar_catalogo.py,
# gerar_paginas_modelo.py e gerar_paginas_adaptavel.py; para rodar só ele: python3 artes/gerar_feed_meta.py
#  - produtos: catalogo/modelos.json (publicado=false fica fora);
#  - preço: o total do pedido mínimo, o mesmo que a página mostra ao abrir. Personalizados: constante M do index.html;
#    artes prontas e kit: artes_prontas.faixas, no sachê da primeira arte da página;
#  - id: o mesmo content_ids que o Pixel manda na página do produto (não trocar);
#  - foto: JPG em assets/img/meta/ (a Meta pede JPG ou PNG; o site usa WebP), do sachê que tem aquele preço.
# Também grava google-produtos.xml, para o Google Merchant Center: só a Drip, sem os kits (Adriano, 28/12/2026) e sem
# o que está em FORA_GOOGLE. O clube não entra: o Google só aceita assinatura de produto físico nos Estados Unidos.
import json, os, re
from xml.sax.saxutils import escape
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://driplabel.bloomingclub.com.br/'
UTM = '?utm_source=meta&utm_medium=catalogo'
UTM_GOOGLE = '?utm_source=google&utm_medium=shopping'
# pitagoras: a arte traz palavrão (mesmo com @), que o Google restringe no Shopping (answer/6149990)
FORA_GOOGLE = {'pitagoras'}
# Feito sob encomenda (com a marca ou o texto do cliente): troca só por defeito, como em /trocas-e-devolucoes/. O rótulo
# escolhe a política de mesmo nome no Merchant Center; sem rótulo vale a padrão (arte pronta, 7 dias).
DEVOLUCAO_SOB_ENCOMENDA = 'sob_encomenda'
# Capa da página é de outro sachê, de outro preço: aqui vai a foto do sachê do preço mostrado
FOTO = {'cafe-e-cafe': '03', 'casamento': '05'}
# Foto só do catálogo, fora da galeria da página: o arquivo já fica pronto em assets/img/meta/. Trocou a foto, troque o
# nome: endereço novo faz o Google e a Meta buscarem a imagem de novo.
FOTO_PROPRIA = {'formatura': 'formatura-administracao.jpg'}

def ler(*p):
    return open(os.path.join(RAIZ, *p), encoding='utf-8').read()

def brl(v):
    return ('R$ %.2f' % v).replace('.', ',')

def produtos():
    C = json.loads(ler('catalogo', 'modelos.json'))
    temas = {t['slug']: t for t in json.loads(ler('catalogo', 'adaptaveis.json'))['temas']}
    AP, SACHE = C['artes_prontas'], {s['id']: s['nome'] for s in C['saches']}
    M = {n: json.loads(f) for n, f in re.findall(r"n:'([^']+)',f:(\[\[.*?\]\])", ler('index.html'))}
    for i in sorted((i for i in C['itens'] if i.get('publicado', True)), key=lambda i: i.get('ordem', 999)):
        slug, tema = i['slug'], temas.get(i['slug'])
        pagina = ler(i['url'], 'index.html')
        if i['linha'] == 'sua-marca':
            minimo, un = M[i['nome']][0]
            nome = 'Drip Coffee %s com a sua marca' % i['nome']
            texto = re.search(r'"description": "([^"]+)"', pagina).group(1)
            sache = SACHE[i['sache']]
        else:
            sid = tema['modelos'][0]['sache'] if tema else i['sache']
            minimo = i['kit']['saches'] if i.get('kit') else AP['min_sache']
            un = AP['faixas'][sid][0][1]
            nome = 'Drip Coffee ' + re.sub(r'^Drip ', '', i['nome'])
            texto = tema['resumo'] if tema else i['pagina']['resumo']
            sache = 'Kraft e Branco Premium 10 × 15' if i.get('kit') else SACHE[sid]
        quanto = 'Kit com' if i.get('kit') else 'Preço do pedido mínimo:'
        texto += ' %s %d sachês %s cm, a %s cada.' % (quanto, minimo, sache, brl(un))
        if tema and any(AP['faixas'][s][0][1] != un for m in tema['modelos'] for s in (m.get('saches') or [m['sache']])):
            texto += ' Nos sachês premium, 10 × 15 cm, o valor muda.' if sid == 'kraft-classico' else ' No Kraft Clássico, 10 × 12 cm, o valor muda.'
        yield dict(id=re.search(r'data-produto="([^"]+)"', pagina).group(1), slug=slug, titulo='%s, %d sachês' % (nome, minimo),
                   texto=texto, preco=round(minimo * un, 2), url=SITE + i['url'], kit=bool(i.get('kit')),
                   linha='Com a sua marca' if i['linha'] == 'sua-marca' else 'Artes prontas',
                   sob_encomenda=i['linha'] == 'sua-marca' or bool(tema and tema['campos']))

def foto(slug):
    if slug in FOTO_PROPRIA:
        return SITE + 'assets/img/meta/' + FOTO_PROPRIA[slug]
    destino = os.path.join('assets', 'img', 'meta', slug + '.jpg')
    im = Image.open(os.path.join(RAIZ, 'assets', 'img', 'produto', slug, FOTO.get(slug, '01') + '.webp')).convert('RGB')
    os.makedirs(os.path.join(RAIZ, 'assets', 'img', 'meta'), exist_ok=True)
    im.thumbnail((1200, 1200), Image.LANCZOS)
    im.save(os.path.join(RAIZ, destino), quality=88)
    return SITE + destino.replace(os.sep, '/')

def gravar(arquivo, itens):
    corpo = '\n'.join('<item>\n' + '\n'.join('<g:%s>%s</g:%s>' % (k, escape(v), k) for k, v in campos) + '\n</item>' for campos in itens)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss xmlns:g="http://base.google.com/ns/1.0" version="2.0">\n<channel>\n'
           '<title>Drip Coffee Label</title>\n<link>%s</link>\n<description>Drip coffee personalizado e artes prontas</description>\n%s\n</channel>\n</rss>\n') % (SITE, corpo)
    open(os.path.join(RAIZ, arquivo), 'w', encoding='utf-8').write(xml)

def main():
    meta, google = [], []
    for p in produtos():
        img = foto(p['slug'])
        def campos(utm, estoque):
            return [('id', p['id']), ('title', p['titulo']), ('description', p['texto']), ('availability', estoque), ('condition', 'new'),
                    ('price', '%.2f BRL' % p['preco']), ('link', p['url'] + utm), ('image_link', img), ('brand', 'Drip Coffee Label'),
                    ('google_product_category', 'Food, Beverages & Tobacco > Beverages > Coffee'), ('product_type', p['linha']), ('custom_label_0', 'Drip')]
        meta.append(campos(UTM, 'in stock'))
        if not p['kit'] and p['slug'] not in FORA_GOOGLE:
            # sem código de barras: o produto é feito por nós
            devolucao = [('return_policy_label', DEVOLUCAO_SOB_ENCOMENDA)] if p['sob_encomenda'] else []
            google.append(campos(UTM_GOOGLE, 'in_stock') + [('identifier_exists', 'no')] + devolucao)
    gravar('meta-produtos.xml', meta)
    gravar('google-produtos.xml', google)
    print('catálogo da Meta: %d produtos; Google: %d' % (len(meta), len(google)))

if __name__ == '__main__':
    main()
