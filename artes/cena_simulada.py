#!/usr/bin/env python3
"""Arte pronta ainda sem foto, mostrada numa cena real: tira a impressão do sachê de uma foto do acervo e aplica a arte nova,
mantendo a luz, as dobras e a sombra do papel. É simulação: a legenda e o alt da página dizem isso, nunca "foto real".
A arte sai do mockup oficial (assets/img/sua-marca/<nome>.webp dividido pela base lisa).
Uso: DRIP_ACERVO=<pasta do drip-acervo> python3 artes/cena_simulada.py [nome ...]   Saída: assets/img/cena/<nome>.webp (quadrada)
Chegou a foto real da arte: usar artes/recortar_fotos.py e trocar na página.
"""
import os, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps

R = Path(__file__).resolve().parent.parent
AC = Path(os.environ.get('DRIP_ACERVO', '/home/claude/drip-acervo')) / 'fotos'
W, H = 934, 1400
# foto, cantos do sachê (sup. esq., sup. dir., inf. dir., inf. esq.) em px do original, recorte quadrado (x, y, lado)
CENAS = {
    'branco-premium': ('artes-prontas/casamento/casamento-chuva-de-graos_branco-premium_caneca-vela_01.jpg',
                       ((1240, 1739), (2550, 1731), (2578, 3804), (1198, 3767)), (0, 1008, 3024)),
    'kraft-premium': ('clientes/carina-acioly/carina-acioly_kraft-premium_copo-vidro-marmore_03.jpg',
                      ((961, 1182), (2045, 1148), (2016, 2733), (994, 2724)), (0, 800, 2268)),
    'kraft-classico': ('clientes/casa-yoni/casa-yoni_kraft-classico_copo-vidro-marmore_01.jpg',
                       ((982, 1722), (2048, 1742), (1998, 2999), (976, 2966)), (0, 1056, 2268)),
}
ARTES = {'maternidade-concha-berco': 'branco-premium', 'maternidade-aviao-de-papel': 'branco-premium', 'maternidade-safari': 'kraft-premium',
         'maternidade-ursinho-com-bule': 'kraft-classico',
         'aniversario-xicara-de-porcelana': 'branco-premium', 'aniversario-boas-conversas': 'branco-premium',
         'aniversario-lado-b': 'kraft-premium', 'aniversario-decada-nova': 'kraft-premium',
         'aniversario-infantil-jardim-encantado': 'branco-premium', 'aniversario-infantil-grande-premio': 'kraft-premium'}


def arte(nome, sache):
    m = np.asarray(Image.open(R / f'assets/img/sua-marca/{nome}.webp').convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    b = np.asarray(Image.open(R / f'assets/img/adaptaveis/bases/{sache}.webp').convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    a = np.clip(m / np.maximum(b, 1), 0, 1)
    a[a.min(2) > .95] = 1
    i = round(.04 * W)
    f = np.ones_like(a); f[i:H - i, i:W - i] = a[i:H - i, i:W - i]
    return f


def liso(s, kraft, corte=.80):
    """Sachê sem a impressão: preenche a tinta com o tom do papel em volta e devolve o grão do papel."""
    g = s.min(2)
    ref = cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(g, (0, 0), 3), np.ones((61, 61))), (0, 0), 25)
    if kraft:
        tinta = cv2.GaussianBlur(g, (0, 0), 1.5) < ref * corte
    else:
        tinta = (cv2.GaussianBlur(g, (0, 0), 1.5) < ref * .86) | (cv2.GaussianBlur(s.max(2) - g, (0, 0), 1.5) > 16)
    miolo = np.zeros_like(tinta); miolo[int(.03 * H):int(.955 * H), int(.04 * W):int(.98 * W)] = True
    tinta = cv2.dilate((tinta & miolo).astype(np.uint8), np.ones((13, 13))).astype(bool)
    ok = (~tinta).astype(np.float32)
    out, cheio = np.zeros_like(s), np.zeros((H, W), np.float32)
    for sg in (6, 14, 30, 60, 120):  # do detalhe para o geral, onde ainda falta papel limpo por perto
        p = cv2.GaussianBlur(ok, (0, 0), sg)
        v = cv2.GaussianBlur(s * ok[..., None], (0, 0), sg) / np.maximum(p, 1e-4)[..., None]
        k = np.clip((p - .12) / .25, 0, 1) * (1 - cheio)
        out += v * k[..., None]; cheio += k
    out += v * (1 - cheio)[..., None]
    out = np.where(tinta[..., None], cv2.GaussianBlur(out, (0, 0), 5), out)
    grao = (s - cv2.GaussianBlur(s, (0, 0), 2.5)) * ok[..., None]
    # grão só do meio do sachê: perto da borda há solda e serrilha, que não podem ser copiadas para dentro
    dentro = np.zeros((H, W), bool); dentro[int(.12 * H):int(.86 * H), int(.13 * W):int(.85 * W)] = True
    dentro &= np.abs(grao).max(2) < (22 if kraft else 5)
    desl = np.zeros_like(grao); falta = np.ones((H, W), bool)
    for dy, dx in ((90, 0), (-90, 40), (170, -60), (-170, 90), (260, 130), (-300, -130), (400, 60), (-420, 0), (60, 200), (-60, -210), (560, -40), (-560, 80)):
        lim = np.roll((ok > .5) & dentro, (dy, dx), (0, 1))
        usa = falta & lim; desl[usa] = np.roll(grao, (dy, dx), (0, 1))[usa]; falta &= ~lim
    m = cv2.GaussianBlur(tinta.astype(np.float32), (0, 0), 2)[..., None]
    return s * (1 - m) + (out + desl) * m


def gera(nome):
    sache = ARTES[nome]
    arq, cantos, (x, y, lado) = CENAS[sache]
    orig = Image.open(AC / arq); icc = orig.info.get('icc_profile')
    f = np.asarray(ImageOps.exif_transpose(orig).convert('RGB')).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32(cantos), np.float32([(0, 0), (W, 0), (W, H), (0, H)]))
    s = cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_AREA)
    novo = liso(s, sache.startswith('kraft'), .5 if sache == 'kraft-classico' else .80) * (.04 + .96 * arte(nome, sache))
    volta = cv2.warpPerspective(novo, np.linalg.inv(M), (f.shape[1], f.shape[0]), flags=cv2.INTER_CUBIC)
    m = np.zeros((H, W), np.float32); m[int(.02 * H):int(.965 * H), int(.03 * W):int(.99 * W)] = 1
    m = cv2.warpPerspective(cv2.GaussianBlur(m, (0, 0), 6), np.linalg.inv(M), (f.shape[1], f.shape[0]))[..., None]
    f = f * (1 - m) + volta * m
    q = Image.fromarray(f[y:y + lado, x:x + lado].clip(0, 255).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS)
    out = R / 'assets/img/cena'; out.mkdir(exist_ok=True)
    q.save(out / f'{nome}.webp', 'WEBP', quality=86, method=6, **({'icc_profile': icc} if icc else {}))


if __name__ == '__main__':
    for n in (sys.argv[1:] or ARTES):
        gera(n); print(n)
