# Pé Torto em Números

Painel de dados do SUS sobre o pé torto congênito no Brasil: quantos bebês
nascem com a deformidade, quantas cirurgias o SUS faz, por que as revisões
cirúrgicas crescem e por que a órtese de abdução, a etapa que decide o
tratamento, não aparece nos registros nacionais.

**Página publicada:** https://julianakrmem.github.io/pe-torto-em-numeros/

## Autoria

Feito por **Juliana Carmem Costa**, estudante de Medicina na Faculdade de
Guarulhos (FAG) e de Terapia Ocupacional no Centro Universitário UniFatecie,
ex-programadora, presidente da LAOT-FAG.

O painel nasce do capítulo de livro escrito com a **Dra. Maria Beatriz Cardoso
como coautora e orientadora**:

> Costa JC, Cardoso MB. Pé torto congênito no SUS (2015–2024): aumento das
> revisões cirúrgicas e ausência de registro da órtese de abdução. In:
> *SUS II ED*. Editora Humanize, 2026. ISBN 978-65-5255-087-3.
> DOI: [10.5281/zenodo.24881780](https://doi.org/10.5281/zenodo.24881780)

O capítulo analisou 2015 a 2024. Este painel atualiza a série até 2025 com o
mesmo método, e a coleta reproduziu exatamente os números do capítulo para o
período original: 26.522 registros de Q66 e 28.004 cirurgias.

## O que os dados mostram (2015–2025)

- **29.687 bebês** registrados ao nascer com deformidade congênita dos pés
  (categoria Q66 da CID-10), quase 2.700 por ano, 0,99 por 1.000 nascidos
  vivos. A proporção subiu de 0,87 (2015) para 1,29 (2025), cruzando pela
  primeira vez a prevalência global estimada de 1,18 por 1.000, o que sugere
  melhora da notificação, e não necessariamente mais casos.
- **30.782 internações** para cirurgia de pé torto congênito no SUS, ao custo
  de R$ 13,5 milhões em valores nominais, média de R$ 438 por internação.
- **As revisões cirúrgicas quase dobraram de peso**: de 287 (8,6% do total) em
  2015 para 464 (16,7%) em 2025. Em 2025, uma em cada seis cirurgias de pé
  torto foi para corrigir um pé que já tinha sido tratado.
- **Não existe código no SIGTAP para a órtese de abdução** do método de
  Ponseti. A etapa que a literatura aponta como decisiva para evitar a
  recidiva é invisível nos sistemas de informação: não dá para medir cobertura,
  tempo até a entrega nem trocas conforme o pé cresce.
- **Diferenças regionais grandes**: de 76,4 cirurgias por 100 bebês registrados
  no Centro-Oeste a 129,7 no Norte. O Nordeste registra mais bebês por
  nascimento (1,15 por 1.000) e opera menos para cada um (79,9 por 100), o que
  pode ser maior resolução com gesso ou menor acesso à atenção especializada.
- **Estado a estado**, o registro varia de 0,68 por 1.000 nascidos vivos no
  Espírito Santo a 1,69 em Sergipe, diferença que diz mais sobre preenchimento
  e reconhecimento na maternidade do que sobre a doença.
- **Perfil**: 60,7% meninos, 16,8% com baixo peso ao nascer e 14,9% filhos de
  mães adolescentes.

## Método

Dados públicos do DATASUS, coletados no TabNet em dezembro de 2026:

- **SINASC** (nascidos vivos por residência da mãe): total de nascidos vivos e
  registros de deformidades congênitas dos pés, tipo de anomalia correspondente
  à categoria Q66 da CID-10.
- **SIH/SUS** (procedimentos hospitalares por local de residência): AIH
  aprovadas e valor total dos procedimentos SIGTAP 04.08.05.076-4 (tratamento
  cirúrgico), 04.08.05.034-9 (revisão cirúrgica) e 04.08.05.077-2 (pé torto
  inveterado), por ano de processamento.
- **SIGTAP**, competência 11/2026: busca da órtese de abdução pelos termos
  "abdução" e "pé torto" e inspeção do subgrupo 07.01.
- Período: 2015 a 2025, anos completos. 2026 ficou de fora por estar
  incompleto na coleta.

### Limites

- A categoria Q66 inclui outras deformidades dos pés além do pé torto e
  depende do preenchimento da Declaração de Nascido Vivo.
- O SIH conta internações, não crianças; a mesma criança pode aparecer mais de
  uma vez e o setor privado fica fora.
- A base não informa idade, causa nem tratamento prévio, e não distingue
  revisão após cirurgia primária de revisão após recidiva do Ponseti.
- Valores em reais são nominais, sem correção pela inflação.

## Como reproduzir

```bash
pip install -r requirements.txt
python3 coletar_dados.py    # baixa as tabelas do TabNet para dados/
python3 calcular_taxas.py   # calcula proporções e razões
python3 gerar_graficos.py   # gera os gráficos em graficos/
```

A página é um único `index.html`, sem dependências, publicado com GitHub Pages.

Detalhe técnico: o TabNet é um sistema antigo em latin-1. Os nomes de campos
com acento precisam ser enviados codificados em latin-1, como o navegador faz;
em UTF-8, ele responde "Tabela de conversao nao encontrada". O
`coletar_dados.py` já trata disso.

## Estrutura

- `index.html`: a página do painel
- `coletar_dados.py`, `calcular_taxas.py`, `gerar_graficos.py`: coleta,
  cálculo e gráficos
- `dados/`: tabelas em CSV, como vieram do TabNet e as taxas calculadas
- `graficos/`: imagens usadas na página

## Projetos irmãos

- [Fraturas que Falam](https://julianakrmem.github.io/fraturas-que-falam/):
  fraturas não acidentais na infância em dados do SUS
- [PediDose](https://julianakrmem.github.io/pedidose/): calculadora de dose
  pediátrica com base científica
- [OrtoScore](https://julianakrmem.github.io/ortoscore/): escores ortopédicos
  com base científica
- [Anatomia Interativa](https://julianakrmem.github.io/anatomia-interativa/):
  resumos e quiz de anatomia e fisiologia

## Licença

MIT. Os dados são públicos, do DATASUS. Conteúdo educacional, não substitui
avaliação médica.
