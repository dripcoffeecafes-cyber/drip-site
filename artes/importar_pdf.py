#!/usr/bin/env python3
"""Importa para a prévia do site as artes prontas a partir do PDF final de produção (31/12/2026: Aniversário Infantil,
Maternidade, Aniversário e o Microlote do Formando). O PDF é o da pasta do tema em Drive > Drips Art Claude > Arte Padronizada,
com os textos do cliente vivos (não em curvas), do tamanho do sachê (100 x 120 ou 100 x 150 mm) e fundo transparente.

Para cada modelo de catalogo/adaptaveis.json com "vivos":
  - as linhas listadas em "vivos" saem da imagem e viram texto da prévia; posição, corpo e cor são lidos do PDF;
  - o resto da arte vira <modelo>.webp (fundo transparente); <modelo>.svg junta os dois;
  - as miniaturas e o mockup (sachê liso oficial + arte de exemplo) saem do mesmo PDF.
vivos = {"linha como está no PDF, sem espaços": {tpl, w, anc, x, y, tam, ls, arco, mat, partes}}: tpl com as marcas de
gerar_paginas_adaptavel.py; w = largura máxima em mm (o texto encolhe para caber); anc = start | middle | end (padrão middle);
o resto só quando for diferente do PDF. Várias linhas do PDF que viram um texto só: "junta": quantas linhas seguintes saem.
Texto do cliente que no PDF está desenhado na imagem (número no carro do Grande Prêmio): "novos": [{tpl, ps, tam, cor, w, mat,
limpa: [cx, cy, rx, ry] em mm}]; a elipse "limpa" recebe a cor clara de dentro dela e o texto, centrado na origem de mat, entra por cima.
Modelo com "so_mockup": true (arte importada por outro caminho): só miniatura e mockup.
Uso: python3 artes/importar_pdf.py <pasta dos PDF> <tema> [modelo ...]   (precisa de pymupdf, pillow, numpy)
"""
import json, re, sys
from html import escape
from pathlib import Path
import numpy as np
import pymupdf
from PIL import Image

R = Path(__file__).resolve().parent.parent
FONTES = {  # nome PostScript (como sai no PDF, cortado em 24 letras) -> família, consulta do Google Fonts, atributos
    'MrDafoe-Regular': ('Mr Dafoe', '', 400, 0), 'Lora-Medium': ('Lora', 'wght@500', 500, 0), 'Lora-Italic': ('Lora', 'ital@1', 400, 1),
    'Lora-Regular': ('Lora', '', 400, 0), 'Lora-SemiBold': ('Lora', 'wght@600', 600, 0), 'Lora-BoldItalic': ('Lora', 'ital,wght@1,700', 700, 1),
    'Nunito-ExtraBold': ('Nunito', 'wght@800', 800, 0), 'Nunito-Bold': ('Nunito', 'wght@700', 700, 0), 'Nunito-Black': ('Nunito', 'wght@900', 900, 0),
    'DancingScript-Bold': ('Dancing Script', 'wght@700', 700, 0), 'AlexBrush-Regular': ('Alex Brush', '', 400, 0),
    'PlayfairDisplay-Italic': ('Playfair Display', 'ital@1', 400, 1), 'PlayfairDisplay-BlackIta': ('Playfair Display', 'ital,wght@1,900', 900, 1),
    'PlayfairDisplay-BoldItal': ('Playfair Display', 'ital,wght@1,700', 700, 1), 'PlayfairDisplay-Regular': ('Playfair Display', '', 400, 0),
    'LeckerliOne-Regular': ('Leckerli One', '', 400, 0), 'PixelifySans-Bold': ('Pixelify Sans', 'wght@700', 700, 0),
    'PixelifySans-Medium': ('Pixelify Sans', 'wght@500', 500, 0), 'PressStart2P-Regular': ('Press Start 2P', '', 400, 0),
    'Pacifico-Regular': ('Pacifico', '', 400, 0), 'Fredoka-SemiBold': ('Fredoka', 'wght@600', 600, 0), 'Fredoka-Medium': ('Fredoka', 'wght@500', 500, 0),
    'Fredoka-Bold': ('Fredoka', 'wght@700', 700, 0), 'CormorantGaramond-SemiBo': ('Cormorant Garamond', 'wght@600', 600, 0),
    'CormorantGaramond-SemiBoldItalic': ('Cormorant Garamond', 'ital,wght@1,600', 600, 1),
    'GreatVibes-Regular': ('Great Vibes', '', 400, 0), 'Sora-Bold': ('Sora', 'wght@700', 700, 0), 'Sora-SemiBold': ('Sora', 'wght@600', 600, 0),
    'Baloo2-ExtraBold': ('Baloo 2', 'wght@800', 800, 0), 'Baloo2-SemiBold': ('Baloo 2', 'wght@600', 600, 0),
    'BarlowCondensed-Bold': ('Barlow Condensed', 'wght@700', 700, 0), 'BarlowCondensed-SemiBold': ('Barlow Condensed', 'wght@600', 600, 0),
    'Bangers-Regular': ('Bangers', '', 400, 0), 'NotoSans-CondensedBold': ('Noto Sans', 'wdth,wght@75,700', 700, 0),
    'LobsterTwo-BoldItalic': ('Lobster Two', 'ital,wght@1,700', 700, 1), 'LobsterTwo-Italic': ('Lobster Two', 'ital@1', 400, 1),
    'Lato-Heavy': ('Lato', 'wght@900', 900, 0),  # o Google não tem a Heavy; a Black é a mais próxima
    'Cabin-Bold': ('Cabin', 'wght@700', 700, 0), 'Rye-Regular': ('Rye', '', 400, 0), 'RacingSansOne-Regular': ('Racing Sans One', '', 400, 0),
    'SpaceMono-Bold': ('Space Mono', 'wght@700', 700, 0), 'Archivo-ExtraBoldItalic': ('Archivo', 'ital,wght@1,800', 800, 1),
    'AlegreyaSans-Bold': ('Alegreya Sans', 'wght@700', 700, 0), 'AlegreyaSans-Medium': ('Alegreya Sans', 'wght@500', 500, 0),
    'Quicksand-SemiBold': ('Quicksand', 'wght@600', 600, 0),
}


def faixa(s):
    """Tira fina no meio das letras: a redação do PDF apaga a letra inteira que ela toca e não pega a linha de cima nem a de baixo."""
    x0, _, x1, _ = s['bbox']; y = s['origin'][1] - s['size'] * .25
    if s['size'] < 20 and x1 - x0 > 3 * s['size'] and abs(s.get('giro', 0)) > .01:  # linha inclinada: a tira acompanha
        y += s['giro'] * (x1 - x0) / 2
    return pymupdf.Rect(x0, y - s['size'] * .04, x1, y + s['size'] * .04)


def linhas(pg, k):
    """Linhas de texto do PDF: (chave sem espaços, fonte, corpo, cor, x0, x1, y, retângulos)."""
    out = []
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            ss = [s for s in l['spans']]
            if not ''.join(s['text'] for s in ss).strip():
                continue
            for x in ss:
                x['giro'] = l['dir'][1]
            s0 = ss[0]
            out.append({'chave': re.sub(r'\s', '', ''.join(s['text'] for s in ss)), 'ps': s0['font'], 'tam': s0['size'] * k, 'cor': '#%06x' % s0['color'],
                        'x0': min(s['bbox'][0] for s in ss) * k, 'x1': max(s['bbox'][2] for s in ss) * k, 'y': s0['origin'][1] * k,
                        'rets': [faixa(s) for s in ss]})
    # a mesma linha pode vir em pedaços (letras espaçadas, texto em arco): junta o que está na mesma altura e fonte
    junto = []
    for l in out:
        a = junto[-1] if junto else None
        if a and a['ps'] == l['ps'] and abs(a['tam'] - l['tam']) < .01 and (abs(a['y'] - l['y']) < .01 or (len(l['chave']) == 1 and len(a['chave']) < 10)):
            a['chave'] += l['chave']; a['x1'] = max(a['x1'], l['x1']); a['rets'] += l['rets']
        else:
            junto.append(l)
    return junto


def imagem(pg, larg):
    z = larg / pg.rect.width
    px = pg.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True)
    a = np.frombuffer(px.samples, np.uint8).reshape(px.height, px.width, 4).astype(np.float32)
    al = a[..., 3:4]
    a[..., :3] = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 255).clip(0, 255)  # o MuPDF entrega a cor já multiplicada
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def sobre_base(pdf, sache, altura=1400):
    """Mockup: a arte do PDF multiplicada sobre o sachê liso oficial, 4 mm para dentro da borda (como o recorte_ap.py do acervo)."""
    base = Image.open(R / f'assets/img/adaptaveis/bases/{sache}.webp').convert('RGBA')
    base = base.resize((round(base.width * altura / base.height), altura), Image.LANCZOS)
    ins = round(4 * base.width / 100)
    tw, th = base.width - 2 * ins, base.height - 2 * ins
    art = np.asarray(imagem(pymupdf.open(pdf)[0], tw * 2).resize((tw, th), Image.LANCZOS)).astype(np.float32) / 255
    b = np.asarray(base).astype(np.float32) / 255
    reg, al = b[ins:ins + th, ins:ins + tw, :3], art[..., 3:4]
    b[ins:ins + th, ins:ins + tw, :3] = reg * (1 - al + al * art[..., :3])
    return Image.fromarray((b * 255).clip(0, 255).astype(np.uint8), 'RGBA')


def limpa(im, cx, cy, rx, ry):
    """Apaga o desenho dentro da elipse (mm), usando a cor clara que já existe lá dentro."""
    a = np.asarray(im).copy(); z = im.width / 100
    yy, xx = np.mgrid[:im.height, :im.width]
    d = ((xx / z - cx) / rx) ** 2 + ((yy / z - cy) / ry) ** 2 <= 1
    px = a[d].astype(int); luz = px[:, :3].sum(1) + 765 - px[:, 3] * 3  # transparente conta como claro
    a[d] = np.median(px[luz >= np.percentile(luz, 60)], axis=0)
    return Image.fromarray(a, 'RGBA')


def importa(pasta, tema, so=()):
    cfg_p = R / 'catalogo/adaptaveis.json'
    cfg = json.loads(cfg_p.read_text())
    t = next(x for x in cfg['temas'] if x['slug'] == tema)
    out = R / f'assets/img/adaptaveis/{tema}'
    (out / 'mini').mkdir(parents=True, exist_ok=True)
    (R / 'assets/img/sua-marca').mkdir(exist_ok=True)
    for m in t['modelos']:
        if not (m.get('vivos') or m.get('so_mockup')) or (so and m['slug'] not in so):
            continue
        pdf = Path(pasta) / (m['arquivo'] + '.pdf')
        mk = sobre_base(pdf, m['sache'])
        mk.save(R / f'assets/img/sua-marca/{tema}-{m["slug"]}.webp', 'WEBP', quality=86, method=6)
        mi = mk.copy(); mi.thumbnail((240, 240), Image.LANCZOS)
        mi.save(out / f'mini/{m["slug"]}_{m["sache"]}.webp', 'WEBP', quality=86, method=6)
        if m.get('so_mockup'):
            print('ok', m['slug'], 'só mockup'); continue
        doc = pymupdf.open(pdf); pg = doc[0]; k = 100 / pg.rect.width; H = round(pg.rect.height * k)
        ls = linhas(pg, k); textos, defs, qs = [], '', {}
        faltam = set(m['vivos'])
        i = 0
        while i < len(ls):
            l = ls[i]; i += 1
            v = m['vivos'].get(l['chave'])
            if v is None:
                continue
            faltam.discard(l['chave'])
            rets = list(l['rets'])
            for _ in range(v.get('junta', 0)):
                rets += ls[i]['rets']; i += 1
            for r in rets:
                pg.add_redact_annot(r, fill=False)
            fam, q, peso, it = FONTES[v.get('ps', l['ps'])]
            qs.setdefault(fam, set()).add(q)
            anc = v.get('anc', 'middle')
            x = v.get('x', {'start': l['x0'], 'middle': (l['x0'] + l['x1']) / 2, 'end': l['x1']}[anc])
            attrs = f'font-family="\'{fam}\'" font-weight="{peso}"' + (' font-style="italic"' if it else '') + (' font-stretch="75%"' if q.startswith('wdth') else '')
            attrs += f' font-size="{v.get("tam", round(l["tam"], 2))}" fill="{l["cor"]}"'
            if v.get('ls'):
                attrs += f' letter-spacing="{v["ls"]}"'
            if v.get('w'):
                attrs += f' data-w="{v["w"]}"'
            if v.get('arco'):
                idp = f'arco-{m["slug"]}'
                defs += f'<defs><path id="{idp}" d="{v["arco"]}"/></defs>'
                textos.append(f'<text {attrs}><textPath href="#{idp}" startOffset="50%" text-anchor="middle" data-tpl="{escape(v["tpl"])}"></textPath></text>')
                continue
            pos = f'transform="{v["mat"]}" x="{v.get("x", 0)}" y="{v.get("y", 0)}"' if v.get('mat') else f'x="{x:.2f}" y="{v.get("y", round(l["y"], 2))}"'
            if v.get('partes'):  # pedaços de tamanhos diferentes na mesma linha: [[tpl, corpo em em, dy em mm], ...]
                textos.append(f'<text {pos} text-anchor="{anc}" {attrs}>' + ''.join(
                    f'<tspan data-tpl="{escape(a)}" font-size="{b}em" dy="{c}"></tspan>' for a, b, c in v['partes']) + '</text>')
            else:
                textos.append(f'<text {pos} text-anchor="{anc}" {attrs} data-tpl="{escape(v["tpl"])}"></text>')
        for v in m.get('novos', []):  # centrado na vertical em em, para encolher sem sair do centro
            fam, q, peso, _ = FONTES[v['ps']]; qs.setdefault(fam, set()).add(q)
            textos.append(f'<text transform="{v["mat"]}" x="0" y="0" text-anchor="middle" font-family="\'{fam}\'" font-weight="{peso}" font-size="{v["tam"]}" '
                          f'fill="{v["cor"]}" data-w="{v["w"]}"><tspan data-tpl="{escape(v["tpl"])}" dy="0.35em"></tspan></text>')
        assert not faltam, (m['slug'], 'linhas que não estão no PDF', faltam, [l['chave'] for l in ls])
        pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
        im = imagem(pg, 1800)
        for v in m.get('novos', []):
            im = limpa(im, *v['limpa'])
        im.resize((900, 9 * H), Image.LANCZOS).save(out / f'{m["slug"]}.webp', 'WEBP', quality=82, method=6)
        (out / f'{m["slug"]}.svg').write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 {H}" preserveAspectRatio="none">'
            f'<image href="{{IMG}}{m["slug"]}.webp" x="0" y="0" width="100" height="{H}"/>{defs}{"".join(textos)}</svg>')
        # um pedido por família e variação: vale para as fontes com e sem itálico
        fams = []
        for fam, q in sorted(qs.items()):
            eixos = [('0' if 'ital' not in x else '1', (re.search(r'(\d{3})$', x) or [0, '400'])[1]) for x in q]
            nome = 'family=' + fam.replace(' ', '+')
            if any(x.startswith('wdth') for x in q):
                fams.append(nome + ':wdth,wght@75,700')
            elif any(a == '1' for a, _ in eixos):
                fams.append(nome + ':ital,wght@' + ';'.join(f'{a},{b}' for a, b in sorted(eixos)))
            else:
                fams.append(nome + (':wght@' + ';'.join(sorted(b for _, b in eixos)) if q != {''} else ''))
        m['fontes'] = 'https://fonts.googleapis.com/css2?' + '&'.join(fams) + '&display=swap'
        print('ok', m['slug'], len(textos), 'vivos')
    cfg_p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    importa(sys.argv[1], sys.argv[2], sys.argv[3:])
