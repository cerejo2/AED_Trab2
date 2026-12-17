"""
Gera os gráficos e as tabelas do relatório a partir de benchmark_results.csv
e da pasta galeria/ (ambos criados por "make benchmark" em src/).

Uso (na pasta analise/):  python graficos.py
Saída: ../relatorio/figuras/*.png e tabelas.md
"""

import csv
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(AQUI, "..", "relatorio", "figuras")
os.makedirs(FIG, exist_ok=True)

AZUL, LARANJA, CINZA, VERDE = "#1f6fb4", "#e07b16", "#8a8a8a", "#3a9d5d"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False})


def ler_csv():
    with open(os.path.join(AQUI, "benchmark_results.csv"), encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        for k in ("V", "E", "IsWeighted", "IsDigraph", "SubsetsGenerated",
                  "DominanceChecks", "VertexChecks", "NeighborChecks",
                  "SolutionsFound", "OptSize"):
            r[k] = int(r[k])
        for k in ("TimeMS", "EdgeProb", "OptWeight"):
            r[k] = float(r[k])
    return linhas


dados = ler_csv()
e1 = [r for r in dados if r["Topology"] == "E1_ER"]
e1_mds = [r for r in e1 if not r["IsWeighted"]]
e1_mwds = [r for r in e1 if r["IsWeighted"]]


# ---------------------------------------------------------------------------
# Modelo T(V) = c * 2^V * (V + 2E): a análise formal diz que cada um dos 2^V
# subconjuntos custa, no pior caso, uma passagem pelos V vértices e pelos 2E
# arcos. A constante c sai dos ensaios com V >= 14 (mediana das razões).
# ---------------------------------------------------------------------------
def custo(r):
    return 2 ** r["V"] * (r["V"] + 2 * r["E"])


def constante(rs):
    razoes = sorted(r["TimeMS"] / custo(r) for r in rs if r["V"] >= 14)
    return razoes[len(razoes) // 2]


c_mds, c_mwds = constante(e1_mds), constante(e1_mwds)

# --- Figura: tempo em função de V -------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.7))
vs = [r["V"] for r in e1_mds]
a1.semilogy(vs, [r["TimeMS"] for r in e1_mds], "o-", color=AZUL, label="MDS (medido)")
a1.semilogy(vs, [r["TimeMS"] for r in e1_mwds], "s-", color=LARANJA, label="MWDS (medido)")
a1.semilogy(vs, [c_mds * custo(r) for r in e1_mds], "--", color=CINZA,
            label=r"modelo $c\cdot 2^V(V+2E)$")
a1.set_xlabel("V (número de vértices)")
a1.set_ylabel("tempo (ms, escala log)")
a1.set_title("(a) Tempo de CPU")
a1.legend(frameon=False, fontsize=7.5)

a2.semilogy(vs, [r["SubsetsGenerated"] for r in e1_mds], "o-", color=AZUL,
            label="subconjuntos = verificações")
a2.semilogy(vs, [r["VertexChecks"] for r in e1_mds], "^-", color=VERDE,
            label="vértices verificados")
a2.semilogy(vs, [r["NeighborChecks"] for r in e1_mds], "v-", color=LARANJA,
            label="vizinhos consultados")
a2.semilogy(vs, [r["V"] * 2 ** r["V"] for r in e1_mds], ":", color=CINZA,
            label=r"$V\cdot 2^V$ (pior caso)")
a2.set_xlabel("V (número de vértices)")
a2.set_title("(b) Contadores (MDS)")
a2.legend(frameon=False, fontsize=7.5)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_crescimento.png"), dpi=200)
plt.close(fig)

# --- Figura: efeito da densidade --------------------------------------------
e2 = [r for r in dados if r["Topology"] == "E2_ER"]
e2_mds = [r for r in e2 if not r["IsWeighted"]]
e2_mwds = [r for r in e2 if r["IsWeighted"]]
ps = [r["EdgeProb"] for r in e2_mds]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.5))
a1.plot(ps, [r["TimeMS"] for r in e2_mds], "o-", color=AZUL, label="MDS")
a1.plot(ps, [r["TimeMS"] for r in e2_mwds], "s-", color=LARANJA, label="MWDS")
a1.set_xlabel("probabilidade de aresta p")
a1.set_ylabel("tempo (ms)")
a1.set_title("(a) Tempo com V = 16")
a1.legend(frameon=False)
a2.plot(ps, [r["OptSize"] for r in e2_mds], "o-", color=AZUL, label="|D| ótimo (MDS)")
a2.plot(ps, [r["OptSize"] for r in e2_mwds], "s-", color=LARANJA, label="|D| do MWDS")
a2.set_xlabel("probabilidade de aresta p")
a2.set_ylabel("vértices no conjunto")
a2.set_title("(b) Tamanho da solução e % de dominantes")
b2 = a2.twinx()
b2.spines["top"].set_visible(False)
b2.plot(ps, [100 * r["SolutionsFound"] / r["SubsetsGenerated"] for r in e2_mds], "d--",
        color=VERDE, label="% de subconjuntos dominantes")
b2.set_ylabel("% dominantes", color=VERDE)
l1, n1 = a2.get_legend_handles_labels()
l2, n2 = b2.get_legend_handles_labels()
a2.legend(l1 + l2, n1 + n2, frameon=False, fontsize=7, loc="center", bbox_to_anchor=(0.76, 0.42))
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_densidade.png"), dpi=200)
plt.close(fig)


# --- Figura: galeria de grafos com V = 10 -------------------------------------
def ler_grafo(nome):
    pesos, arestas = {}, []
    with open(os.path.join(AQUI, "galeria", nome + ".txt")) as f:
        n = int(f.readline().split()[0])
        for linha in f:
            p = linha.split()
            if p[0] == "V":
                pesos[int(p[1])] = float(p[2])
            else:
                arestas.append((int(p[0]), int(p[1])))
    return n, pesos, arestas


def posicoes(nome, n):
    if nome == "estrela":
        pos = {0: (0, 0)}
        for v in range(1, n):
            a = 2 * math.pi * (v - 1) / (n - 1)
            pos[v] = (math.cos(a), math.sin(a))
        return pos
    if nome == "caminho":
        # caminho em "S": 0..4 na linha de cima, 5..9 na de baixo, da direita para a esquerda
        return {v: (v if v < 5 else 9 - v, 0 if v < 5 else -1) for v in range(n)}
    if nome == "grelha":
        return {v: (v % 5, -(v // 5)) for v in range(n)}
    return {v: (math.cos(2 * math.pi * v / n), math.sin(2 * math.pi * v / n)) for v in range(n)}


solucoes = {}
with open(os.path.join(AQUI, "galeria", "solucoes.txt")) as f:
    for linha in f:
        nome, mds, mwds = linha.strip().split(";")
        solucoes[nome] = ([int(x) for x in mds.split()], [int(x) for x in mwds.split()])

nomes = ["estrela", "caminho", "ciclo", "grelha", "er"]
titulos = ["Estrela", "Caminho", "Ciclo", "Grelha 2×5", "Aleatório (p = 0,3)"]
fig, eixos = plt.subplots(2, 5, figsize=(7.4, 3.2))
for col, nome in enumerate(nomes):
    n, pesos, arestas = ler_grafo(nome)
    pos = posicoes(nome, n)
    for lin, (conj, cor, rotulo) in enumerate([(solucoes[nome][0], AZUL, "MDS"),
                                               (solucoes[nome][1], LARANJA, "MWDS")]):
        ax = eixos[lin][col]
        for u, v in arestas:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="#bbbbbb", lw=0.9, zorder=1)
        for v in range(n):
            dentro = v in conj
            ax.scatter(*pos[v], s=120, zorder=2, color=cor if dentro else "white",
                       edgecolors=cor if dentro else "#777777", linewidths=1.0)
            ax.text(pos[v][0], pos[v][1], str(int(pesos[v])) if lin == 1 else str(v),
                    ha="center", va="center", fontsize=5.5, zorder=3,
                    color="white" if dentro else "black")
        peso = sum(pesos[v] for v in conj)
        ax.set_title(f"{titulos[col]}\n{rotulo}: |D| = {len(conj)}, peso {peso:.0f}"
                     if lin == 0 else f"{rotulo}: |D| = {len(conj)}, peso {peso:.0f}",
                     fontsize=7)
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        # pontos invisíveis nos cantos, para os círculos não ficarem cortados
        ax.plot([min(xs) - 0.45, max(xs) + 0.45], [min(ys) - 0.45, max(ys) + 0.45], alpha=0)
        ax.set_aspect("equal", adjustable="datalim")
        ax.axis("off")
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(FIG, "fig_galeria.png"), dpi=220)
plt.close(fig)

# --- Tabelas ------------------------------------------------------------------
out = []
out.append("E1 (ER p = 0,25)\n\n| V | E | tempo MDS (ms) | tempo MWDS (ms) | razão T(V)/T(V-2) | vértices por verificação | vizinhos por verificação |\n|---:|---:|---:|---:|---:|---:|---:|")
ant = None
for r, w in zip(e1_mds, e1_mwds):
    razao = f"{r['TimeMS'] / ant:.1f}" if ant and ant > 0.05 else "–"
    out.append(f"| {r['V']} | {r['E']} | {r['TimeMS']:.2f} | {w['TimeMS']:.2f} | {razao} | "
               f"{r['VertexChecks'] / r['DominanceChecks']:.2f} | {r['NeighborChecks'] / r['DominanceChecks']:.2f} |")
    ant = r["TimeMS"]

out.append(f"\nc_mds = {c_mds:.3e} ms, c_mwds = {c_mwds:.3e} ms")
out.append("\nPrevisão (p = 0,25, E = p·V(V-1)/2)\n\n| V | tempo previsto MDS |\n|---:|---:|")
for v in (24, 26, 28, 30, 35, 40, 50, 64):
    e = 0.25 * v * (v - 1) / 2
    ms = c_mds * 2 ** v * (v + 2 * e)
    s = ms / 1000
    if s < 120:
        txt = f"{s:.1f} s"
    elif s < 2 * 3600:
        txt = f"{s / 60:.0f} min"
    elif s < 2 * 86400:
        txt = f"{s / 3600:.1f} h"
    elif s < 2 * 365 * 86400:
        txt = f"{s / 86400:.0f} dias"
    else:
        txt = f"{s / (365 * 86400):.3g} anos"
    out.append(f"| {v} | {txt} |")

out.append("\nE2 (V = 16)\n\n| p | E | tempo MDS | tempo MWDS | |D| MDS | peso MDS | |D| MWDS | peso MWDS | soluções | vizinhos/verif |\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for r, w in zip(e2_mds, e2_mwds):
    out.append(f"| {r['EdgeProb']:.2f} | {r['E']} | {r['TimeMS']:.2f} | {w['TimeMS']:.2f} | {r['OptSize']} | {r['OptWeight']:.1f} | "
               f"{w['OptSize']} | {w['OptWeight']:.1f} | {r['SolutionsFound']} | {r['NeighborChecks'] / r['DominanceChecks']:.2f} |")

for tag in ("E3", "E4"):
    out.append(f"\n{tag}\n\n| topologia | modo | pesado | E | tempo (ms) | |D| | peso | soluções | vértices/verif |\n|---|---|---|---:|---:|---:|---:|---:|---:|")
    for r in dados:
        if r["Topology"].startswith(tag):
            out.append(f"| {r['Topology'][3:]} | {r['DomMode']} | {r['IsWeighted']} | {r['E']} | {r['TimeMS']:.2f} | "
                       f"{r['OptSize']} | {r['OptWeight']:.1f} | {r['SolutionsFound']} | {r['VertexChecks'] / r['DominanceChecks']:.2f} |")

with open(os.path.join(AQUI, "tabelas.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print("\n".join(out))
