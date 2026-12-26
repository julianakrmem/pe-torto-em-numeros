"""Calcula as taxas do painel Pé Torto em Números e salva em CSV.

Lê as tabelas de dados/ coletadas por coletar_dados.py e produz:
- taxas_por_ano.csv: nascidos vivos, registros de Q66 e proporção por
  1.000 nascidos vivos, ano a ano;
- taxas_por_uf.csv: por estado, proporção de Q66 por 1.000 nascidos
  vivos, cirurgias, razão entre cirurgias e registros de Q66 e
  participação das revisões cirúrgicas;
- taxas_por_regiao.csv: o mesmo recorte por região.

Uso:  python3 calcular_taxas.py
"""

import csv
from pathlib import Path

PASTA = Path(__file__).parent
DADOS = PASTA / "dados"


def ler(nome: str) -> list[list[str]]:
    with (DADOS / nome).open(encoding="utf-8") as arquivo:
        return list(csv.reader(arquivo))


def numero(texto: str) -> float:
    return float(texto.replace(".", "").replace(",", "."))


def mapa(nome: str) -> dict[str, float]:
    return {linha[0]: numero(linha[1]) for linha in ler(nome)[1:]
            if linha[0] != "Total"}


def salvar(nome: str, linhas: list[list]) -> None:
    with (DADOS / nome).open("w", newline="", encoding="utf-8") as arquivo:
        csv.writer(arquivo).writerows(linhas)
    print(nome, len(linhas), "linhas")


def main() -> None:
    # Série histórica
    nascidos = {int(l[0]): numero(l[1]) for l in ler("nascidos_vivos_por_ano.csv")[1:]
                if l[0].isdigit()}
    q66 = {int(l[0]): numero(l[1]) for l in ler("q66_por_ano.csv")[1:]
           if l[0].isdigit()}
    salvar("taxas_por_ano.csv",
           [["Ano", "Nascidos vivos", "Q66", "Q66 por 1.000 nascidos vivos"]]
           + [[ano, int(nascidos[ano]), int(q66[ano]),
               round(q66[ano] / nascidos[ano] * 1000, 2)]
              for ano in sorted(nascidos)])

    # Recorte geográfico
    for rotulo, arquivo_q66, arquivo_nv, arquivo_cir, arquivo_rev, destino in [
        ("Região", "q66_por_regiao.csv", "nascidos_vivos_por_regiao.csv",
         "cirurgias_por_regiao.csv", None, "taxas_por_regiao.csv"),
        ("Unidade da Federação", "q66_por_uf.csv", "nascidos_vivos_por_uf.csv",
         "cirurgias_por_uf.csv", "revisoes_por_uf.csv", "taxas_por_uf.csv"),
    ]:
        q66_local = mapa(arquivo_q66)
        nv_local = mapa(arquivo_nv)
        cir_local = mapa(arquivo_cir)
        rev_local = mapa(arquivo_rev) if arquivo_rev else {}
        linhas = [[rotulo, "Nascidos vivos", "Q66",
                   "Q66 por 1.000 nascidos vivos", "Cirurgias",
                   "Cirurgias por 100 registros de Q66",
                   "Revisões (% das cirurgias)"]]
        for local in q66_local:
            revisoes = (round(rev_local[local] / cir_local[local] * 100, 1)
                        if rev_local else "")
            linhas.append([
                local.split(" ", 1)[1],
                int(nv_local[local]),
                int(q66_local[local]),
                round(q66_local[local] / nv_local[local] * 1000, 2),
                int(cir_local[local]),
                round(cir_local[local] / q66_local[local] * 100, 1),
                revisoes,
            ])
        salvar(destino, linhas)


if __name__ == "__main__":
    main()
