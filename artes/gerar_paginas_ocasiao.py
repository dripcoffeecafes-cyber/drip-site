# Gera as páginas por ocasião (empresas, casamentos, formaturas, maternidade, aniversarios, eventos, consultorios-e-escritorios, fim-de-ano)
# a partir do index.html: estilos, Pixel, cabeçalho e rodapé saem de lá. Rode depois de mudar o index:
#   python3 artes/gerar_paginas_ocasiao.py
# A página de ocasião responde a quem pesquisa (ideias, quantidade, prazo) e leva à de produto em /modelos/, que vende.
# 'temas': fileiras "Escolha a arte" com as artes prontas do catalogo/adaptaveis.json (imagens de artes/minis_ocasiao.py).
# 'so_arte': página feita só de arte pronta (20 sachês, 2 dias úteis); o personalizado aparece como alternativa.
# Fotos: (arquivo, legenda, alt). Pasta cena/ é simulação (artes/cena_simulada.py): a legenda sempre diz "Simulação".
import json, os, re
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()
AD = {t['slug']: t for t in json.load(open(os.path.join(RAIZ, 'catalogo', 'adaptaveis.json'), encoding='utf-8'))['temas']}
B = 'https://driplabel.bloomingclub.com.br/'


def entre(a, b):
    i = H.index(a); return H[i:H.index(b, i) + len(b)]


estilo = entre('<style>', '</style>')
pixel = entre('<!-- Meta Pixel -->', '</noscript>')
fontes = '\n'.join(l for l in H[:H.index('<style>')].splitlines() if 'fonts.g' in l)
topo = entre('<div class="aviso">', '</div>') + '\n' + entre('<header>', '</header>')
rodape = entre('<footer>', '</footer>')
zap = entre('<a class="zap-fixo', '</a>')


def rel(x):
    x = re.sub(r'(src|href)="assets/', r'\1="../assets/', x)
    x = re.sub(r'href="#([a-z]+)"', r'href="../#\1"', x)
    x = re.sub(r'href="(modelos|empresas|casamentos|formaturas|maternidade|aniversarios|eventos|fim-de-ano|consultorios-e-escritorios|sobre|contato|trocas-e-devolucoes|privacidade|condicoes-de-compra)/', r'href="../\1/', x)
    return x.replace('class="logo" href="#"', 'class="logo" href="../"')


topo, rodape, zap = rel(topo), rel(rodape), rel(zap)

MODELOS = [('kraft-classico', 'Kraft Clássico', '10 × 12 cm · impressão em preto', 'p-kraft-cut.webp?v=7', 'R$ 4,90'),
           ('kraft-premium', 'Kraft Premium', '10 × 15 cm · preto ou colorido', 'p-kraft-premium-cor-cut.webp?v=7', 'R$ 5,90'),
           ('branco-premium', 'Branco Premium', '10 × 15 cm · preto ou colorido', 'p-branco-cor-cut.webp?v=7', 'R$ 5,90')]

COMUM = [
    ('Qual é o pedido mínimo?', '50 sachês. Acima disso, a quantidade que você quiser, de 10 em 10, e o preço por sachê cai a cada 50 sachês até 300, e de novo em 400 e 500.'),
    ('Vocês criam a arte?', 'Sim, sem custo, inclusive para quem não tem logo. Mandamos a prova digital com 2 ajustes incluídos e só produzimos depois da sua aprovação.'),
    ('Qual é o prazo?', 'Produzimos em 5 dias úteis depois da aprovação da arte. Depois vem o prazo da transportadora, calculado pelo CEP no carrinho.'),
]

P = {
 'empresas': dict(
   nome='Empresas', titulo='Brinde corporativo de café com a sua marca | Drip Coffee Label',
   desc='Drip coffee personalizado como brinde corporativo: para clientes, equipe, onboarding e endomarketing. Café especial 80+ SCA, a partir de 50 sachês.',
   olho='Brinde corporativo', h1='O brinde que a sua equipe e os seus clientes usam de verdade.',
   intro='Drip coffee com a logo da empresa impressa direto no sachê e café especial de origem única dentro. Para presentear clientes, receber quem chega e marcar presença na rotina, sem ir para a gaveta.',
   foto='real/necta-cena.webp', alt='Drip personalizado da Necta Negócios ao lado do drip montado no copo de vidro',
   usos=[('Clientes e parceiros', 'Vai junto da proposta, da entrega ou da visita e fica na mesa de quem recebe.'),
         ('Onboarding e boas-vindas', 'Um café com a marca no primeiro dia, no kit de boas-vindas ou na mesa do novo colaborador.'),
         ('Endomarketing', 'Datas internas, metas batidas, SIPAT, aniversário da empresa.'),
         ('Recepção e reuniões', 'O café da sala de espera e das reuniões, já com a sua marca.')],
   modelo='Para a maioria das empresas, o Kraft Clássico resolve. Se a logo tem cor ou você quer mais espaço para a arte, vá de Kraft Premium.',
   fotos=[('real/drob-cena.webp', 'DROB', 'Drip personalizado da DROB ao lado do drip no copo'),
          ('real/nieto-branco-q.webp', 'Nieto', 'Drip Branco Premium personalizado da Nieto'),
          ('real/matrikem-q.webp', 'MatriKem', 'Drip Kraft Premium personalizado da MatriKem'),
          ('real/joy-eggs-cena.webp', 'Joy Eggs', 'Drip personalizado da Joy Eggs ao lado do drip no copo')],
   faq=[('Dá para ter uma arte por setor ou filial?', 'Sim, com um pedido para cada setor ou filial. Cada pedido leva uma arte só, a partir de 50 sachês.'),
        ('A impressão pode ser colorida?', 'Nos modelos Premium (Kraft e Branco), sim, pelo mesmo preço, para logo ou texto, sem foto nem fundo cheio. O Kraft Clássico é impresso em preto.'),
        ('Que arquivo da logo eu mando?', 'De preferência em vetor: AI, EPS, SVG ou PDF vetorial. PNG ou JPG também servem, com pelo menos 1.000 pixels no lado maior. Você envia pelo WhatsApp depois da compra. Não tem logo? Criamos a arte sem custo.')]),
 'casamentos': dict(
   nome='Casamentos', titulo='Lembrancinha de casamento: drip coffee personalizado | Drip Coffee Label',
   desc='Lembrancinha de casamento em drip coffee com o nome do casal: café especial 80+ SCA para o café da manhã seguinte. Arte sem custo, a partir de 50 sachês.',
   h2usos='Quando entregar', olho='Lembrancinha de casamento', h1='O café da manhã seguinte, com o nome de vocês.',
   intro='Drip coffee com o nome do casal, a data ou uma frase impressos no sachê e café especial dentro. Uma lembrancinha útil, bonita na mesa e que o convidado usa no dia seguinte.',
   foto='real/casamento-pombinhos-cena.webp', alt='Drip de casamento com os nomes do casal ao lado do drip montado na caneca',
   usos=[('Lembrancinha dos convidados', 'Na mesa, na saída da festa ou no kit do hotel.'),
         ('Café da manhã pós-festa', 'Para o dia seguinte começar com um café especial e a lembrança de vocês.'),
         ('Padrinhos e madrinhas', 'Junto do convite ou do kit de padrinhos, com uma frase só para eles.'),
         ('Chá de casa nova e bodas', 'Também para chá de panela, noivado, bodas e aniversário de casamento.')],
   temas=[('casamento', 'Artes com o nome de vocês', 'Escolha a arte, escreva os nomes e a data e veja o sachê pronto na tela. A partir de 20 sachês, enviado em 2 dias úteis.', 'pombinhos')],
   modelo='Para casamentos, indicamos o Branco Premium: o branco dá contraste ao nome do casal e aceita impressão colorida pelo mesmo preço.',
   fotos=[('real/casamento-votos_branco-premium-q.webp', 'Votos', 'Lembrancinha de casamento: drip Votos em sachê branco'),
          ('real/casamento-guirlanda-de-florada_branco-premium-q.webp', 'Guirlanda de Florada', 'Lembrancinha de casamento: drip Guirlanda de Florada em sachê branco'),
          ('real/casamento-ramo-de-cafeeiro_kraft-classico-q.webp', 'Ramo de Cafeeiro', 'Lembrancinha de casamento: drip Ramo de Cafeeiro em kraft'),
          ('real/casamento-chuva-de-graos_branco-premium-q.webp', 'Chuva de Grãos', 'Lembrancinha de casamento: drip Chuva de Grãos em sachê branco')],
   faq=[('Qual a diferença entre a arte pronta e a personalizada?', 'Na arte pronta, você escolhe um dos nossos desenhos, escreve os nomes e a data na página e já vê o resultado: a partir de 20 sachês, com produção em 2 dias úteis depois do pagamento. Na personalizada, criamos a arte com o monograma ou a ideia de vocês: a partir de 50 sachês, com produção em 5 dias úteis depois da aprovação.'),
        ('O que vai impresso no sachê?', 'O nome do casal, a data, uma frase ou um monograma. Criamos a arte sem custo, com prova digital e 2 ajustes incluídos.'),
        ('Qual modelo vocês indicam para casamento?', 'O Branco Premium, de 10 × 15 cm: tem mais área para a arte e aceita impressão em preto ou colorida pelo mesmo preço.'),
        ('Com quanto tempo de antecedência devo pedir?', 'O ideal é pedir com folga: a arte é validada em até 48 horas e a produção leva 5 dias úteis depois da aprovação, mais o frete. Com a data do casamento, fale com a gente pelo WhatsApp.'),
        ('Dá para ter fundo colorido ou foto do casal?', 'Não. A impressão é sobre o próprio sachê: nome, data, frase ou desenho, sem foto nem fundo cheio.')]),
 'formaturas': dict(
   nome='Formaturas', so_arte=True, titulo='Lembrancinhas de formatura: ideias, quantidade e prazo | Drip Coffee Label',
   desc='O que dar de lembrancinha de formatura, quantas pedir e com que antecedência. Drip coffee com o nome do formando e a arte do curso, a partir de 20 sachês.',
   olho='Lembrancinha de formatura', h1='Anos de café até o diploma. Este é para agradecer.',
   intro='Um café especial com o nome do formando e a arte do curso, para a turma, os professores e a família. Leve, útil e ninguém esquece na mesa do baile.',
   foto='real/formatura-administracao-cena.webp', alt='Drip de formatura em Administração ao lado do drip montado na caneca de vidro, com grãos de café',
   h2usos='Para quem dar',
   usos=[('Convidados do baile', 'Na mesa ou na saída, uma lembrança que se usa no dia seguinte.'),
         ('Professores e paraninfos', 'Um agradecimento com o nome de quem se formou e a data da colação.'),
         ('Família', 'Para os pais, avós e tios que acompanharam cada semestre.'),
         ('Primeiros pacientes e clientes', 'Para receber quem chega no consultório ou no escritório novo.')],
   temas=[('formatura', 'Escolha a arte do curso', 'Nove cursos e uma arte que serve a qualquer um. Toque na sua, escreva o nome e a data e veja o sachê pronto na tela.', 'administracao')],
   propria='Quer a logo da turma, da comissão ou uma arte só sua? Criamos sem custo, a partir de 50 sachês.',
   fotos=[('real/formatura-enfermagem-cena.webp', 'Enfermagem', 'Lembrancinha de formatura em Enfermagem: drip em sachê branco'), ('real/formatura-veterinaria-cena.webp', 'Medicina Veterinária', 'Lembrancinha de formatura em Medicina Veterinária: drip em kraft premium'),
          ('real/formatura-odontologia_kraft-premium-q.webp', 'Odontologia', 'Lembrancinha de formatura em Odontologia: drip em kraft premium'), ('real/carol-fardo-cena.webp', 'Arte criada para a formanda', 'Drip personalizado de formatura em Medicina com monograma')],
   faq=[('Quantas lembrancinhas de formatura pedir?', 'Some os convidados do baile, os professores e quem mais vai receber, e peça uns 10% a mais para imprevistos. Se preferir uma por família, conte os convites, não as pessoas. O pedido começa em 20 sachês e sobe de 10 em 10.'),
        ('E se o meu curso não estiver na lista?', 'Use a arte Microlote do Formando: além do nome e da data, você escreve o seu curso. Para uma arte exclusiva, veja os modelos personalizados, a partir de 50 sachês.'),
        ('Dá para fazer para a turma toda?', 'Dá. Cada pedido leva um nome. Para um sachê único da turma, com a logo ou o nome dela, o caminho é o personalizado, a partir de 50 sachês.')]),
 'maternidade': dict(
   nome='Maternidade', so_arte=True, titulo='Lembrancinhas de maternidade: ideias, quantidade e quando pedir | Drip Coffee Label',
   desc='Quantas lembrancinhas de maternidade pedir, quando encomendar e o que escrever. Drip coffee com o nome do bebê e café especial, a partir de 20 sachês.',
   olho='Lembrancinha de maternidade', h1='Um café para quem veio conhecer o bebê.',
   intro='Drip coffee com o nome do bebê e a data de nascimento. A visita leva para casa um café especial, e a lembrança não vai para a gaveta.',
   foto='cena/maternidade-concha-berco.webp', alt='Simulação da arte Concha Berço, com o nome do bebê, ao lado do drip montado na caneca',
   h2usos='Para quem dar',
   usos=[('Visitas na maternidade e em casa', 'Fica na bandeja da entrada e cada visita leva o seu.'),
         ('Equipe médica e enfermeiras', 'Um agradecimento para quem cuidou de vocês, e um café para o plantão.'),
         ('Avós, padrinhos e madrinhas', 'Para guardar a data e brindar a chegada.'),
         ('Chá de bebê e batizado', 'As mesmas artes servem para os encontros antes e depois do nascimento.')],
   temas=[('maternidade', 'Escolha a arte', 'Toque na que combina com o quarto do bebê, escreva o nome e a data e veja o sachê pronto na tela.', 'concha-berco')],
   propria='Quer uma mensagem de vocês ou uma arte para gêmeos? Criamos sem custo, a partir de 50 sachês.',
   fotos=[('cena/maternidade-aviao-de-papel.webp', 'Avião de Papel · Simulação', 'Simulação da lembrancinha de maternidade Avião de Papel em sachê branco'), ('cena/maternidade-safari.webp', 'Safári · Simulação', 'Simulação da lembrancinha de maternidade Safári em kraft premium'),
          ('cena/maternidade-ursinho-com-bule.webp', 'Ursinho com Bule · Simulação', 'Simulação da lembrancinha de maternidade Ursinho com Bule em kraft clássico'), ('real/afonso-e-valentim-q.webp', 'Arte criada para os gêmeos', 'Drip personalizado de nascimento dos gêmeos Afonso e Valentim')],
   faq=[('Quantas lembrancinhas de maternidade pedir?', 'Conte as visitas que vocês esperam no hospital e em casa, a equipe médica e a família próxima, e some uns 10% para imprevistos. O pedido começa em 20 sachês e sobe de 10 em 10.'),
        ('Quando pedir, se a data de nascimento vai no sachê?', 'Com o parto marcado, dá para pedir antes, lembrando que a data impressa não muda depois. Sem data certa, peça logo depois do nascimento: produzimos em 2 dias úteis depois do pagamento, mais o prazo da transportadora, e os sachês recebem as visitas em casa.'),
        ('Dá para fazer para chá revelação?', 'Dá, com arte personalizada: os dois nomes, a frase e as cores que vocês quiserem, a partir de 50 sachês. A arte é criada sem custo.')]),
 'aniversarios': dict(
   nome='Aniversários', so_arte=True, titulo='Lembrancinhas de aniversário para adultos e festa infantil | Drip Coffee Label',
   desc='Ideias de lembrancinha de aniversário que os adultos usam: drip coffee com nome, idade e data. Quantas pedir, prazo e 17 artes, a partir de 20 sachês.',
   olho='Lembrancinha de aniversário', h1='A lembrancinha que os adultos também levam para casa.',
   intro='Drip coffee com o nome, a idade e a data da festa. Para comemorar os 30, os 50 ou o primeiro aninho, com um café especial que o convidado abre no dia seguinte.',
   foto='cena/aniversario-boas-conversas.webp', alt='Simulação da arte Boas Conversas, com nome e idade, ao lado do drip montado na caneca',
   h2usos='Onde usar',
   usos=[('Aniversários de 30, 40, 50 e mais', 'Na mesa do jantar ou na saída, com o seu nome e a idade nova.'),
         ('Festa infantil', 'As crianças levam os doces. Pais, avós e padrinhos levam o café.'),
         ('Mesa de café da festa', 'Cada convidado passa o seu na hora, sem cafeteira.'),
         ('Primeiro aninho e batizado', 'Para agradecer à família que acompanhou o primeiro ano.')],
   temas=[('aniversario', 'Aniversário de adulto', 'Toque na arte, escreva o nome, a idade e a data e veja o sachê pronto na tela.', 'boas-conversas'),
          ('aniversario-infantil', 'Aniversário infantil', 'Treze temas, com o nome e a idade da criança e uma frase de agradecimento.', 'jardim-encantado')],
   propria='Quer um tema que não está aqui? Criamos a arte sem custo, a partir de 50 sachês.',
   fotos=[('cena/aniversario-decada-nova.webp', 'Década Nova · Simulação', 'Simulação da lembrancinha de aniversário de 30 anos Década Nova em kraft premium'), ('cena/aniversario-infantil-jardim-encantado.webp', 'Jardim Encantado · Simulação', 'Simulação da lembrancinha de aniversário infantil Jardim Encantado em sachê branco'),
          ('cena/aniversario-lado-b.webp', 'Lado B · Simulação', 'Simulação da lembrancinha de aniversário Lado B em kraft premium'), ('cena/aniversario-infantil-grande-premio.webp', 'Grande Prêmio · Simulação', 'Simulação da lembrancinha de aniversário infantil Grande Prêmio em kraft premium')],
   faq=[('Quantas lembrancinhas de aniversário pedir?', 'Uma por adulto, ou uma por família se a festa for grande, com uns 10% a mais para imprevistos. Em festa infantil, conte os adultos: o café é para eles. O pedido começa em 20 sachês e sobe de 10 em 10.'),
        ('Serve para qualquer idade?', 'Sim, você escreve a idade. A única exceção é a arte Década Nova, feita para idades redondas: 30, 40, 50 e assim por diante.'),
        ('Dá para misturar artes no mesmo pedido?', 'Sim, a partir de 20 sachês de cada arte. É só colocar uma no carrinho, voltar e escolher a outra.')]),
 'eventos': dict(
   nome='Eventos', titulo='Brinde para eventos, feiras e congressos: drip personalizado | Drip Coffee Label',
   desc='Drip coffee personalizado para feiras, congressos e eventos corporativos. Leve, cabe na sacola e é aberto na hora. Café especial 80+ SCA, a partir de 50.',
   olho='Feiras e eventos', h1='O brinde do estande que é aberto na hora.',
   intro='Leve, cabe em qualquer sacola e não ocupa espaço na mala. O drip com a sua marca vira o café do visitante no estande, no hotel ou na volta para casa.',
   foto='real/isoinvest-evento-cena.webp', alt='Drip personalizado na mão de uma convidada durante um evento, com flores na mesa',
   usos=[('Feiras e estandes', 'Para distribuir no estande e puxar conversa com quem passa.'),
         ('Congressos e palestras', 'No kit do participante, na pasta ou na sacola do evento.'),
         ('Convenções e lançamentos', 'Para equipes de vendas, parceiros e convidados.'),
         ('Kits de hotel e viagem', 'No quarto do hotel ou no kit de quem vem de fora.')],
   modelo='Para volume e distribuição rápida, o Kraft Clássico tem o menor preço por sachê. Para destacar a marca no estande, o Kraft Premium tem 25% mais área para a arte.',
   fotos=[('real/leque-mao-cena.webp', 'Marcas de clientes', 'Leque de drips personalizados de clientes na mão'),
          ('real/brastelha-q.webp', 'Brastelha', 'Drip personalizado da Brastelha com a frase Uma boa conversa começa com café'),
          ('real/clrd-q.webp', 'CLRD', 'Drip Kraft Premium colorido da CLRD'),
          ('real/necta-cena.webp', 'Necta Negócios', 'Drip personalizado da Necta Negócios ao lado do drip no copo')],
   faq=[('Dá para fazer uma arte por dia de evento ou por patrocinador?', 'Sim, com um pedido para cada arte. Cada pedido leva uma arte só, a partir de 50 sachês.'),
        ('Vocês entregam no local do evento?', 'Enviamos para todo o Brasil, para o endereço que você informar no pedido. O frete e o prazo da transportadora aparecem no carrinho, pelo CEP.'),
        ('Tenho data marcada. Como faço?', 'Fale com a gente pelo WhatsApp com a data e o CEP, e conferimos se o prazo cabe antes de você pagar.'),
        ('Acima de 1.000 sachês tem condição diferente?', 'Para mais de 1.000 sachês, fale com a gente pelo WhatsApp.')]),
 'fim-de-ano': dict(
   nome='Fim de ano', titulo='Brinde de fim de ano e Natal para empresas: drip personalizado | Drip Coffee Label',
   desc='Brinde de fim de ano e de Natal para clientes e equipe: drip coffee com a sua marca e café especial 80+ SCA. Arte sem custo, a partir de 50 sachês.',
   olho='Fim de ano e Natal', h1='Um café para agradecer o ano.',
   intro='O presente de fim de ano para clientes, parceiros e equipe: drip coffee com a sua marca e uma mensagem de agradecimento, com café especial de origem única dentro.',
   foto='real/carina-acioly-cena.webp', alt='Drip personalizado de fim de ano com a mensagem Feliz Natal e um 2027 cheio de realizações',
   usos=[('Clientes e parceiros', 'Com uma mensagem de agradecimento e votos para o próximo ano.'),
         ('Equipe', 'Na confraternização, no amigo secreto ou no kit de fim de ano.'),
         ('Cestas e kits de Natal', 'Junto de chocolates, panetone ou cartão.'),
         ('Mensagem própria', 'A frase que você quiser, criada por nós sem custo.')],
   modelo='Para mensagens mais longas ou com cor, o Kraft Premium e o Branco Premium têm 25% mais área. Para volume, o Kraft Clássico tem o menor preço.',
   fotos=[('real/guilherme-bispo-cena.webp', 'Guilherme Bispo', 'Drip de Natal com a logo de Guilherme Bispo e mensagem de agradecimento'),
          ('real/natal-caneca-q.webp', 'Mensagem de Natal', 'Drip com mensagem de Natal ao lado da caneca'),
          ('real/natal-noel-q.webp', 'Papai Noel', 'Drip de Natal Papai Noel em sachê branco'),
          ('real/natal-arvore-q.webp', 'Boas festas', 'Drip de Natal com árvore e campo De e Para')],
   faq=[('Até quando pedir para receber antes do Natal?', 'Peça até o fim de novembro para receber a tempo das confraternizações e do Natal. Depois disso, fale com a gente pelo WhatsApp com a data e o CEP.'),
        ('Posso colocar uma mensagem de fim de ano?', 'Sim. Criamos a arte com a sua marca e a mensagem, sem custo, com prova digital e 2 ajustes incluídos.'),
        ('Dá para colocar o drip em uma cesta ou kit?', 'Sim. O sachê é leve e individual e combina com cestas, caixas e kits.')]),
 'consultorios-e-escritorios': dict(
   nome='Consultórios e escritórios', titulo='Brinde para pacientes e clientes: café para consultório e escritório | Drip Coffee Label',
   desc='Drip coffee personalizado para clínicas, consultórios e escritórios: o café da recepção e o brinde para pacientes e clientes, com a sua marca. A partir de 50.',
   olho='Consultórios, clínicas e escritórios', h1='O cafezinho da sua recepção, com a sua marca.',
   intro='Para psicólogos, dentistas, médicos, advogados, contadores e arquitetos: o café que o paciente ou o cliente toma na espera e leva para casa, com a sua marca impressa no sachê.',
   foto='real/casa-yoni-cena.webp', alt='Drip personalizado da Casa Yoni, centro de cuidado e saúde, ao lado do drip no copo',
   usos=[('Sala de espera', 'Um café especial em sachê individual, prático e sem cafeteira.'),
         ('Brinde para pacientes e clientes', 'Na primeira consulta, na alta, no fechamento de contrato ou no aniversário.'),
         ('Datas da profissão', 'Dia do Psicólogo, do Dentista, do Advogado: uma lembrança com a sua marca.'),
         ('Pequenas quantidades', 'Pedido a partir de 50 sachês, e a arte fica por nossa conta.')],
   modelo='Para logos com cor ou assinaturas finas, o Kraft Premium dá mais área e aceita impressão colorida. Para um visual simples, o Kraft Clássico em preto.',
   fotos=[('real/dkj-q.webp', 'DKJ Psicologia Clínica', 'Drip personalizado da DKJ Psicologia Clínica'),
          ('real/binotto-q.webp', 'Binotto & Zanette Odontologia', 'Drip personalizado da Binotto e Zanette Odontologia'),
          ('real/onofre-q.webp', 'Leonardo Onofre Advocacia', 'Drip personalizado de Leonardo Onofre Advocacia'),
          ('real/floema-q.webp', 'Floema Arquitetura', 'Drip personalizado da Floema Arquitetura')],
   faq=[('Dá para pedir só 50 sachês?', 'Sim. O pedido mínimo é de 50 sachês, e a arte é criada sem custo.'),
        ('Precisa de cafeteira?', 'Não. Abra o sachê, encaixe as abas na borda da xícara, despeje água quente aos poucos e aguarde coar.'),
        ('Qual é a validade do café?', '6 meses. O café é 100% arábica, torra média, 10 g por sachê.')]),
}

COMUM_ARTE = [
    ('Qual é o prazo?', 'Produzimos em 2 dias úteis depois da confirmação do pagamento. Depois vem o prazo da transportadora, calculado pelo CEP no carrinho. Com data marcada, fale com a gente pelo WhatsApp antes de pagar.'),
    ('Preciso aprovar a arte?', 'Não. A prévia da página já é a arte final: você confere os textos na tela antes de comprar, e imprimimos exatamente o que foi digitado.'),
    ('Precisa de cafeteira?', 'Não. Abra o sachê, encaixe as abas na borda da xícara, despeje água quente aos poucos e aguarde coar.'),
    ('Quanto tempo o café dura?', 'A validade é de 6 meses. O café é 100% arábica, torra média, 10 g por sachê.'),
]
ORDEM = ['empresas', 'casamentos', 'formaturas', 'maternidade', 'aniversarios', 'eventos', 'consultorios-e-escritorios', 'fim-de-ano']
assert set(ORDEM) == set(P)
P = {k: P[k] for k in ORDEM}


def dim(f):
    return Image.open(os.path.join(RAIZ, 'assets', 'img', f)).size


def brl(v):
    return ('R$ %.2f' % v).replace('.', ',')


def fileira(tema, h2, sub, primeira):
    t = AD[tema]  # primeira: slug da arte que abre a fileira
    modelos = sorted(t['modelos'], key=lambda m: m['slug'] != primeira)
    fx = [f for s in {(m.get('saches') or [m['sache']])[0] for m in t['modelos']} for f in [t['faixas'][s]]]
    cel = ''.join('<a class="arte-c" href="../modelos/%s/#arte=%s"><span><img src="../assets/img/%s" alt="%s: arte %s" width="%d" height="%d" loading="lazy"></span>%s</a>'
                  % ((tema, m['slug'], f, t['nome'], m['nome']) + dim(f) + (m['nome'],)) for m in modelos for f in ['ocasiao/%s/%s.webp' % (tema, m['slug'])])
    return ('<div class="cab"><h2>%s</h2><p>%s</p></div><div class="artes-f" tabindex="0" role="group" aria-label="%s">%s</div>'
            '<p class="artes-p">20 sachês a partir de %s. Em 150 ou mais, desde %s cada.</p><p class="artes-b"><a class="btn btn-ink" href="../modelos/%s/">Ver artes e preços</a></p>'
            % (h2, sub, h2, cel, brl(20 * min(f[0][1] for f in fx)), brl(min(f[-1][1] for f in fx)), tema))


CSS = '''<style>
.usos4{display:grid;gap:16px}@media(min-width:800px){.usos4{grid-template-columns:1fr 1fr}}
.usos4 div{background:#fff;border:1px solid var(--borda);padding:22px 24px}
.usos4 h3{font-size:24px;margin-bottom:6px}.usos4 p{color:var(--apoio);font-size:15.5px}
.nota-modelo{max-width:760px;margin:26px auto 0;text-align:center;color:var(--apoio)}
.fotos4{display:grid;gap:18px 14px;grid-template-columns:repeat(4,1fr)}@media(max-width:800px){.fotos4{grid-template-columns:1fr 1fr}}
.fotos4 figure{margin:0}.fotos4 img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover;background:#EDE6DC}
.fotos4 figcaption{margin-top:8px;font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--apoio)}
.passos4{display:grid;gap:20px}@media(min-width:900px){.passos4{grid-template-columns:repeat(4,1fr)}}
.passos4 div{background:#fff;padding:22px}
.passos4 b{display:block;font-family:'Cormorant Garamond',Georgia,serif;font-weight:400;font-size:44px;color:var(--cafe);line-height:1}
.passos4 h3{font-family:'Outfit',sans-serif;font-weight:500;letter-spacing:.14em;text-transform:uppercase;font-size:13px;margin:10px 0 6px}.passos4 p{font-size:14.5px;color:var(--apoio)}
.migalha{font-size:13px;color:var(--apoio);padding:16px 0 0}.migalha a:hover{color:var(--cafe)}
.outras{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}
.outras a{border:1px solid var(--borda);padding:10px 16px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink)}
.outras a:hover{border-color:var(--ink)}
.capa h1{font-size:clamp(38px,4.2vw,58px);max-width:11em}
/* celular: texto em cima e a foto limpa embaixo; o véu escuro escondia o sachê (31/12) */
@media(max-width:899px){.capa{display:block;min-height:0}.capa-foto{position:relative;inset:auto;aspect-ratio:1}.capa-foto::after{display:none}
 .capa-txt{padding:26px 20px 26px}.capa h1{font-size:36px;max-width:none}.capa-foto img{object-position:50% 50%}}
.capa-foto figcaption{left:14px;bottom:10px;font-size:11.5px;color:#3F3D3B;text-shadow:none}@media(min-width:900px){.capa-foto figcaption{left:auto;right:96px}}
.artes-f{display:grid;grid-auto-flow:column;grid-auto-columns:38%;gap:14px;overflow-x:auto;scroll-snap-type:x proximity;margin:0 -20px;padding:4px 20px 14px;scrollbar-width:none}.artes-f::-webkit-scrollbar{display:none}
@media(min-width:800px){.artes-f{grid-auto-columns:calc((100% - 70px)/5.5);margin:0;padding:4px 0 14px;scrollbar-width:thin}}
.arte-c{scroll-snap-align:start;scroll-margin-left:20px;text-align:center;font-size:13.5px;line-height:1.3;color:var(--ink)}.arte-c span{display:flex;align-items:center;justify-content:center;background:#EDE6DC;aspect-ratio:4/5;padding:10%;margin-bottom:9px}
.arte-c img{max-width:100%;max-height:100%;width:auto;height:auto;filter:drop-shadow(0 8px 10px rgba(40,25,15,.18))}.arte-c:hover{color:var(--cafe)}
.artes-p{text-align:center;margin-top:16px;font-size:15px;color:var(--apoio)}.artes-b{text-align:center;margin-top:16px}.artes-b+.cab{margin-top:64px}
</style>'''

for sl, d in P.items():
    url = B + sl + '/'
    so = d.get('so_arte'); temas = d.get('temas', [])
    d['faq'] = d['faq'] + (COMUM_ARTE if so else COMUM)
    cards = ''.join('<a class="prod mini" href="../modelos/%s/"><div class="img"><img src="../assets/img/%s" alt="Drip %s" width="416" height="624" loading="lazy"></div><div class="tx"><h3>%s</h3><p class="med">%s</p><p class="de">a partir de <b class="tnum">%s</b>/sachê</p><span class="ver">Ver modelo e preços</span></div></a>' % (m[0], m[3], m[1], m[1], m[2], m[4]) for m in MODELOS)
    usos = ''.join('<div><h3>%s</h3><p>%s</p></div>' % u for u in d['usos'])
    fotos = ''.join('<figure><img src="../assets/img/%s" alt="%s" width="%d" height="%d" loading="lazy"><figcaption>%s</figcaption></figure>' % ((f, a) + dim(f) + (c,)) for f, c, a in d['fotos'])
    faq = ''.join('<details><summary>%s</summary><p>%s</p></details>' % q for q in d['faq'])
    outras = ''.join('<a href="../%s/">%s</a>' % (s2, d2['nome']) for s2, d2 in P.items() if s2 != sl)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": d['titulo'], "description": d['desc'], "inLanguage": "pt-BR",
         "isPartOf": {"@id": B + "#website"}, "about": {"@id": B + "#organization"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": B + "assets/img/" + d['foto']}},
        {"@type": "ItemList", "name": "Modelos de drip coffee", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "url": B + "modelos/" + sg + "/"} for i, (n, sg) in enumerate(
                [(AD[t[0]]['nome'], t[0]) for t in temas] + ([] if so else [("Drip " + m[1] + " personalizado", m[0]) for m in MODELOS]))]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in d['faq']]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": B},
            {"@type": "ListItem", "position": 2, "name": d['nome'], "item": url}]}]}
    w, h = dim(d['foto'])
    legenda = '<figcaption>Simulação da arte sobre o sachê</figcaption>' if d['foto'].startswith('cena/') else ''
    sec_artes = '' if not temas else '<section class="sec cinza" id="%s"><div class="wrap">%s%s</div></section>' % (
        'modelos' if so else 'artes', ''.join(fileira(*t) for t in temas),
        '<p class="nota-modelo">%s <a href="../modelos/branco-premium/" style="text-decoration:underline">Ver personalizados</a></p>' % d['propria'] if so else '')
    sec_saches = '' if so else f'''<section class="sec cinza" id="modelos">
  <div class="wrap">
    <div class="cab"><span class="olho">Modelos</span><h2>{'Ou uma arte só de vocês' if temas else 'Escolha o sachê'}</h2><p>Todos com café especial de origem única, 80+ pontos SCA, Região Vulcânica (Sul de Minas). A partir de 50 sachês.</p></div>
    <div class="produtos minis">{cards}</div>
    <p class="nota-modelo">{d['modelo']}</p>
  </div>
</section>'''
    passos = [('Escolha a arte', 'Toque na arte e veja o sachê de perto.'), ('Escreva os textos', 'Nome, data e o que a arte pedir. A prévia já é a arte final.'),
              ('Pague na loja', 'Pix, boleto ou cartão, com o frete calculado pelo CEP.'), ('Receba', 'Produção em 2 dias úteis depois do pagamento, mais o prazo da entrega.')] if so else [
              ('Escolha e pague', 'Modelo e quantidade no site, com Pix, boleto ou cartão.'), ('Envie a sua logo', 'Em vetor, ou PNG e JPG a partir de 1.000 pixels, pelo WhatsApp. Sem logo? Criamos a arte sem custo.'),
              ('Aprove a arte', 'Mandamos a prova digital, com 2 ajustes incluídos.'), ('Receba', 'Produção em 5 dias úteis depois da aprovação, mais o prazo da entrega.')]
    passos = ''.join('<div><b>%02d</b><h3>%s</h3><p>%s</p></div>' % (i + 1, a, b) for i, (a, b) in enumerate(passos))
    alvo = 'artes' if temas and not so else 'modelos'
    pg = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{d['titulo']}</title>
<meta name="description" content="{d['desc']}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Drip Coffee Label">
<meta property="og:locale" content="pt_BR">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{d['titulo']}">
<meta property="og:description" content="{d['desc']}">
<meta property="og:image" content="{B}assets/img/og-drip-coffee-label.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.ico">
<link rel="preload" as="image" href="../assets/img/{d['foto']}" fetchpriority="high">
{fontes}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{estilo}
{CSS}
{pixel}
</head>
<body>
{topo}
<section class="capa">
  <div class="capa-txt">
    <span class="olho" style="color:#C9A36A">{d['olho']}</span>
    <h1 style="margin-top:12px">{d['h1']}</h1>
    <p class="sub">{d['intro']}</p>
    <div class="ctas"><a class="btn btn-branco" href="#{alvo}">{'Ver artes e preços' if temas else 'Ver modelos e preços'}</a></div>
  </div>
  <figure class="capa-foto"><img src="../assets/img/{d['foto']}" alt="{d['alt']}" width="{w}" height="{h}" fetchpriority="high">{legenda}</figure>
</section>
<div class="wrap"><nav class="migalha" aria-label="Você está em"><a href="../">Início</a> / {d['nome']}</nav></div>
{sec_artes}
<section class="sec">
  <div class="wrap">
    <div class="cab"><span class="olho">Como usar</span><h2>{d.get('h2usos', 'Onde o drip com a sua marca entra')}</h2></div>
    <div class="usos4">{usos}</div>
  </div>
</section>
{sec_saches}
<section class="sec">
  <div class="wrap">
    <div class="cab"><span class="olho">{'Como fica' if so else 'Feitos por nós'}</span><h2>{'Na mesa' if so else 'Drips de verdade'}</h2></div>
    <div class="fotos4">{fotos}</div>
  </div>
</section>
<section class="sec cinza">
  <div class="wrap">
    <div class="cab"><span class="olho">Como funciona</span><h2>Do pedido à caixa em 4 passos</h2></div>
    <div class="passos4">
      {passos}
    </div>
  </div>
</section>
<section class="sec" id="duvidas">
  <div class="wrap">
    <div class="cab"><span class="olho">Dúvidas</span><h2>Antes de pedir</h2></div>
    <div class="faq">{faq}</div>
    <p style="text-align:center;margin-top:30px"><a class="btn btn-linha js-zap" data-origem="ocasiao-{sl}" href="#" target="_blank" rel="noopener">Falar com um especialista</a></p>
  </div>
</section>
<section class="sec cinza" style="padding-top:56px;padding-bottom:56px">
  <div class="wrap"><div class="cab" style="margin-bottom:22px"><span class="olho">Outras ocasiões</span></div><div class="outras">{outras}</div></div>
</section>
{rodape}
{zap}
<script>
(function(){{
  var ZAP='https://wa.me/5554997081666?text='+encodeURIComponent('Olá! Vim pelo site da Drip Coffee Label (página {d['nome']}) e quero saber mais sobre o drip personalizado.');
  document.querySelectorAll('.js-zap').forEach(function(a){{a.href=ZAP;a.target='_blank';a.rel='noopener'}});
  var PX_NUVEM='29552796950978987';
  function ev(n,x){{try{{if(window.fbq)fbq('track',n,x||{{}})}}catch(e){{}}}}
  var leadFeito=false;
  function lead(nome){{try{{if(leadFeito)return;try{{if(sessionStorage.getItem('drip_lead')){{leadFeito=true;return}}}}catch(x){{}}
    if(!window.fbq)return;fbq('trackSingle',PX_NUVEM,'Lead',{{content_name:nome}});leadFeito=true;try{{sessionStorage.setItem('drip_lead','1')}}catch(x){{}}}}catch(e){{}}}}
  var viu=false,p1=document.querySelector('.prod,.artes-f');
  try{{if(sessionStorage.getItem('drip_viu'))viu=true}}catch(x){{}}
  if(!viu&&p1&&'IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{viu=true;try{{sessionStorage.setItem('drip_viu','1')}}catch(x){{}};io.disconnect()}}}})}},{{threshold:.5}});io.observe(p1)}}
  document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a');if(!a)return;
    if(a.classList.contains('js-zap')){{var o=a.getAttribute('data-origem')||'whatsapp';ev('Contact',{{content_name:o}});if(viu)lead('whatsapp-'+o)}}}},true);
}})();
</script>
</body>
</html>
'''
    os.makedirs(os.path.join(RAIZ, sl), exist_ok=True)
    open(os.path.join(RAIZ, sl, 'index.html'), 'w', encoding='utf-8').write(pg)
    print(sl + '/', len(d['desc']))
