"""Gera os gráficos do painel Pé Torto em Números a partir dos CSVs de dados/.

Uso:  python3 gerar_graficos.py
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

PASTA = Path(__file__).parent
DADOS = PASTA / "dados"
GRAFICOS = PASTA / "graficos"

# Paleta do painel: verde-petróleo, coral, âmbar e azul
VERDE = "#14665a"
VERDE_CLARO = "#2a9d8f"
CORAL = "#e4572e"
AMBAR = "#f2a541"
AZUL = "#1f5c78"
CINZA = "#8a94a6"
TINTA = "#1c2430"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": TINTA,
    "axes.edgecolor": "#d7dde5",
    "axes.labelcolor": TINTA,
    "xtick.color": "#55606e",
    "ytick.color": "#55606e",
    "axes.grid": True,
    "grid.color": "#e6ebf0",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 200,
})

milhar = FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "."))


def ler(nome: str) -> list[list[str]]:
    with (DADOS / nome).open(encoding="utf-8") as arquivo:
        return list(csv.reader(arquivo))


def numero(texto: str) -> float:
    return float(texto.replace(".", "").replace(",", "."))


def salvar(figura, nome: str) -> None:
    GRAFICOS.mkdir(exist_ok=True)
    figura.tight_layout()
    figura.savefig(GRAFICOS / nome, bbox_inches="tight")
    plt.close(figura)
    print(nome)


def grafico_nascimentos() -> None:
    linhas = ler("taxas_por_ano.csv")[1:]
    anos = [int(l[0]) for l in linhas]
    registros = [int(l[2]) for l in linhas]
    taxa = [float(l[3]) for l in linhas]

    figura, eixo = plt.subplots(figsize=(9, 4.2))
    eixo.bar(anos, registros, color=VERDE_CLARO, width=0.72,
             label="Bebês registrados com deformidade congênita dos pés (Q66)")
    for ano, valor in zip(anos, registros):
        eixo.annotate(f"{valor:,}".replace(",", "."),
                      (ano, valor), textcoords="offset points",
                      xytext=(0, 4), ha="center", fontsize=8, color="#55606e")
    eixo.set_ylim(0, max(registros) * 1.22)
    eixo.set_ylabel("Registros por ano")
    eixo.set_xticks(anos)
    eixo.tick_params(axis="x", rotation=45)
    eixo.yaxis.set_major_formatter(milhar)
    eixo.grid(axis="x", visible=False)

    eixo2 = eixo.twinx()
    eixo2.plot(anos, taxa, color=CORAL, linewidth=2.6, marker="o",
               markersize=5, label="Proporção por 1.000 nascidos vivos")
    eixo2.axhline(1.18, color=CINZA, linestyle="--", linewidth=1.4)
    eixo2.annotate("prevalência global estimada: 1,18 por 1.000",
                   (2015, 1.18), textcoords="offset points", xytext=(2, 6),
                   fontsize=8.5, color="#55606e")
    eixo2.set_ylim(0.6, 1.55)
    eixo2.set_ylabel("Q66 por 1.000 nascidos vivos")
    eixo2.grid(visible=False)

    eixo.set_title("Quase 2.700 bebês por ano nascem com deformidade congênita dos pés",
                   loc="left", fontsize=13, fontweight="bold")
    linhas_legenda = eixo.get_legend_handles_labels()[0] + \
        eixo2.get_legend_handles_labels()[0]
    rotulos = eixo.get_legend_handles_labels()[1] + \
        eixo2.get_legend_handles_labels()[1]
    eixo.legend(linhas_legenda, rotulos, loc="upper left", fontsize=8.5,
                frameon=False)
    salvar(figura, "nascimentos_q66.png")


def grafico_cirurgias() -> None:
    linhas = ler("cirurgias_por_procedimento_por_ano.csv")
    anos = [int(a) for a in linhas[0][1:-1]]
    series = {}
    for linha in linhas[1:-1]:
        if "REVISAO" in linha[0]:
            series["revisao"] = [numero(v) for v in linha[1:-1]]
        elif "INVETERADO" in linha[0]:
            series["inveterado"] = [numero(v) for v in linha[1:-1]]
        else:
            series["tratamento"] = [numero(v) for v in linha[1:-1]]
    total = [numero(v) for v in linhas[-1][1:-1]]

    figura, eixo = plt.subplots(figsize=(9, 4.4))
    eixo.axvspan(2019.6, 2021.4, color=AMBAR, alpha=0.13, zorder=0)
    eixo.annotate("pandemia", (2020.5, max(total) * 1.02), ha="center",
                  fontsize=8.5, color="#8a5a12")
    base = [0] * len(anos)
    for chave, rotulo, cor in [
        ("tratamento", "Tratamento cirúrgico do pé torto", VERDE),
        ("revisao", "Revisão cirúrgica (recidiva)", CORAL),
        ("inveterado", "Pé torto inveterado (tratamento tardio)", AMBAR),
    ]:
        eixo.bar(anos, series[chave], bottom=base, color=cor, width=0.72,
                 label=rotulo)
        base = [b + v for b, v in zip(base, series[chave])]
    for ano, valor in zip(anos, total):
        eixo.annotate(f"{int(valor):,}".replace(",", "."),
                      (ano, valor), textcoords="offset points",
                      xytext=(0, 4), ha="center", fontsize=8, color="#55606e")
    eixo.set_ylim(0, max(total) * 1.18)
    eixo.set_ylabel("Internações (AIH aprovadas)")
    eixo.set_xticks(anos)
    eixo.tick_params(axis="x", rotation=45)
    eixo.yaxis.set_major_formatter(milhar)
    eixo.grid(axis="x", visible=False)
    eixo.set_title("Cirurgias de pé torto no SUS: a revisão é a parte que cresce",
                   loc="left", fontsize=13, fontweight="bold")
    eixo.legend(loc="lower left", fontsize=8.5, frameon=False)
    salvar(figura, "cirurgias_por_ano.png")


def grafico_revisoes() -> None:
    linhas = ler("cirurgias_por_procedimento_por_ano.csv")
    anos = [int(a) for a in linhas[0][1:-1]]
    revisao = [numero(v) for v in
               [l for l in linhas if "REVISAO" in l[0]][0][1:-1]]
    total = [numero(v) for v in linhas[-1][1:-1]]
    participacao = [r / t * 100 for r, t in zip(revisao, total)]

    figura, eixo = plt.subplots(figsize=(9, 4.2))
    eixo.fill_between(anos, participacao, color=CORAL, alpha=0.14)
    eixo.plot(anos, participacao, color=CORAL, linewidth=2.8, marker="o",
              markersize=5)
    for ano, valor in zip(anos, participacao):
        eixo.annotate(f"{valor:.1f}%".replace(".", ","),
                      (ano, valor), textcoords="offset points",
                      xytext=(0, 8), ha="center", fontsize=8.5,
                      color="#a83a14", fontweight="bold")
    eixo.set_ylim(0, max(participacao) * 1.3)
    eixo.set_ylabel("Revisões (% das cirurgias de pé torto)")
    eixo.set_xticks(anos)
    eixo.tick_params(axis="x", rotation=45)
    eixo.grid(axis="x", visible=False)
    eixo.set_title("De 8,6% para 16,7%: a recidiva dobrou de peso em dez anos",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "revisoes_participacao.png")


def grafico_regioes() -> None:
    linhas = ler("taxas_por_regiao.csv")[1:]
    nomes = [l[0].replace("Região ", "") for l in linhas]
    razao = [float(l[5]) for l in linhas]
    ordem = sorted(range(len(nomes)), key=lambda i: razao[i])
    nomes = [nomes[i] for i in ordem]
    razao = [razao[i] for i in ordem]

    figura, eixo = plt.subplots(figsize=(9, 3.8))
    cores = [CORAL if v >= 100 else VERDE_CLARO for v in razao]
    eixo.barh(nomes, razao, color=cores, height=0.62)
    eixo.axvline(103.7, color=CINZA, linestyle="--", linewidth=1.4)
    eixo.annotate("Brasil: 103,7", (103.7, len(nomes) - 0.4),
                  textcoords="offset points", xytext=(6, 0),
                  fontsize=8.5, color="#55606e")
    for nome, valor in zip(nomes, razao):
        eixo.annotate(f"{valor:.1f}".replace(".", ","),
                      (valor, nome), textcoords="offset points",
                      xytext=(6, -3), fontsize=9, fontweight="bold",
                      color=TINTA)
    eixo.set_xlim(0, max(razao) * 1.22)
    eixo.set_xlabel("Cirurgias de pé torto por 100 bebês registrados com Q66 (2015–2025)")
    eixo.grid(axis="y", visible=False)
    eixo.set_title("Onde se opera mais, e onde se opera menos, para cada bebê registrado",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "razao_por_regiao.png")


def grafico_estados() -> None:
    linhas = ler("taxas_por_uf.csv")[1:]
    nomes = [l[0] for l in linhas]
    taxa = [float(l[3]) for l in linhas]
    ordem = sorted(range(len(nomes)), key=lambda i: taxa[i])
    nomes = [nomes[i] for i in ordem]
    taxa = [taxa[i] for i in ordem]

    figura, eixo = plt.subplots(figsize=(9, 7.2))
    cores = [CORAL if v >= 1.18 else VERDE_CLARO for v in taxa]
    eixo.barh(nomes, taxa, color=cores, height=0.68)
    eixo.axvline(0.99, color=AZUL, linestyle="--", linewidth=1.4)
    eixo.axvline(1.18, color=CINZA, linestyle=":", linewidth=1.4)
    eixo.annotate("Brasil: 0,99", (0.99, len(nomes) - 0.6),
                  textcoords="offset points", xytext=(-4, 0), ha="right",
                  fontsize=8.5, color=AZUL)
    eixo.annotate("mundo: 1,18", (1.18, len(nomes) - 0.6),
                  textcoords="offset points", xytext=(5, 0),
                  fontsize=8.5, color="#55606e")
    for nome, valor in zip(nomes, taxa):
        eixo.annotate(f"{valor:.2f}".replace(".", ","),
                      (valor, nome), textcoords="offset points",
                      xytext=(5, -3), fontsize=8, color=TINTA)
    eixo.set_xlim(0, max(taxa) * 1.18)
    eixo.set_xlabel("Bebês registrados com deformidade congênita dos pés por 1.000 nascidos vivos (2015–2025)")
    eixo.grid(axis="y", visible=False)
    eixo.tick_params(axis="y", labelsize=9)
    eixo.set_title("Estado a estado: onde o bebê com pé torto é registrado ao nascer",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "taxas_por_uf.png")


def grafico_perfil() -> None:
    sexo = {l[0]: numero(l[1]) for l in ler("q66_por_sexo.csv")[1:]
            if l[0] != "Total"}
    total = sum(sexo.values())
    figura, eixo = plt.subplots(figsize=(9, 3.4))
    rotulos = ["Meninos", "Meninas"]
    valores = [sexo["Masc"] / total * 100, sexo["Fem"] / total * 100]
    eixo.barh(["Sexo do bebê"], [valores[0]], color=AZUL, height=0.5)
    eixo.barh(["Sexo do bebê"], [valores[1]], left=[valores[0]],
              color=AMBAR, height=0.5)
    eixo.annotate(f"Meninos {valores[0]:.1f}%".replace(".", ","),
                  (valores[0] / 2, 0), ha="center", va="center",
                  color="white", fontweight="bold", fontsize=11)
    eixo.annotate(f"Meninas {valores[1]:.1f}%".replace(".", ","),
                  (valores[0] + valores[1] / 2, 0), ha="center", va="center",
                  color=TINTA, fontweight="bold", fontsize=11)
    eixo.set_xlim(0, 100)
    eixo.set_xlabel("Percentual dos 29.687 registros de Q66 (2015–2025)")
    eixo.grid(axis="y", visible=False)
    eixo.set_title("Seis em cada dez bebês registrados são meninos",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "perfil_sexo.png")


def main() -> None:
    grafico_nascimentos()
    grafico_cirurgias()
    grafico_revisoes()
    grafico_regioes()
    grafico_estados()
    grafico_perfil()


if __name__ == "__main__":
    main()
