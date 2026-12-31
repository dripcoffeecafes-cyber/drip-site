#!/usr/bin/env python3
"""Importa as artes adaptáveis finais do acervo (projeto da Drip) para o site.

Entrada: o SVG final de produção (drip-acervo, identidade/scripts/<data>/<tema>/final/), com
<g id="Ilustracao"> e <g id="Texto_personalizavel">. Saída, em assets/img/adaptaveis/<tema>/:
  <modelo>.webp  ilustração (fundo transparente, até 720 px de largura), quando é imagem;
  <modelo>.svg   modelo da prévia: papel do sachê + ilustração + textos com data-t (campos)
Os papéis de cada texto vêm de catalogo/adaptaveis.json (modelos[].textos), na ordem dos
<text> do arquivo: n1, n2, i1, i2, data, e_n2 (\"e \" + segundo nome), fixo, ou par:[a,b,c]
(nome & nome montado em três textos; vira uma linha centralizada com tspans).
Uso: python3 artes/importar_adaptavel.py <pasta final do acervo> <tema> [modelo ...]
"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
FONTES = {  # nome PostScript do acervo -> família, peso e estilo do Google Fonts
    'PinyonScript-Regular': ("'Pinyon Script',cursive", 400, 'normal'),
    'GreatVibes-Regular': ("'Great Vibes',cursive", 400, 'normal'),
    'Allura-Regular': ("Allura,cursive", 400, 'normal'),
    'CormorantGaramond-Italic': ("'Cormorant Garamond',serif", 400, 'italic'),
    'CormorantGaramond-SemiBold': ("'Cormorant Garamond',serif", 600, 'normal'),
    'CormorantGaramond-Regular': ("'Cormorant Garamond',serif", 400, 'normal'),
    'CormorantSC-Medium': ("'Cormorant SC',serif", 500, 'normal'),
    'Lora-Medium': ("Lora,serif", 500, 'normal'),
    'Lora-Italic': ("Lora,serif", 400, 'italic'),
    'Lora-Regular': ("Lora,serif", 400, 'normal'),
}
PAPEL_ANTIGO = {  # não usado desde 03/12 (prévia sobre foto real)
    'kraft-classico': '<linearGradient id="pp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cba57c"/><stop offset="1" stop-color="#b98f63"/></linearGradient>',
    'kraft-premium': '<linearGradient id="pp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c39a6e"/><stop offset="1" stop-color="#ad8357"/></linearGradient>',
    'branco-premium': '<linearGradient id="pp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f1efea"/></linearGradient>',
}


def fonte(el):
    ps = re.search(r"font-family=\"'([^']+)'\"", el).group(1)
    fam, w, st = FONTES[ps]
    return f'font-family="{fam}" font-weight="{w}" font-style="{st}"'


def attr(el, a):
    m = re.search(rf' {a}="([^"]*)"', el)
    return m.group(1) if m else None


def importa(pasta, tema, so=()):
    cfg = json.loads((R / 'catalogo/adaptaveis.json').read_text())
    t = next(x for x in cfg['temas'] if x['slug'] == tema)
    out = R / f'assets/img/adaptaveis/{tema}'
    out.mkdir(parents=True, exist_ok=True)
    for m in t['modelos']:
        if so and m['slug'] not in so:
            continue
        s = (Path(pasta) / (m['arquivo'] + '.svg')).read_text()
        W, H = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
        ilu = re.search(r'<g id="Ilustracao"(.*?)</g><g id="Texto_personalizavel">', s, re.S).group(0)
        ilu = ilu[:-len('<g id="Texto_personalizavel">')]
        b64 = re.search(r'href="data:image/png;base64,([^"]+)"', ilu)
        if b64:
            im = Image.open(io.BytesIO(base64.b64decode(b64.group(1))))
            if im.width > 720:
                im = im.resize((720, round(720 * im.height / im.width)), Image.LANCZOS)
            im.save(out / f"{m['slug']}.webp", 'WEBP', quality=76, method=6)
            ilu = ilu.replace(b64.group(0), f'href="{{IMG}}{m["slug"]}.webp"')
        ilu = ilu.replace('id="Ilustracao"', 'class="ilu"')
        textos = re.findall(r'<text [^>]*>.*?</text>', re.search(r'<g id="Texto_personalizavel">(.*)</g>', s, re.S).group(1))
        papeis = m['textos']
        novos, i = [], 0
        for p in papeis:
            if isinstance(p, dict) and 'par' in p:  # nome & nome
                a, e, b = textos[i:i + 3]; i += 3
                fa, fe = fonte(a), fonte(e)
                ta, te = float(attr(a, 'font-size')), float(attr(e, 'font-size'))
                gap = round(ta * 0.22, 2)
                novos.append(f'<text data-t="par" data-w="{p["par"]}" x="{p["x"]}" y="{attr(a, "y")}" text-anchor="middle" fill="{attr(a, "fill")}" font-size="{ta}">'
                             f'<tspan data-t="n1" {fa}>Ana</tspan><tspan dx="{gap}" {fe} font-size="{round(te / ta, 3)}em">&amp;</tspan><tspan dx="{gap}" data-t="n2" {fa}>José</tspan></text>')
                continue
            el = textos[i]; i += 1
            papel = p if isinstance(p, str) else p['t']
            w = '' if isinstance(p, str) else f' data-w="{p["w"]}"'
            el = re.sub(r"font-family=\"'[^']+'\"", fonte(el), el)
            if papel != 'fixo':
                el = el.replace('<text ', f'<text data-t="{papel}"{w} ', 1)
            if papel == 'data':
                el = el.replace('<text ', '<text data-fmt="pontos" ', 1)
            novos.append(el)
        assert i == len(textos), (m['slug'], i, len(textos))
        # sem papel: a prévia põe a arte em multiplicação sobre a foto real do sachê liso (assets/img/adaptaveis/bases/)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {H:g}" preserveAspectRatio="none">'
               f'{ilu}{"".join(novos)}</svg>')
        (out / f"{m['slug']}.svg").write_text(svg)
        print('ok', m['slug'], len(svg) // 1024, 'KB', '+webp' if b64 else '')


if __name__ == '__main__':
    importa(sys.argv[1], sys.argv[2], sys.argv[3:])
