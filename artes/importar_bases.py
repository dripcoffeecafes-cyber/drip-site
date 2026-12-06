#!/usr/bin/env python3
"""Traz para o site a base oficial dos sachês e tudo o que é feito sobre ela (Adriano, 06/12: a base oficial é o padrão em tudo).

Fonte: drip-acervo (fotos/CATALOGO.md diz o que é vigente):
- bases lisas oficiais de 04/12: fotos/bases-lisas/<sachê>/<sachê>_liso_*_recorte.png
- mockups padrão "sua marca": fotos/sua-marca-aqui/sua-marca_<sachê>_v*.png e _colorido.png
- artes prontas sobre a base oficial (recorte_ap.py do acervo): fotos/artes-prontas/<tema>/<tema>-<arte>_<sachê>_frente_recorte.png
  e fotos/padronizados/<código>/

Saída no site:
- assets/img/adaptaveis/bases/<sachê>.webp (prévia da adaptável e cartão O sachê)
- assets/img/p-<linha>-cut.webp, -pb-cut, -cor-cut (cartões dos modelos, ocasiões, cartão Preto ou colorido)
- assets/img/adaptaveis/<tema>/<arte>.webp (foto da arte pronta no tema "pronta") e mini/<arte>_<sachê>.webp (miniaturas da escolha)
- assets/img/sua-marca/<sachê>[-colorido].webp e pitagoras frente/verso, usados nas capas (artes/imagens_produto.py)

Rodar: python3 artes/importar_bases.py /caminho/do/drip-acervo
Depois: python3 artes/imagens_produto.py e os geradores das páginas.
"""
import json, sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
A = Path(sys.argv[1] if len(sys.argv) > 1 else '../drip-acervo') / 'fotos'
IMG = R / 'assets/img'

BASES = {'kraft-classico': 'bases-lisas/kraft-classico/kraft-classico_liso_brastelha-limpo_recorte.png',
         'kraft-premium': 'bases-lisas/kraft-premium/kraft-premium_liso_frente-mesa-preta_recorte.png',
         'branco-premium': 'bases-lisas/branco-premium/branco-premium_liso_frente-mesa-preta_recorte.png'}
SUA = {'kraft-classico': 'sua-marca_kraft-classico_v3.png', 'kraft-premium': 'sua-marca_kraft-premium_v6.png',
       'branco-premium': 'sua-marca_branco-premium_v4.png',
       'kraft-premium-colorido': 'sua-marca_kraft-premium_colorido.png', 'branco-premium-colorido': 'sua-marca_branco-premium_colorido.png'}
# nomes antigos dos cartões (p-*-cut): o arquivo muda, o nome fica
CUT = {'p-kraft-cut': 'kraft-classico', 'p-kraft-premium-cut': 'kraft-premium', 'p-kraft-premium-pb-cut': 'kraft-premium',
       'p-kraft-premium-cor-cut': 'kraft-premium-colorido', 'p-branco-cut': 'branco-premium', 'p-branco-pb-cut': 'branco-premium',
       'p-branco-cor-cut': 'branco-premium-colorido'}


def salva(src, dst, altura):
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    im = im.resize((round(w * altura / h), altura), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, 'WEBP', quality=86, method=6)
    return im.size


for s, f in BASES.items():
    print('base', s, salva(A / f, IMG / f'adaptaveis/bases/{s}.webp', 1000))
for k, f in SUA.items():
    salva(A / 'sua-marca-aqui' / f, IMG / f'sua-marca/{k}.webp', 1400)
for k, s in CUT.items():
    print('cartão', k, salva(A / 'sua-marca-aqui' / SUA[s], IMG / f'{k}.webp', 624))
salva(A / 'padronizados/DCL-PD-VIR01-BP/pitagoras_branco-premium_frente_recorte.png', IMG / 'sua-marca/pitagoras-frente.webp', 1400)
salva(A / 'padronizados/DCL-PD-VIR01-BP/pitagoras_branco-premium_verso_recorte.png', IMG / 'sua-marca/pitagoras-verso.webp', 1400)

# artes dos temas: miniaturas (todos) e foto da arte (tema "pronta"), sobre a base oficial
CFG_P = R / 'catalogo/adaptaveis.json'
CFG = json.loads(CFG_P.read_text())
for t in CFG['temas']:
    tema = t['slug']
    for m in t['modelos']:
        for s in (m.get('saches') or [m['sache']]):
            src = A / f'artes-prontas/{tema}/{tema}-{m["slug"]}_{s}_frente_recorte.png'
            if not src.exists():
                print('falta', src.name); continue
            salva(src, IMG / f'adaptaveis/{tema}/mini/{m["slug"]}_{s}.webp', 240)
            if t.get('tipo') == 'pronta' and m.get('img') and s == m['sache']:
                m['w'], m['h'] = salva(src, IMG / f'adaptaveis/{tema}/{m["img"]}', 840 if s != 'kraft-classico' else 697)
CFG_P.write_text(json.dumps(CFG, ensure_ascii=False, indent=2) + '\n')
print('ok')
