#!/usr/bin/env python3
"""Imagens das páginas de tema (Casamento, Formatura, Café&Café) no padrão das imagens da Shopee (Visual London),
adaptadas ao site: sem "kit de 50", sem chat do pedido e sem "escolha um número"; o pedido mínimo é o do site.
Usa os geradores do projeto da Drip no drip-acervo (identidade/scripts/2026-12-04/anuncios-artes-prontas) e as fotos reais
de fotos/artes-prontas/<tema>/. Saída: assets/img/temas/<tema>/NN.webp (1100 px) e NN-p.webp (240 px), na ordem da galeria,
e a lista (arquivo, texto alternativo) em catalogo/adaptaveis.json (tema.galeria).
Uso: python3 artes/imagens_temas.py casamento formatura cafe-e-cafe   (drip-acervo clonado em /home/claude/drip-acervo)
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps

R = Path(__file__).resolve().parent.parent
AC = '/home/claude/drip-acervo/'
sys.path.insert(0, AC + 'identidade/scripts/2026-12-04/anuncios-artes-prontas')
import ap_imagens as AP
import ap_visual_london as VL

MIN = json.loads((R / 'catalogo/adaptaveis.json').read_text())['min']
SITE = {
    'casamento': dict(sup='DRIP COFFEE DE CASAMENTO', sub=f'5 artes  ·  com os nomes do casal  ·  a partir de {MIN} sachês',
                      tit='a arte do seu dia.', fotos=['casamento-pombinhos_branco-premium_caneca-vela_01.jpg', 'casamento-chuva-de-graos_kraft-premium_caneca-vela_01.jpg',
                       'casamento-ramo-de-cafeeiro_kraft-classico_caneca-vela_01.jpg', 'casamento-votos_branco-premium_caneca-vela_01.jpg',
                       'casamento-guirlanda-de-florada_kraft-premium_caneca-vela_01.jpg'], muda='Uma arte e um casal por pedido'),
    'formatura': dict(sup='DRIP COFFEE DE FORMATURA', sub=f'9 cursos  ·  com o nome do formando  ·  a partir de {MIN} sachês',
                      tit='a arte do seu curso.', fotos=['formatura-medicina_branco-premium_jarra-graos_01.jpg', 'formatura-direito_kraft-classico_jarra-graos_02.jpg',
                       'formatura-fisioterapia_kraft-premium_jarra-graos_01.jpg', 'formatura-pedagogia_branco-premium_jarra-graos_01.jpg',
                       'formatura-odontologia_kraft-premium_jarra-graos_01.jpg'], muda='Uma arte e um nome por pedido'),
    'cafe-e-cafe': dict(sup='DRIP COFFEE CAFÉ&CAFÉ', sub=f'12 artes prontas  ·  café especial  ·  a partir de {MIN} sachês',
                        tit='12 artes, um café.', fotos=['cafe-e-cafe-cafe-e-vida_branco-premium_pote-juta-rosado_03.jpg', 'cafe-e-cafe-ta-bao_kraft-premium_pote-juta-rosado_02.jpg',
                         'cafe-e-cafe-cafe-cafe-e-mais-cafe_kraft-classico_pote-juta-rosado_01.jpg', 'cafe-e-cafe-uai-so_branco-premium_pote-juta-rosado_01.jpg',
                         'cafe-e-cafe-formulario-mineiro_kraft-premium_pote-juta-rosado_01.jpg'], muda='Arte exatamente como na foto'),
}
NOME_TEMA = {'casamento': 'casamento', 'formatura': 'formatura', 'cafe-e-cafe': 'Café&Café'}


def para_quem(ops, cena):
    im, d, (x0, y0, x1, y1) = VL.tela(True)
    k, m = cena[2]
    s = VL.fit(VL.rec(k, m), h=(y1 - y0) * .78); VL.sombra(im, s, x1 - s.width, y0 + 120, 16, .33, 12)
    larg = x1 - x0 - s.width - 40
    VL.track(d, (x0, y0), 'PARA QUEM É', VL.F(VL.CORPO_B, 28), VL.TINTA, 6)
    y = VL.linhas(d, x0, y0 + 40, 'para\nquem é.', VL.NUM, 110, VL.TINTA, larg, 1.0) + 30
    for i, (a, b) in enumerate(VL.T['publico'], 1):
        d.line((x0, y, x0 + larg, y), fill=(200, 194, 186), width=2)
        d.text((x0, y + 18), f'{i:02d}', font=VL.F(VL.NUM, 40), fill=VL.SINAL)
        d.text((x0 + 70, y + 18), a.capitalize() if a.isupper() else a, font=VL.caber(d, a.capitalize(), VL.CORPO_B, 32, larg - 70), fill=VL.TINTA)
        d.text((x0 + 70, y + 62), b, font=VL.caber(d, b, VL.CORPO, 28, larg - 70), fill=VL.CINZA); y += 118
    return im


def cafe_ficha(ops, muda):
    im, d, (x0, y0, x1, y1) = VL.tela(True)
    VL.track(d, (x0, y0), 'O CAFÉ E A FICHA', VL.F(VL.CORPO_B, 28), VL.TINTA, 6)
    d.text((x0 - 14, y0 + 470), '80+', font=VL.F(VL.NUM, 430), fill=VL.TINTA, anchor='ls')
    d.text((x0 + 800, y0 + 250), 'pontos SCA,\navaliado por\nQ-Grader.', font=VL.F(VL.NUM, 68), fill=VL.TINTA, spacing=0)
    y = y0 + 530
    mats = {o[2] for o in ops}
    sache = 'Kraft natural, 10 x 12 cm' if mats == {'kc'} else ('Kraft ou branco, 10 x 12 ou 10 x 15 cm' if 'kc' in mats else 'Kraft ou branco premium, 10 x 15 cm')
    ficha = [('Origem única', 'Sul de Minas, Região Vulcânica.'), ('Produção artesanal', 'Dosado, selado e conferido um a um.'),
             ('Pedido', f'A partir de {MIN} sachês. {muda}.'), ('Sachê', sache), ('Café', '100% arábica, 10 g, moído para drip'),
             ('Torra', 'Média'), ('Validade', '6 meses')]
    rh = (y1 - y) / len(ficha)
    for a, b in ficha:
        d.line((x0, y, x1, y), fill=VL.TINTA if a == 'Pedido' else (200, 194, 186), width=2)
        d.text((x0, y + rh / 2), a, font=VL.F(VL.CORPO_B, 30), fill=VL.TINTA, anchor='lm')
        d.text((x0 + 340, y + rh / 2), b, font=VL.caber(d, b, VL.CORPO, 30, x1 - x0 - 340), fill=VL.CINZA, anchor='lm'); y += rh
    rv = Image.open(AC + 'logos/regiao-vulcanica/rv_logo_verde.png').convert('RGBA'); rv = rv.crop(rv.getbbox()); rv = VL.fit(rv, w=130)
    im.paste(rv, (x1 - rv.width, y0 + 120), rv)
    return im


def foto(nome):
    im = ImageOps.exif_transpose(Image.open(AC + f'fotos/artes-prontas/{VL.T["pasta"]}/{nome}')).convert('RGB')
    s = min(im.size); return im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2))


def gera(tema):
    S = SITE[tema]
    VL.T = AP.TEMAS[tema]; VL.OPS = VL.T['opcoes']; ops = VL.OPS
    VL.T['vl'] = dict(VL.T['vl'], capa_sup=S['sup'], capa_sub=S['sub'], capa_tit=S['tit'])
    nomes = {o[0]: o[1] for o in ops}
    pecas = [(foto(S['fotos'][0]), f'Drip de {NOME_TEMA[tema]}: foto real do sachê impresso')]
    pecas.append((VL.capa_shp(ops), f'As artes do drip de {NOME_TEMA[tema]}'))
    n = 1
    for m, tit in (('kc', 'KRAFT CLÁSSICO 10x12'), ('bp', 'BRANCO PREMIUM 10x15'), ('kp', 'KRAFT PREMIUM 10x15')):
        g = [o for o in ops if o[2] == m]
        if g:
            pecas.append((VL.opcoes_linha(g, n, True, 'AS ARTES  ·  ' + tit), f'Artes em {tit.split(" 10")[0].title()}: ' + ', '.join(o[1] for o in g)))
            n += len(g)
    pecas.append((VL.fotos_reais(ops, True, 'shp'), 'Fotos reais, sem retoque, dos sachês impressos'))
    for f in S['fotos'][1:]:
        k = f.split('_')[0][len(VL.T['pasta']) + 1:]
        pecas.append((foto(f), f'Foto real: {nomes.get(k, k)}, ' + f.split('_')[1].replace('-', ' ')))
    pecas.append((para_quem(ops, VL.T['cena_shp']), 'Para quem é'))
    pecas.append((VL.preparo(True), 'Como preparar o drip em 3 passos'))
    pecas.append((cafe_ficha(ops, S['muda']), 'O café e a ficha técnica'))
    out = R / f'assets/img/temas/{tema}'; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('*.webp'):
        f.unlink()
    gal = []
    for i, (im, alt) in enumerate(pecas, 1):
        im = im.convert('RGB')
        im.resize((1100, 1100), Image.LANCZOS).save(out / f'{i:02d}.webp', 'WEBP', quality=80, method=6)
        im.resize((240, 240), Image.LANCZOS).save(out / f'{i:02d}-p.webp', 'WEBP', quality=72, method=6)
        gal.append([f'{i:02d}', alt])
    cfg = json.loads((R / 'catalogo/adaptaveis.json').read_text())
    for t in cfg['temas']:
        if t['slug'] == tema:
            t['galeria'] = gal
    (R / 'catalogo/adaptaveis.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')
    print('ok', tema, len(gal), 'imagens')


if __name__ == '__main__':
    for t in sys.argv[1:]:
        gera(t)
