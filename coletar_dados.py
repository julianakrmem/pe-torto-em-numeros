"""Coleta de dados do painel Pé Torto em Números.

Consulta o TabNet do DATASUS e salva as tabelas em CSV, para a análise
ser reproduzível: rodar este arquivo de novo atualiza os dados.

Recorte: 2015 a 2025, anos completos. 2026 fica de fora por estar
incompleto (o TabNet tinha dados até outubro de 2026 na coleta).

Fontes:
- SINASC (nascidos vivos por residência da mãe, sinasc/cnv/nvuf.def):
  total de nascidos vivos e nascidos vivos com deformidades congênitas
  dos pés, categoria Q66 da CID-10, que é o tipo de anomalia 10.
- SIH/SUS (procedimentos hospitalares por local de residência,
  sih/cnv/qruf.def): AIH aprovadas e valor total dos três procedimentos
  específicos do pé torto congênito na tabela SIGTAP:
  04.08.05.076-4 tratamento cirúrgico (código TabNet 3431),
  04.08.05.034-9 revisão cirúrgica (3389) e
  04.08.05.077-2 tratamento do pé torto inveterado (3432).

O capítulo de Juliana Carmem Costa e Maria Beatriz Cardoso (DOI
10.5281/zenodo.24881780) analisou 2015 a 2024; este painel atualiza a
série até 2025 com o mesmo método.

Uso:  python3 coletar_dados.py
"""

import csv
import html as html_lib
import io
import re
import time
from pathlib import Path

import requests

URL_SINASC = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sinasc/cnv/nvuf.def"
URL_SIH = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/qruf.def"
PASTA = Path(__file__).parent / "dados"

ANOS = list(range(2015, 2026))

# Tipo de anomalia congênita 10 = deformidades congênitas dos pés (Q66)
Q66 = {"STipo_anomal_congên": ["10"]}

# Procedimentos do pé torto congênito no TabNet
PROCEDIMENTOS = {"SProcedimento": ["3431", "3389", "3432"]}


def consultar(sessao: requests.Session, url: str, arquivos: list[str],
              linha: str, coluna: str, conteudo: str,
              filtros: dict[str, list[str]]) -> list[list[str]]:
    """Faz uma tabulação no TabNet e devolve a tabela como lista de linhas.

    O TabNet é um sistema antigo em latin-1: os nomes dos campos têm
    acento e precisam viajar codificados em latin-1, como o navegador
    envia. Em UTF-8, ele responde "Tabela de conversao nao encontrada".
    """
    dados = [
        ("Linha", linha),
        ("Coluna", coluna),
        ("Incremento", conteudo),
        ("formato", "prn"),
        ("mostre", "Mostra"),
    ]
    dados += [("Arquivos", arquivo) for arquivo in arquivos]
    for campo, valores in filtros.items():
        dados += [(campo, valor) for valor in valores]

    corpo = "&".join(
        f"{requests.utils.quote(chave, encoding='latin-1')}="
        f"{requests.utils.quote(valor, encoding='latin-1')}"
        for chave, valor in dados
    )
    for tentativa in range(4):
        try:
            resposta = sessao.post(
                url, data=corpo.encode("latin-1"),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=600)
            break
        except requests.RequestException:
            if tentativa == 3:
                raise
            time.sleep(10)
    resposta.raise_for_status()
    texto = resposta.content.decode("latin-1")

    bloco = re.search(r"<pre>(.*?)</pre>", texto, re.S | re.I)
    if not bloco:
        raise RuntimeError(f"TabNet não devolveu tabela para {linha} x {coluna}")
    return [
        [html_lib.unescape(celula).strip().strip('"') for celula in linha_csv]
        for linha_csv in csv.reader(io.StringIO(bloco.group(1).strip()), delimiter=";")
        if any(celula.strip() and celula.strip() != "&" for celula in linha_csv)
    ]


def salvar(nome: str, linhas: list[list[str]]) -> None:
    PASTA.mkdir(exist_ok=True)
    with (PASTA / nome).open("w", newline="", encoding="utf-8") as arquivo:
        csv.writer(arquivo).writerows(linhas)
    print(f"{nome}: {len(linhas)} linhas")


def main() -> None:
    sessao = requests.Session()
    sessao.headers["User-Agent"] = "Pe Torto em Numeros (projeto educacional)"

    arquivos_sinasc = [f"nvuf{ano % 100:02d}.dbf" for ano in ANOS]
    arquivos_sih = [f"qruf{ano % 100:02d}{mes:02d}.dbf"
                    for ano in ANOS for mes in range(1, 13)]

    consultas_sinasc = [
        # Série histórica: nascimentos e registros de Q66
        ("nascidos_vivos_por_ano.csv", "Ano_do_nascimento", "--Não-Ativa--",
         "Nascim_p/resid.mãe", {}),
        ("q66_por_ano.csv", "Ano_do_nascimento", "--Não-Ativa--",
         "Nascim_p/resid.mãe", Q66),
        # Recorte geográfico
        ("nascidos_vivos_por_regiao.csv", "Região", "--Não-Ativa--",
         "Nascim_p/resid.mãe", {}),
        ("q66_por_regiao.csv", "Região", "--Não-Ativa--",
         "Nascim_p/resid.mãe", Q66),
        ("nascidos_vivos_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "Nascim_p/resid.mãe", {}),
        ("q66_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "Nascim_p/resid.mãe", Q66),
        ("q66_por_regiao_por_ano.csv", "Região", "Ano_do_nascimento",
         "Nascim_p/resid.mãe", Q66),
        ("nascidos_vivos_por_regiao_por_ano.csv", "Região", "Ano_do_nascimento",
         "Nascim_p/resid.mãe", {}),
        # Perfil do bebê com Q66
        ("q66_por_sexo.csv", "Sexo", "--Não-Ativa--", "Nascim_p/resid.mãe", Q66),
        ("q66_por_cor_raca.csv", "Cor/raça", "--Não-Ativa--",
         "Nascim_p/resid.mãe", Q66),
        ("q66_por_peso.csv", "Peso_ao_nascer", "--Não-Ativa--",
         "Nascim_p/resid.mãe", Q66),
        ("q66_por_idade_mae.csv", "Idade_da_mãe", "--Não-Ativa--",
         "Nascim_p/resid.mãe", Q66),
    ]
    for nome, linha, coluna, conteudo, filtros in consultas_sinasc:
        salvar(nome, consultar(sessao, URL_SINASC, arquivos_sinasc,
                               linha, coluna, conteudo, filtros))
        time.sleep(2)  # gentileza com o servidor público

    consultas_sih = [
        # Série histórica das cirurgias, por procedimento
        ("cirurgias_por_procedimento_por_ano.csv", "Procedimento",
         "Ano_processamento", "AIH_aprovadas", PROCEDIMENTOS),
        ("valor_por_ano.csv", "Ano_processamento", "--Não-Ativa--",
         "Valor_total", PROCEDIMENTOS),
        # Recorte geográfico
        ("cirurgias_por_regiao.csv", "Região", "--Não-Ativa--",
         "AIH_aprovadas", PROCEDIMENTOS),
        ("cirurgias_procedimento_por_regiao.csv", "Procedimento", "Região",
         "AIH_aprovadas", PROCEDIMENTOS),
        ("cirurgias_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "AIH_aprovadas", PROCEDIMENTOS),
        ("revisoes_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "AIH_aprovadas", {"SProcedimento": ["3389"]}),
    ]
    for nome, linha, coluna, conteudo, filtros in consultas_sih:
        salvar(nome, consultar(sessao, URL_SIH, arquivos_sih,
                               linha, coluna, conteudo, filtros))
        time.sleep(2)


if __name__ == "__main__":
    main()
