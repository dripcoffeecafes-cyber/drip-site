#!/usr/bin/env python3
"""Importa artes adaptáveis feitas em vetor com texto vivo (ex.: Formatura, Visual London) para a prévia do site.

Entrada: os SVG gerados pelo projeto da Drip (ex.: drip-acervo identidade/scripts/2026-12-01/formatura/visual-london/artes.py,
saída em mm com texto vivo e o nome e a data de exemplo). Para cada modelo de catalogo/adaptaveis.json com "vivo": true:
  - textos que mudam com o cliente (nome, data, ano, tratamento feminino/masculino) ficam vivos, com data-tpl;
  - o resto da arte vira uma imagem (.webp, fundo transparente), desenhada com as mesmas fontes do acervo.
Marcas do modelo (data-tpl): {N} nome, {D} data dd.mm.aaaa, {A} ano, {A1} {A2} {A3} anos anteriores,
{PROC} número do processo (Direito), {G:fem|masc} palavra no feminino ou masculino. data-w limita a largura (mm);
data-apos="<id>" posiciona o cursor logo depois do texto (Sistemas de Informação).
Uso: python3 artes/importar_vivo.py <pasta dos SVG> <tema>   (precisa de rsvg-convert e das fontes do drip_tools.py)
"""
import json, re, subprocess, sys, tempfile, copy
from pathlib import Path
from lxml import etree
from PIL import Image

R = Path(__file__).resolve().parent.parent
NS = 'http://www.w3.org/2000/svg'
XL = 'http://www.w3.org/1999/xlink'
# troca feminino/masculino (amostra -> marca); a ordem importa ("Dra. " antes de "Dr. ")
GEN = [('Dra. ', '{G:Dra.|Dr.} '), ('Dr. ', '{G:Dra.|Dr.} '), ('Médica', '{G:Médica|Médico}'), ('FORMADA', '{G:FORMADA|FORMADO}'),
       ('obrigada', '{G:obrigada|obrigado}'), ('da professora', '{G:da professora|do professor}'), ('VETERINÁRIA', '{G:VETERINÁRIA|VETERINÁRIO}'),
       ('Cirurgião-dentista', '{G:Cirurgiã-dentista|Cirurgião-dentista}')]
PESO = {'Thin': 100, 'ExtraLight': 200, 'Light': 300, 'Regular': 400, 'Medium': 500, 'SemiBold': 600, 'Bold': 700, 'ExtraBold': 800, 'Black': 900}
FAM = {'IBMPlexMono': 'IBM Plex Mono', 'JetBrainsMono': 'JetBrains Mono', 'DMSans': 'DM Sans', 'DMSerifDisplay': 'DM Serif Display',
       'PlaywriteBR': 'Playwrite BR', 'CourierPrime': 'Courier Prime', 'LibreCaslonText': 'Libre Caslon Text', 'GochiHand': 'Gochi Hand',
       'AtkinsonHyperlegible': 'Atkinson Hyperlegible', 'BricolageGrotesque': 'Bricolage Grotesque', 'SpaceMono': 'Space Mono'}


def fonte_web(ps):
    fam, est = ps.split('-', 1)
    it = est.endswith('Italic')
    est = est[:-6] if it else est
    return FAM.get(fam, re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', fam)), PESO.get(est or 'Regular', 400), it


def marca(s, amostra):
    nome, data = amostra['nome'], amostra['data']
    a = int(data[-4:]); d = data.replace('.', '')
    s0 = s
    s = s.replace(f'Proc. nº {d[:7]}-{d[7]}0.{data[-4:]}.8.21.0001', '{PROC}')
    s = s.replace(data, '{D}').replace(nome, '{N}')
    if re.fullmatch(r'\d{4}', s.strip()) and a - 3 <= int(s.strip()) < a:
        s = '{A%d}' % (a - int(s.strip()))
    s = s.replace(str(a), '{A}')
    for f, m in GEN:
        if '{G:' + f.strip() in s or '|' + f.strip() + '}' in s:
            continue
        s = s.replace(f, m)
    return s if s != s0 else None


def importa(pasta, tema):
    cfg = json.loads((R / 'catalogo/adaptaveis.json').read_text())
    t = next(x for x in cfg['temas'] if x['slug'] == tema)
    out = R / f'assets/img/adaptaveis/{tema}'
    out.mkdir(parents=True, exist_ok=True)
    for m in t['modelos']:
        if not m.get('vivo'):  # veio do PDF (artes/importar_pdf.py)
            continue
        src = Path(pasta) / (m['arquivo'] + '.svg')
        raiz = etree.parse(str(src)).getroot()
        W, H = map(float, raiz.get('viewBox').split()[2:])
        vivos, fontes = [], set()
        for el in raiz.iter(f'{{{NS}}}text'):
            alvo = el.find(f'{{{NS}}}textPath')
            alvo = alvo if alvo is not None else el
            tpl = marca(alvo.text or '', m['amostra'])
            if tpl is None:
                continue
            alvo.set('data-tpl', tpl)
            ps = re.match(r"'([^']+)'", el.get('font-family')).group(1)
            fam, peso, it = fonte_web(ps)
            fontes.add((fam, peso, it))
            el.set('font-family', f"'{fam}'"); el.set('font-weight', str(peso)); el.set('font-style', 'italic' if it else 'normal')
            if '{N}' in tpl:
                x = float(el.get('x', 0)); anc = el.get('text-anchor', 'start')
                w = m.get('larg', {}).get(el.get('id') or '', 92 - x if anc == 'start' else (x - 8 if anc == 'end' else 2 * min(x - 8, 92 - x)))
                el.set('data-w', f'{w:g}')
            vivos.append(el)
        # cursor que acompanha o nome (Sistemas): retângulo logo depois do texto do nome
        if m.get('cursor'):
            for r in raiz.iter(f'{{{NS}}}rect'):
                if r.get('height') == m['cursor']['h'] and r.getparent().get('id') == 'Texto_personalizavel':
                    r.set('data-apos', m['cursor']['apos']); vivos.append(r)
        ids_ref = {re.sub('^#', '', (tp.get('href') or tp.get(f'{{{XL}}}href') or '')) for v in vivos for tp in v.iter(f'{{{NS}}}textPath')}

        # 1) imagem sem os vivos
        rast = copy.deepcopy(raiz)
        for el in list(rast.iter()):
            if el.get('data-tpl') is not None or el.get('data-apos') is not None:
                p = el if el.tag != f'{{{NS}}}textPath' else el.getparent()
                if p.getparent() is not None:
                    p.getparent().remove(p)
        larg_px = 900
        with tempfile.NamedTemporaryFile(suffix='.svg') as f, tempfile.NamedTemporaryFile(suffix='.png') as g:
            f.write(etree.tostring(rast)); f.flush()
            subprocess.run(['rsvg-convert', '-w', str(larg_px), '-o', g.name, f.name], check=True)
            Image.open(g.name).save(out / f"{m['slug']}.webp", 'WEBP', quality=82, method=6)

        # 2) modelo da prévia: imagem + só os vivos (com os grupos e transformações em volta)
        manter = set()
        for v in vivos:
            for a in v.iterancestors():
                manter.add(a)
            for d in v.iter():
                manter.add(d)
        for el in raiz.iter():
            if el.get('id') in ids_ref:
                manter.add(el)
        for el in list(raiz.iter()):
            if el is raiz or el in manter or not isinstance(el.tag, str):
                continue
            if el.getparent() is not None and el.getparent() in manter or el.getparent() is raiz:
                el.getparent().remove(el)
        corpo = ''.join(etree.tostring(c, encoding='unicode') for c in raiz)
        corpo = re.sub(r' xmlns(:xlink)?="[^"]+"', '', corpo)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W:g} {H:g}" preserveAspectRatio="none">'
               f'<image href="{{IMG}}{m["slug"]}.webp" x="0" y="0" width="{W:g}" height="{H:g}"/>{corpo}</svg>')
        (out / f"{m['slug']}.svg").write_text(svg)
        fam = {}
        for fm, p, it in fontes:
            fam.setdefault(fm, set()).add((1 if it else 0, p))
        m['fontes'] = 'https://fonts.googleapis.com/css2?' + '&'.join(
            'family=' + fm.replace(' ', '+') + ':ital,wght@' + ';'.join(f'{i},{p}' for i, p in sorted(v)) for fm, v in sorted(fam.items())) + '&display=swap'
        print('ok', m['slug'], len(vivos), 'vivos', len(svg) // 1024, 'KB')
    (R / 'catalogo/adaptaveis.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    importa(sys.argv[1], sys.argv[2])
