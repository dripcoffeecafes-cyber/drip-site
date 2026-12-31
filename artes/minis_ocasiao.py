#!/usr/bin/env python3
"""Sachês das artes prontas nas páginas de ocasião (a fileira "Escolha a arte"), maiores que as miniaturas do produto.
Origem: assets/img/sua-marca/ (artes importadas do PDF) ou o recorte oficial do drip-acervo. Saída: assets/img/ocasiao/<tema>/<slug>.webp.
Arte nova no adaptaveis.json: rode de novo e depois artes/gerar_paginas_ocasiao.py.
Uso: DRIP_ACERVO=<pasta do drip-acervo> python3 artes/minis_ocasiao.py
"""
import json, os
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent
AC = Path(os.environ.get('DRIP_ACERVO', '/home/claude/drip-acervo')) / 'fotos/artes-prontas'
for t in json.loads((R / 'catalogo/adaptaveis.json').read_text())['temas']:
    if t.get('tipo') == 'pronta':
        continue
    out = R / 'assets/img/ocasiao' / t['slug']; out.mkdir(parents=True, exist_ok=True)
    for m in t['modelos']:
        sa = (m.get('saches') or [m['sache']])[0]
        a = R / f"assets/img/sua-marca/{t['slug']}-{m['slug']}.webp"
        if not a.exists():
            a = AC / t['slug'] / f"{t['slug']}-{m['slug']}_{sa}_frente_recorte.png"
        im = Image.open(a).convert('RGBA'); im = im.crop(im.getbbox())
        im.thumbnail((400, 540), Image.LANCZOS)
        im.save(out / (m['slug'] + '.webp'), 'WEBP', quality=82, method=6)
        print(t['slug'], m['slug'], im.size)
