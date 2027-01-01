# Encosta Alerta ABC

**Use agora:** https://xdayne.github.io/encosta-alerta-abc/

[![CI](https://github.com/xdayne/encosta-alerta-abc/actions/workflows/ci.yml/badge.svg)](https://github.com/xdayne/encosta-alerta-abc/actions/workflows/ci.yml)

Painel e bot que cruzam a **chuva acumulada nas últimas 72 horas** e a **prevista para as próximas 24** com as **áreas de risco de deslizamento** do ABC Paulista, e avisam por Telegram quando o nível de uma área sobe. Junto, um mural de **boatos checados** para combater vídeos antigos de enchente que circulam como se fossem de hoje.

Roda de graça no GitHub Actions, de hora em hora, e publica um site estático no GitHub Pages.

![Painel com áreas por nível de risco e boatos checados](docs/painel.png)

> Não substitui os alertas oficiais. Cadastre seu CEP enviando SMS para **40199**. Emergência: Defesa Civil **199**, Bombeiros **193**.

## Por que existe

- O Grande ABC tem **368 áreas** com risco alto ou muito alto de deslizamento, **55 delas em São Bernardo do Campo**. Em 15/09/2026, um deslizamento na Vila São José matou um catador ([Diário do Grande ABC, out/2026](https://www.dgabc.com.br/Noticia/4350519/levantamento-aponta-368-areas-com-risco-alto-ou-muito-alto-no-grande-abc)).
- Mauá teve 16 dias seguidos de chuva em setembro de 2026, e São Bernardo ainda elabora o seu Plano Municipal de Redução de Riscos ([DGABC, nov/2026](https://www.dgabc.com.br/Noticia/4368372/kit-de-72-horas-quais-riscos-justificam-preparacao-no-grande-abc)).
- Pesquisa do Cemaden mostra que vídeos antigos de enchente circulam como atuais e que defesas civis checam boatos em grupos de WhatsApp improvisados ([Cemaden, ago/2026](https://www.gov.br/cemaden/pt-br/pesquisa-identifica-desafios-para-lidar-com-tripla-crise-de-extremos-clima-desigualdade-social-e-desinformacao)).

O SMS 40199 avisa por CEP. Aqui o aviso é **por área de risco** e **explica o porquê**: "Choveu 130 mm nas últimas 72 h; previsão de 19 mm nas próximas 24 h."

## Níveis

| Nível | Quando | O que fazer |
| --- | --- | --- |
| Normal | Abaixo dos limiares | Nada especial |
| Observação | 30 mm em 72 h, ou 30 mm previstos em 24 h | Acompanhar a previsão e conferir o kit de 72 horas |
| Atenção | 80 mm em 72 h, ou chuva acumulada + prevista passando de 120 mm | Observar rachaduras, portas emperrando, árvores inclinando, água barrenta no barranco |
| Alerta | 120 mm em 72 h | Estar pronto para sair |
| Alerta máximo | Alerta e mais 40 mm previstos em 24 h | Ir para um lugar seguro |

Os limiares de Atenção (80 mm) e Alerta (120 mm) em 72 h são os propostos para o planalto paulista (São José dos Campos) em [Mendes et al., 2020, Revista do Departamento de Geografia da USP](https://revistas.usp.br/rdg/pt_BR/article/download/165390/166516/457600). **São valores iniciais**: cada área pode ter os seus no GeoJSON, e o ideal é calibrá-los com a Defesa Civil local e o histórico de ocorrências.

## Avisos

O Telegram recebe mensagem só quando o nível **sobe para Atenção ou mais**, e quando **volta ao Normal** depois disso. Nada de spam a cada hora.

**Funciona sem internet:** cada página visitada fica guardada no celular. Se a rede cair na chuva forte, o painel, a página do bairro e o kit continuam abrindo, com o aviso "mostrando a última atualização guardada".

**Chuva dia a dia** (na página de cada bairro): as 72 horas que contam para o risco aparecem separadas em anteontem, ontem e últimas 24 horas, mais a previsão das próximas 24, com o número escrito em cada barra. Uma frase resume o desenho ("A chuva está aumentando e deve continuar", "A chuva parou, mas o solo continua molhado"), porque 72 mm que já passaram e 72 mm caindo agora pedem decisões diferentes.

**A que horas a chuva começa**: na mesma parte, uma linha diz "Está chovendo agora" ou "A chuva deve começar (ou voltar) por volta das 17h de hoje", a partir da previsão hora a hora. Ajuda a decidir quando buscar as crianças, recolher as coisas ou sair de casa antes de escurecer.

**Telefones de emergência no celular** (`contatos.vcf`): um toque no painel baixa um arquivo de contatos que o Android e o iPhone abrem na agenda, com Defesa Civil 199, Bombeiros 193, SAMU 192, Polícia 190 e o SMS 40199 para alertas, todos começando por "Emergência" para achar fácil. Só números nacionais, que não mudam de uma cidade para outra. Os telefones citados nas páginas agora ligam com um toque.

O painel também tem a página **Kit de 72 horas** (`kit.html`): a lista da mochila de emergência para marcar o que já está pronto, salva só no celular e com versão para imprimir.

O painel também publica `alertas.xml` (feed Atom com as áreas em Atenção ou mais), para quem prefere seguir por leitor de RSS, e `dados.json` com todas as áreas, para rádios comunitárias, escolas e sites da prefeitura reaproveitarem.

**Página de cada bairro** (`area/<id>.html`): nível em letras grandes, o que fazer agora, chuva das últimas 72 horas e prevista, as últimas mudanças de nível (guardadas em `estado/historico.json`, só quando o nível muda), um feed só daquele bairro (`alertas-<id>.xml`) e um **cartaz com QR Code** para imprimir e colar no posto de saúde, na escola ou na associação de moradores. Quem escaneia cai direto no seu bairro, sem cadastro e sem deixar telefone. O endereço público vai em `PAINEL_URL`.

**Resumo por cidade:** o painel abre com uma tabela que mostra, para cada cidade do ABC, quantas áreas estão em cada nível, da cidade em situação mais grave para a mais calma. É o número que a Defesa Civil, a imprensa local e a prefeitura de cada município procuram primeiro.

**Sinais de alerta no terreno** (`sinais.html`): o pluviômetro mede a chuva, mas quem vê o terreno é o morador. Depois de uma chuva forte, a pessoa marca o que encontrou (rachadura nova no chão, trinca na parede, porta emperrando, árvore ou poste inclinando, água barrenta minando, lixo ou corte no barranco). Qualquer sinal de movimento manda sair de casa e ligar 199; sinais de terreno frágil pedem vistoria gratuita da Defesa Civil. Lista baseada nas orientações do Serviço Geológico do Brasil e da Defesa Civil, funciona sem internet e nada é enviado.

**Boletim para rádio comunitária** (`boletim.txt`): texto escrito para ser lido no ar, numa rádio comunitária, no aviso da igreja ou no carro de som. Frases curtas, unidades por extenso ("milímetros"), bairros agrupados do nível mais grave para o mais leve, o que fazer em cada nível e os telefones repetidos no fim. Atualiza junto com o painel.

**Avisar os vizinhos pelo WhatsApp:** quando o bairro sai do Normal, a página mostra o botão "Mandar no WhatsApp", que abre o app com a mensagem pronta (nível, o que fazer, chuva, horário, telefones 199/193 e o link do bairro) para a pessoa escolher o grupo da rua ou da família. É o link oficial `wa.me`, sem conta, sem API e sem número de ninguém guardado. A mesma mensagem aparece em texto para copiar no SMS.

```
[ALERTA] Jardim Santo André / Núcleo Cruzado (Santo André)
O nível subiu de Normal para Alerta.
Choveu 130 mm nas últimas 72 h; previsão de 19 mm nas próximas 24 h. Passou de 120 mm em 72 h.

Esteja pronto para sair. Deixe documentos, remédios e o kit de 72 horas à mão.
Se a Defesa Civil orientar, saia sem demora. Emergência: 199 ou 193.
```

## Dados

### Áreas de risco: `dados/areas.geojson`

GeoJSON com pontos ou polígonos. Propriedades: `id`, `nome`, `cidade`, `grau` (R1 a R4) e, opcionalmente, `limiares` próprios.

**As áreas são os setores oficiais de risco a escorregamento** do Instituto Geológico (SEMIL-SP), mapeamento da Região Metropolitana revisado em 2023: 221 setores de risco alto (R3) e muito alto (R4), sendo 109 em São Bernardo do Campo, 76 em Santo André e 36 em Mauá. Cada área traz o código do setor (`setor`, ex.: `SBC/002/002/ESC/R4`) e, quando o mapeamento informa, o número de moradias. Os setores R1 e R2 ficaram de fora para o painel falar de quem mais precisa.

A página de cada área tem a seção **Sobre esta área**: o grau oficial, o código do setor e as moradias contadas. Ela também explica a diferença que mais confunde: o grau (R3, R4) é do terreno e não muda, enquanto o nível do painel muda com a chuva. Uma área R4 em Normal continua sendo de risco.

Os arquivos originais (GeoPackage, um por cidade) estão na pasta pública do Instituto Geológico no Google Drive, em "Anexo D - Arquivos SIG", subpasta "escorregamento". Para refazer a conversão quando sair uma revisão:

```bash
pip install shapely pyproj
python scripts/importar_ig.py santo_andre.gpkg sao_bernardo.gpkg maua.gpkg > dados/areas.geojson
```

O script passa as coordenadas de SIRGAS 2000 / UTM 23S para latitude e longitude, simplifica os contornos em cerca de 2 m e evita setores repetidos (o arquivo de uma cidade traz setores vizinhos das outras). O mapeamento é um retrato de 2020 a 2023: obras ou ocupações novas podem mudar o risco, e a Defesa Civil de cada cidade tem a palavra final.

Com 221 áreas, duas coisas mudaram no painel:

- **A chuva é pedida por quadrado de cerca de 1 km** (0,01°), não por área. O modelo de previsão não distingue menos que isso, então setores vizinhos dividem a mesma série: são 81 pontos em vez de 221, bem dentro do limite gratuito do Open-Meteo mesmo rodando de hora em hora.
- **Quando mais de 5 áreas mudam de nível na mesma hora**, o Telegram recebe um resumo por cidade e nível ("12 áreas de Mauá subiram para Alerta"), em vez de dezenas de mensagens seguidas. Na página inicial, as áreas em Atenção ou acima ficam abertas no topo; as outras ficam recolhidas por cidade, e a busca de bairro abre a caixa certa.

### Boatos: `dados/boatos.yml`

```yaml
- data: 2026-12-09
  titulo: "Vídeo de enchente na Av. Kennedy circulando hoje"
  veredito: antigo        # falso | verdadeiro | enganoso | antigo
  explicacao: "O vídeo é de fevereiro de 2023."
  fonte: "https://link-da-defesa-civil"   # obrigatória
```

Quem mantém o painel edita o arquivo pelo próprio GitHub, e a próxima atualização publica.

### Chuva

[Open-Meteo](https://open-meteo.com/): gratuito, sem chave, com histórico e previsão por hora. Uma única chamada busca todos os pontos, agrupados em quadrados de cerca de 1 km. Os pluviômetros do Cemaden são mais precisos para o observado, mas não têm API pública documentada; integrá-los está nos próximos passos.

## Quanto falta para o próximo nível

A página do bairro diz quanto falta de chuva acumulada para o próximo degrau ("faltam cerca de 10 mm para o nível
Atenção") e lembra que uma pancada forte pode passar de 25 mm numa hora só. Assim o morador se antecipa em vez de ser
pego de surpresa. A página também explica o que é 1 mm de chuva: 1 litro de água em cada metro quadrado de chão.

## Selo do bairro para outros sites

Cada bairro tem um selo pequeno (`area/<área>-selo.html`) para a escola, a igreja ou a associação de moradores pôr no
próprio site com um `<iframe>`. O código pronto para copiar fica na página do bairro. O selo mostra o nível, o que
fazer e o 199, e abre a página completa ao ser tocado. Quem não segue o painel vê o aviso no site que já visita.

## Achar o seu bairro

Na página inicial, uma busca filtra as áreas pelo nome do bairro ou da cidade (sem ligar para acento), e o painel
lembra o último bairro aberto neste aparelho e o mostra no topo com o nível atual. Os atalhos ficam separados em
antes da chuva, chovendo e depois.

## Alerta no padrão CAP

Para cada área em Atenção ou mais, o painel grava `cap/<área>.xml` no formato CAP 1.2 (Common Alerting Protocol, da
OASIS), o mesmo padrão que a Defesa Civil usa nos alertas por SMS e que Google, rádios e apps de alerta já sabem ler.
Atenção vira gravidade moderada, Alerta vira grave e Alerta máximo vira extrema com pedido de saída. A área vai como
polígono, quando o GeoJSON tem um, ou como círculo de 500 m. Quando a área volta ao normal, o arquivo some. O texto
deixa claro que o aviso é comunitário e não substitui o oficial (cadastre o CEP por SMS no 40199).

## Receba os alertas oficiais

O painel ajuda a acompanhar, mas quem manda sair de casa é a Defesa Civil, que mandou mais de 800 alertas de risco
pelo país em 2025. `alertas-oficiais.html` é uma lista de 4 passos para fazer num dia sem chuva: deixar ligado o
alerta de emergência do celular (cell broadcast, sem cadastro), cadastrar o CEP de casa e os de quem você cuida no SMS
40199, e conferir o celular de quem mora junto. O que já foi feito fica marcado só no celular. Fica no topo de
"Antes da chuva" e funciona sem internet.

## Plano de saída da família

`site/plano.html` é um formulário curto para combinar, num dia sem chuva, quando sair, o ponto de encontro,
para onde ir se não der para voltar, quem busca as crianças, quem ajuda o idoso, quem leva os animais e qual
parente de fora da cidade todos avisam se a família se separar. Fica salvo só no celular e sai bonito na
impressão, para colar na geladeira. Na hora da evacuação ninguém pensa direito; o plano precisa estar pronto antes.

## Pontos de apoio mais perto

"Vá para um lugar seguro" ajuda mais quando diz qual lugar. Quem publica o painel lista os pontos de apoio oficiais
em `dados/apoio.yml` (nome, endereço, cidade, lat, lon e telefone; modelo em `dados/apoio.exemplo.yml`), e a página
de cada bairro mostra os 2 mais perto, até 5 km em linha reta, com link para o mapa. O painel não inventa pontos:
sem o arquivo, a seção não aparece. Código em `src/encosta/apoio.py`; o arquivo pode ser outro com `--apoio`.

## Relato pronto para a Defesa Civil

`relato.html` (código em `src/encosta/relato.py`) monta o que dizer no 199 ou mandar por mensagem: endereço com
número, ponto de referência, bairro, o que a pessoa viu (os mesmos sinais de `sinais.html`), desde quando, quantas
pessoas moram ali e se a família já saiu. Sinal de movimento do terreno vira "URGENTE" na primeira linha. Tem botão
para ligar 199, copiar e mandar no WhatsApp. Nada é guardado nem enviado sozinho.

## Simulado de saída com cronômetro

`simulado.html` (código em `src/encosta/simulado.py`) é o simulado da Defesa Civil em versão caseira: a família
aperta "Começar", sai como se fosse de verdade até o ponto de encontro do plano e aperta "Chegamos". A página mostra
o tempo, compara com o simulado anterior e dá uma dica para cada coisa que atrasou (documentos, acordar, caminho,
quem precisa de ajuda, animais, portão). Os tempos ficam só no aparelho.

## Vizinhos que precisam de ajuda para sair

`vizinhos.html` (código em `src/encosta/vizinhos.py`) monta a rede da rua: quem não sai sozinho (acamado,
cadeirante, quem usa oxigênio, idoso, criança que fica sozinha, quem não ouve o alerta) e quem ficou de ajudar
cada um. A lista fica só no celular de quem preenche e vira um texto para o grupo de WhatsApp da rua, com quem
depende mais de outra pessoa no topo e "Falta alguém para ajudar" quando ninguém se ofereceu. Dá para imprimir.
A página também sugere procurar a Defesa Civil para formar um NUPDEC, o núcleo comunitário de defesa civil.

## Depois da chuva: quando voltar para casa

`site/volta.html` responde "posso voltar?" com 3 perguntas: a Defesa Civil liberou a área, ainda chove, apareceu
rachadura ou trinca nova. Depois traz o que olhar antes de entrar (disjuntor, gás, água da torneira, lama e
leptospirose) e o que fotografar antes de limpar, porque as fotos e o laudo da Defesa Civil ajudam a pedir aluguel
social e o saque do FGTS por calamidade. Muita gente se machuca na volta, com o solo ainda encharcado.

## Ouvir em voz alta

A página de cada bairro tem um botão **Ouvir**, que lê o nível, o que fazer, a chuva e os telefones com a voz do
próprio celular (sem internet e sem servidor). No painel, o mesmo botão lê o boletim inteiro. Serve para quem lê
com dificuldade, tem a vista cansada ou está com as mãos ocupadas na hora da chuva.

## Pluviômetro caseiro

`site/pluviometro.html` ensina a montar um pluviômetro com garrafa PET (no modelo do Cemaden Educação) e guarda as
leituras no celular. A página soma as últimas 72 h e mostra o nível com os mesmos limites do painel, junto com a
orientação de cada nível. A chuva muda de rua para rua e nem todo morro tem pluviômetro oficial perto: com a
medida do próprio quintal, o morador percebe antes quando o solo está encharcando. Não substitui o alerta oficial.

## Como usar

1. Faça um fork.
2. Edite `dados/areas.geojson` e `dados/boatos.yml`.
3. (Opcional) Crie um bot com o @BotFather e cadastre os segredos `TELEGRAM_TOKEN` e `TELEGRAM_CHAT_ID` em Settings → Secrets and variables → Actions.
4. Ative o GitHub Pages em Settings → Pages → Source: GitHub Actions.
5. Rode o workflow **Atualizar painel**. Depois ele roda sozinho de hora em hora.

No seu computador:

```bash
pip install -e ".[dev]"
encosta --sem-envio          # gera site/ e mostra os avisos
pytest -q
```

## Estrutura

```
src/encosta/
  areas.py     leitura do GeoJSON (pontos e polígonos)
  chuva.py     Open-Meteo: acumulado 72 h e previsão 24 h
  risco.py     níveis, limiares e orientações
  boatos.py    mural de boatos checados (exige fonte)
  painel.py    site estático com mapa (Leaflet + OpenStreetMap) e mapa simplificado em SVG quando o interativo não carrega
  cli.py       orquestra, guarda níveis e avisa só mudanças
```

## Próximos passos

- [ ] Pluviômetros do Cemaden para a chuva observada.
- [ ] Polígonos oficiais dos PMRR das 7 cidades.
- [x] Acompanhar um bairro só (página e feed por área, com cartaz e QR Code).
- [ ] Inscrição por área no bot (`/area vila-sao-jose`).
- [ ] Pontos de apoio e rotas de saída no mapa.
- [ ] Calibrar limiares com o histórico de ocorrências da Defesa Civil.

## Licença

MIT
