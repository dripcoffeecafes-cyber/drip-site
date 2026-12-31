#!/usr/bin/env python3
"""Recorte quadrado das fotos reais da galeria (Adriano, 06/12): o drip é o assunto e aparece inteiro.

Para cada foto: o original no drip-acervo e a caixa do sachê no original (frações x0, y0, x1, y1, medidas à mão).
O quadrado fica centrado no sachê, com o sachê ocupando cerca de 70% da altura (folga para o celular, que nas páginas
de tema mostra a foto inteira numa faixa mais baixa). Se o original não tem largura para isso, o quadrado usa a
largura toda; se nem assim o sachê cabe inteiro, as laterais são completadas com a borda da própria foto, desfocada.
Saída: assets/img/real/<nome>-q.webp (até 1600 px, com o perfil de cor do original). Depois: python3 artes/imagens_produto.py <slugs>.
Uso: python3 artes/recortar_fotos.py [nome ...]   (drip-acervo clonado em /home/claude/drip-acervo)
"""
import os
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter

R = Path(__file__).resolve().parent.parent
AC = Path(os.environ.get('DRIP_ACERVO', '/home/claude/drip-acervo')) / 'fotos'
CL, NAT, PIT, CAF, CAS, FOR = 'clientes', 'padronizados/DCL-PD-NAT26-PR', 'padronizados/DCL-PD-VIR01-BP', 'artes-prontas/cafe-e-cafe', 'artes-prontas/casamento', 'artes-prontas/formatura'
ALT = 0.70  # altura do sachê no quadrado
MAX = 0.82  # o sachê nunca passa disso: se a foto não tem largura, completa as laterais
LARG = 0.82  # largura máxima do sachê no quadrado

FOTOS = {
    # personalizados (clientes)
    'afonso-e-valentim': (CL + '/afonso-e-valentim/afonso-e-valentim_kraft-classico_visita-bebes_01.jpg', (.17, .263, .84, .727)),
    'floema': (CL + '/floema-arquitetura/floema-arquitetura_kraft-classico_coisas-boas_01.jpg', (.32, .385, .70, .65)),
    'binotto': (CL + '/binotto-zanette/binotto-zanette_kraft-classico_em-pe_01.jpg', (.21, .26, .71, .69)),
    'brastelha': (CL + '/brastelha/brastelha_kraft-classico_boa-conversa-em-pe_01.jpg', (.21, .21, .82, .65)),
    'carol-fardo': (CL + '/carol-fardo/carol-fardo_kraft-classico_xicara-ao-lado_01.jpg', (.52, .30, .88, .745)),
    'casa-yoni': (CL + '/casa-yoni/casa-yoni_kraft-classico_xicara-abaixo_01.jpg', (.30, .10, .74, .46)),
    'dkj': (CL + '/dayane-koop-janz/dayane-koop-janz_kraft-premium_em-pe_01.jpg', (.20, .24, .82, .77)),
    'clrd': (CL + '/clrd/clrd_kraft-premium_cafeina-por-favor-tronco_04.jpg', (.165, .19, .90, .73)),
    'matrikem': (CL + '/matrikem/matrikem_kraft-premium_em-pe_01.jpg', (.29, .27, .77, .73)),
    'carina-acioly': (CL + '/carina-acioly/carina-acioly_kraft-premium_xicara-abaixo_01.jpg', (.25, .105, .77, .455)),
    'nieto-branco': (CL + '/nieto/nieto_branco-premium_em-pe_01.jpg', (.176, .165, .862, .735)),
    'conceito': (CL + '/conceito-joias/conceito-joias_branco-premium_em-pe_01.jpg', (.185, .18, .856, .735)),
    # Pitágoras
    'pitagoras-frente': (PIT + '/pitagoras_branco-premium_frente_tronco_01.jpg', (.24, .175, .80, .67)),
    'pitagoras-verso': (PIT + '/pitagoras_branco-premium_verso_tronco_01.jpg', (.29, .165, .91, .67)),
    # Kit de Natal: uma foto por arte (Gratidão segue a foto antiga: o original não está no acervo).
    # Fora (06/12): natal_mesa_01 e natal_linha_01, com sachês cortados na borda da própria foto.
    'natal-noel': (NAT + '/natal_noel_01.jpg', (.12, .165, .90, .965)),
    'natal-arvore': (NAT + '/natal_arvore-drip-xicara_07.jpg', (.015, .46, .40, .74)),
    'natal-laco': (NAT + '/natal_laco_01.jpg', (.125, .17, .80, .93)),
    'natal-caneca': (NAT + '/natal_caneca-caneca-hohoho_01.jpg', (.47, .45, .94, .86)),
    # Café&Café (06/12: fotos com o sachê longe da borda; as de antes encostavam embaixo ou na lateral)
    'cafe-e-cafe-cafe-e-vida': (CAF + '/cafe-e-cafe-cafe-e-vida_branco-premium_pote-juta-rosado_01.jpg', (.47, .32, .94, .70)),
    'cafe-e-cafe-ta-bao': (CAF + '/cafe-e-cafe-ta-bao_kraft-premium_pote-juta-rosado_01.jpg', (.47, .435, .93, .82)),
    'cafe-e-cafe-cafe-cafe-e-mais-cafe': (CAF + '/cafe-e-cafe-cafe-cafe-e-mais-cafe_kraft-classico_pote-juta-rosado_02.jpg', (.50, .47, .97, .80)),
    'cafe-e-cafe-uai-so': (CAF + '/cafe-e-cafe-uai-so_branco-premium_pote-juta-rosado_01.jpg', (.44, .30, .96, .745)),
    'cafe-e-cafe-formulario-mineiro': (CAF + '/cafe-e-cafe-formulario-mineiro_kraft-premium_pote-juta-rosado_01.jpg', (.43, .37, .915, .82)),
    # Casamento
    'casamento-chuva-de-graos_kraft-premium': (CAS + '/casamento-chuva-de-graos_kraft-premium_caneca-vela_01.jpg', (.35, .29, .93, .965)),
    'casamento-votos_branco-premium': (CAS + '/casamento-votos_branco-premium_caneca-vela_01.jpg', (.38, .43, .83, .965)),
    'casamento-guirlanda-de-florada_branco-premium': (CAS + '/casamento-guirlanda-de-florada_branco-premium_caneca-vela_01.jpg', (.40, .405, .80, .965)),
    'casamento-pombinhos_kraft-premium': (CAS + '/casamento-pombinhos_kraft-premium_caneca-vela_01.jpg', (.39, .42, .85, .965)),
    'casamento-ramo-de-cafeeiro_kraft-classico': (CAS + '/casamento-ramo-de-cafeeiro_kraft-classico_caneca-vela_01.jpg', (.39, .455, .86, .96)),
    'casamento-chuva-de-graos_branco-premium': (CAS + '/casamento-chuva-de-graos_branco-premium_caneca-vela_01.jpg', (.405, .43, .85, .93)),
    # Formatura
    'formatura-medicina_branco-premium': (FOR + '/formatura-medicina_branco-premium_jarra-graos_01.jpg', (.14, .41, .58, .79)),
    'formatura-direito_kraft-classico': (FOR + '/formatura-direito_kraft-classico_marmore_01.jpg', (.065, .29, .845, .95)),
    'formatura-odontologia_kraft-premium': (FOR + '/formatura-odontologia_kraft-premium_jarra-graos_01.jpg', (.055, .19, .59, .82)),
    'formatura-pedagogia_branco-premium': (FOR + '/formatura-pedagogia_branco-premium_jarra-graos_01.jpg', (.13, .30, .575, .79)),
    'formatura-fisioterapia_kraft-premium': (FOR + '/formatura-fisioterapia_kraft-premium_marmore_01.jpg', (.13, .1975, .765, .90)),
    'formatura-administracao_kraft-classico': (FOR + '/formatura-administracao_kraft-classico_marmore_01.jpg', (.093, .197, .80, .833)),
}


# Páginas de ocasião (31/12): a cena inteira, com a caneca ou o copo ao lado do sachê. Quadrado na largura toda da foto;
# o número é onde ele começa na altura (fração). Saída: assets/img/real/<nome>-cena.webp, 1400 px.
CENAS = {
    'necta': (CL + '/necta-negocios/necta-negocios_kraft-classico_copo-vidro-marmore_01.jpg', .23),
    'drob': (CL + '/drob/drob_kraft-classico_copo-vidro-marmore_01.jpg', .23),
    'joy-eggs': (CL + '/joy-eggs/joy-eggs_kraft-classico_copo-vidro-marmore_01.jpg', .245),
    'casa-yoni': (CL + '/casa-yoni/casa-yoni_kraft-classico_copo-vidro-marmore_01.jpg', .262),
    'carol-fardo': (CL + '/carol-fardo/carol-fardo_kraft-classico_copo-vidro-marmore_01.jpg', .21),
    'guilherme-bispo': (CL + '/guilherme-bispo/guilherme-bispo_kraft-classico_copo-vidro-marmore_01.jpg', .21),
    'carina-acioly': (CL + '/carina-acioly/carina-acioly_kraft-premium_copo-vidro-marmore_03.jpg', .19),
    'isoinvest-evento': (CL + '/isoinvest-blooming/isoinvest-blooming_kraft-classico_alavancar-juntos-evento-mao_01.jpg', .10),
    'leque-mao': (CL + '/varios/varios_kraft_leque-mao-xicara_01.jpg', .42),
    'formatura-administracao': (FOR + '/formatura-administracao_kraft-classico_jarra-graos_01.jpg', .39),
    'formatura-enfermagem': (FOR + '/formatura-enfermagem_branco-premium_jarra-graos_01.jpg', .17),
    'formatura-veterinaria': (FOR + '/formatura-medicina-veterinaria_kraft-premium_jarra-graos_01.jpg', .28),
    'casamento-pombinhos': (CAS + '/casamento-pombinhos_kraft-premium_caneca-vela_01.jpg', .25),
}

LADO = 1600  # px do quadrado salvo (nunca amplia: se o recorte é menor, fica no tamanho do original)


def abre(arq):
    """Abre o original como veio da câmera. As fotos do iPhone vêm em Display P3: o perfil segue embutido no arquivo
    do site, e o navegador mostra a cor original (06/12). Sem conversão e sem tratamento de cor."""
    im = Image.open(arq)
    icc = im.info.get('icc_profile')
    return ImageOps.exif_transpose(im).convert('RGB'), icc


def recorta(nome):
    arq, (a, b, c, d) = FOTOS[nome]
    im, icc = abre(AC / arq)
    W, H = im.size
    x0, y0, x1, y1 = a * W, b * H, c * W, d * H
    bw, bh = x1 - x0, y1 - y0
    lado = max(bh / ALT, bw / LARG)
    lado = min(lado, min(W, H)) if max(bh, bw) / MAX <= min(W, H) else max(bh, bw) / MAX
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    def pos(cen, tam):  # dentro da foto quando dá
        p = cen - lado / 2
        return max(0, min(p, tam - lado)) if lado <= tam else (tam - lado) / 2
    L, T = pos(cx, W), pos(cy, H)
    L, T, S = round(L), round(T), round(lado)
    q = Image.new('RGB', (S, S))
    q.paste(im.crop((max(L, 0), max(T, 0), min(L + S, W), min(T + S, H))), (max(-L, 0), max(-T, 0)))
    # laterais que faltam: a faixa da borda da própria foto, espelhada e desfocada, escurecendo para a borda
    if L < 0 or L + S > W:
        y_a, y_b = max(T, 0), min(T + S, H)
        for larg, lado_esq in ((-L, True), (L + S - W, False)):
            if larg <= 0:
                continue
            fonte = im.crop((0, y_a, larg, y_b)) if lado_esq else im.crop((W - larg, y_a, W, y_b))
            faixa = ImageOps.mirror(fonte).filter(ImageFilter.GaussianBlur(max(6, larg // 10)))
            q.paste(faixa, (0 if lado_esq else S - larg, max(-T, 0)))
    if S > LADO:
        q = q.resize((LADO, LADO), Image.LANCZOS)
    out = R / 'assets/img/real' / (nome + '-q.webp')
    q.save(out, 'WEBP', quality=96, method=6, **({'icc_profile': icc} if icc else {}))
    sb, sl = bh / S, bw / S
    print(f'{nome}: quadrado {S}px, sachê {sb:.0%} da altura e {sl:.0%} da largura', '(laterais completadas)' if L < 0 or L + S > W else '')


def cena(nome):
    arq, topo = CENAS[nome]
    im, icc = abre(AC / arq)
    W, H = im.size
    y = min(round(topo * H), H - W)
    q = im.crop((0, y, W, y + W)).resize((min(W, 1400),) * 2, Image.LANCZOS)
    q.save(R / 'assets/img/real' / (nome + '-cena.webp'), 'WEBP', quality=86, method=6, **({'icc_profile': icc} if icc else {}))
    print(f'{nome}: cena {q.width}px')


if __name__ == '__main__':
    for n in (sys.argv[1:] or [*FOTOS, *(c + '-cena' for c in CENAS)]):
        cena(n[:-5]) if n.endswith('-cena') else recorta(n)
