"""
Gráficos e números do relatório (versão do Claude).

Lê benchmark_results.csv e galeria/ (criados por "make benchmark" em src/ e copiados
para analise/) e escreve em figuras/:
  fig_e1_e2.png         E1: tempo e modelo; E2: % de dominantes e gama
  fig_contadores.png    tempo contra contadores (E1 a E4) e custo por operação
  fig_galeria.png       soluções em grafos com V = 10 (extra, fora do PDF)
e estatisticas.md, com todos os números citados no relatório.

Uso:  python graficos.py
Precisa de Python 3 com matplotlib.
"""

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

AQUI = Path(__file__).resolve().parent
# Os dados podem estar ao lado do script (ZIP de entrega: analise/) ou em ../../analise
# (pasta versao_claude/scripts/ do projeto).
ANALISE = next((d for d in (AQUI, AQUI.parent / "analise", AQUI.parent.parent / "analise")
                if (d / "benchmark_results.csv").exists()), None)
if ANALISE is None:
    raise SystemExit("Não encontrei benchmark_results.csv (corram primeiro 'make benchmark' em src/).")
BASE = AQUI.parent if AQUI.name == "scripts" else AQUI
FIG = BASE / "figuras"
FIG.mkdir(exist_ok=True)

LARGURA = 6.9  # polegadas: a largura do texto no A4 do relatório (176 mm)
AZUL, LARANJA, VERDE, CINZA = "#1f63a8", "#c45a00", "#2e7d4f", "#6b6b6b"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.titlesize": 9, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.titlelocation": "left", "axes.titleweight": "normal",
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "axes.formatter.use_locale": False,
})


def virgula(x, casas=1):
    """Número em português: vírgula decimal e espaço nos milhares."""
    s = f"{x:,.{casas}f}"
    return s.replace(",", " ").replace(".", ",")


def ler_csv():
    with open(ANALISE / "benchmark_results.csv", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        for k in ("V", "E", "IsWeighted", "IsDigraph", "SubsetsGenerated",
                  "DominanceChecks", "VertexChecks", "NeighborChecks",
                  "SolutionsFound", "OptSize"):
            r[k] = int(r[k])
        for k in ("TimeMS", "EdgeProb", "OptWeight"):
            r[k] = float(r[k])
        r["ops"] = r["VertexChecks"] + r["NeighborChecks"]   # trabalho contado
    return linhas


def ajuste_pela_origem(xs, ys):
    """y = k·x pelos mínimos quadrados; devolve k e o R² em escala log."""
    k = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
    lx = [math.log10(y) for y in ys]
    ly = [math.log10(k * x) for x in xs]
    media = sum(lx) / len(lx)
    ss_res = sum((a - b) ** 2 for a, b in zip(lx, ly))
    ss_tot = sum((a - media) ** 2 for a in lx)
    return k, 1 - ss_res / ss_tot


def pearson(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / math.sqrt(sxx * syy)


def candidatos_por_tamanho(v, gama):
    """Máximo de candidatos se a procura fosse por tamanho crescente e parasse no 1.º dominante."""
    return sum(math.comb(v, k) for k in range(gama + 1))


dados = ler_csv()
mds = [r for r in dados if not r["IsWeighted"] and r["Topology"] != "ER_Demo_V10"]
e1 = [r for r in dados if r["Topology"] == "E1_ER"]
e1_mds = [r for r in e1 if not r["IsWeighted"]]
e1_mwds = [r for r in e1 if r["IsWeighted"]]
e2 = [r for r in dados if r["Topology"] == "E2_ER"]
e2_mds = [r for r in e2 if not r["IsWeighted"]]
e2_mwds = [r for r in e2 if r["IsWeighted"]]
num = []  # linhas de estatisticas.md

# ---------------------------------------------------------------------------
# 1. Modelo do pior caso, c·2^V(V + 2E), ajustado ao E1 com V >= 14 (mediana)
# ---------------------------------------------------------------------------
def pior(r):
    return 2 ** r["V"] * (r["V"] + 2 * r["E"])


def mediana(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


c_mds = mediana([r["TimeMS"] / pior(r) for r in e1_mds if r["V"] >= 14])
c_mwds = mediana([r["TimeMS"] / pior(r) for r in e1_mwds if r["V"] >= 14])
num.append("## Modelo do pior caso T = c·2^V(V+2E), E1 com V >= 14\n")
num.append(f"c (MDS) = {c_mds * 1e6:.2f} ns; c (MWDS) = {c_mwds * 1e6:.2f} ns\n")
num.append("| V | E | T medido (ms) | T modelo (ms) | erro | razão T(V)/T(V-2) | "
           "ops/candidato | V+2E | ops/(V+2E) | ns por op. |")
num.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
ant = None
for r in e1_mds:
    mod = c_mds * pior(r)
    opc = r["ops"] / r["SubsetsGenerated"]
    razao = f"{r['TimeMS'] / ant:.2f}" if ant and ant >= 0.05 else "-"
    ns = r["TimeMS"] * 1e6 / r["ops"]
    num.append(f"| {r['V']} | {r['E']} | {r['TimeMS']:.3f} | {mod:.3f} | "
               f"{100 * (mod - r['TimeMS']) / r['TimeMS']:+.0f} % | {razao} | {opc:.1f} | "
               f"{r['V'] + 2 * r['E']} | {opc / (r['V'] + 2 * r['E']):.2f} | {ns:.1f} |")
    ant = r["TimeMS"]
num.append("\nPrevisão do modelo (p = 0,25, E = p·V(V-1)/2):\n")
for v in (26, 28, 30, 35, 40):
    e = 0.25 * v * (v - 1) / 2
    s = c_mds * 2 ** v * (v + 2 * e) / 1000
    txt = (f"{s:.0f} s" if s < 120 else f"{s / 60:.0f} min" if s < 7200
           else f"{s / 3600:.1f} h" if s < 172800 else f"{s / 86400:.0f} dias")
    num.append(f"- V = {v}: {txt}")

# O mesmo modelo aplicado ao E2 (densidade), para ver onde falha
num.append("\nModelo do pior caso aplicado ao E2 (V = 16):\n")
for r in e2_mds:
    mod = c_mds * pior(r)
    num.append(f"- p = {r['EdgeProb']:.2f}: medido {r['TimeMS']:.1f} ms, modelo {mod:.1f} ms "
               f"({100 * (mod - r['TimeMS']) / r['TimeMS']:+.0f} %)")

# ---------------------------------------------------------------------------
# 2. Tempo contra trabalho contado: T = k·(VertexChecks + NeighborChecks)
#    Pontos com tempo >= 0,05 ms (abaixo disso o relógio não tem resolução)
# ---------------------------------------------------------------------------
validos = [r for r in mds if r["TimeMS"] >= 0.05]
k, r2 = ajuste_pela_origem([r["ops"] for r in validos], [r["TimeMS"] for r in validos])
desvios = [r["TimeMS"] / (k * r["ops"]) - 1 for r in validos]
num.append("\n## Tempo contra operações contadas (MDS, E1 a E4, T >= 0,05 ms)\n")
num.append(f"n = {len(validos)} execuções; k = {k * 1e6:.2f} ns por operação; "
           f"R² (log) = {r2:.4f}; desvio máximo = {100 * max(map(abs, desvios)):.0f} %; "
           f"desvio médio absoluto = {100 * sum(map(abs, desvios)) / len(desvios):.1f} %")
pior_ponto = max(validos, key=lambda r: abs(r["TimeMS"] / (k * r["ops"]) - 1))
num.append(f"Maior desvio: {pior_ponto['Topology']} V={pior_ponto['V']} {pior_ponto['DomMode']} "
           f"({100 * (pior_ponto['TimeMS'] / (k * pior_ponto['ops']) - 1):+.0f} %)")
grandes = [r for r in validos if r["TimeMS"] >= 1]
dg = [r["TimeMS"] / (k * r["ops"]) - 1 for r in grandes]
num.append(f"Só com T >= 1 ms: n = {len(grandes)}, desvio máximo = {100 * max(map(abs, dg)):.0f} %")

# Custo extra do MWDS contra o número de conjuntos dominantes encontrados
pares = []
for w in dados:
    if not w["IsWeighted"]:
        continue
    for m in dados:
        if (not m["IsWeighted"] and m["Topology"] == w["Topology"] and m["V"] == w["V"]
                and m["EdgeProb"] == w["EdgeProb"] and m["DomMode"] == w["DomMode"]):
            if w["TimeMS"] >= 1:
                pares.append((w["SolutionsFound"], w["TimeMS"] - m["TimeMS"],
                              100 * (w["TimeMS"] / m["TimeMS"] - 1)))
            break
rp = pearson([a for a, _, _ in pares], [b for _, b, _ in pares])
ns_sol = [b * 1e6 / a for a, b, _ in pares]
num.append("\n## MWDS contra MDS (pares com T >= 1 ms)\n")
num.append(f"n = {len(pares)}; tempo extra do MWDS: {min(p for *_, p in pares):.0f} a "
           f"{max(p for *_, p in pares):.0f} %; r(extra, conjuntos dominantes) = {rp:.4f}; "
           f"{min(ns_sol):.0f} a {max(ns_sol):.0f} ns por conjunto dominante")

# ---------------------------------------------------------------------------
# 3. Quanto pouparia uma procura por tamanho crescente (só MDS)
# ---------------------------------------------------------------------------
num.append("\n## Procura por tamanho crescente (máximo de candidatos até ao 1.º dominante)\n")
num.append("| ensaio | V | p | gama | 2^V | por tamanho (máx.) | redução |")
num.append("|---|---:|---:|---:|---:|---:|---:|")
for r in e1_mds + e2_mds:
    if r["V"] < 12:
        continue
    t = candidatos_por_tamanho(r["V"], r["OptSize"])
    num.append(f"| {r['Topology'][:2]} | {r['V']} | {r['EdgeProb']:.2f} | {r['OptSize']} | "
               f"{2 ** r['V']} | {t} | {2 ** r['V'] / t:.0f}× |")

# ---------------------------------------------------------------------------
# Figura: E1 (tempo com V) e E2 (candidatos dominantes com a densidade)
# ---------------------------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(LARGURA, 2.35), gridspec_kw={"wspace": 0.32})
vs = [r["V"] for r in e1_mds]
a1.semilogy(vs, [r["TimeMS"] for r in e1_mds], "o-", color=AZUL, ms=4, lw=1.2, label="MDS")
a1.semilogy(vs, [r["TimeMS"] for r in e1_mwds], "s-", color=LARANJA, ms=3.5, lw=1.2, label="MWDS")
a1.semilogy(vs, [c_mds * pior(r) for r in e1_mds], "--", color=CINZA, lw=1,
            label=r"modelo $c\cdot 2^V(V+2E)$")
a1.set_xlabel("número de vértices V")
a1.set_ylabel("tempo (ms)")
a1.set_title("(a) E1: tempo e modelo (p = 0,25)")
a1.set_xticks(range(4, 25, 4))
a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
    lambda y, _: {1e-3: "0,001", 1e-2: "0,01", 1e-1: "0,1", 1: "1", 10: "10",
                  100: "100", 1e3: "1 000", 1e4: "10 000"}.get(y, "")))
a1.legend(loc="upper left")
a1.margins(x=0.04)

ps = [r["EdgeProb"] for r in e2_mds]
pct = [100 * r["SolutionsFound"] / r["SubsetsGenerated"] for r in e2_mds]
a2.plot(ps, pct, "D-", color=VERDE, ms=4, lw=1.2)
desvio = {0.10: (8, 3, "left"), 0.25: (7, -9, "left"), 0.50: (7, -9, "left"),
          0.75: (0, 9, "center"), 0.90: (0, 9, "center")}
for p, y, r in zip(ps, pct, e2_mds):
    dx, dy, ha = desvio[round(p, 2)]
    a2.annotate(f"γ = {r['OptSize']}", (p, y), xytext=(dx, dy), textcoords="offset points",
                ha=ha, va="center", fontsize=7, color="black")
a2.set_xlabel("probabilidade de aresta p")
a2.set_ylabel("subconjuntos dominantes (%)")
a2.set_title("(b) E2: candidatos dominantes (V = 16)")
a2.set_ylim(-8, 112)
a2.set_yticks([0, 25, 50, 75, 100])
a2.set_xticks([0.1, 0.25, 0.5, 0.75, 0.9])
a2.set_xticklabels(["0,10", "0,25", "0,50", "0,75", "0,90"])
a2.margins(x=0.06)
fig.savefig(FIG / "fig_e1_e2.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figura: contadores contra tempo (todos os ensaios) e poda por tamanho
# ---------------------------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(LARGURA, 2.45), gridspec_kw={"wspace": 0.32})
estilos = {"E1": ("o", AZUL, "E1 (V = 10 a 24)"), "E2": ("s", LARANJA, "E2 (densidade)"),
           "E3": ("^", VERDE, "E3 (topologias)"), "E4": ("D", "#7b3fa0", "E4 (orientados)")}
for tag, (mk, cor, nome) in estilos.items():
    rs = [r for r in validos if r["Topology"].startswith(tag)]
    a1.loglog([r["ops"] for r in rs], [r["TimeMS"] for r in rs], mk, color=cor, ms=4,
              mfc="none" if tag in ("E3", "E4") else cor, mew=1, label=nome, zorder=3)
xs = [min(r["ops"] for r in validos) * 0.7, max(r["ops"] for r in validos) * 1.4]
a1.loglog(xs, [k * x for x in xs], "-", color=CINZA, lw=1, zorder=2)
a1.text(0.97, 0.05, f"reta: {virgula(k * 1e6)} ns por operação\nR² = {r2:.4f}".replace(".", ","),
        transform=a1.transAxes, ha="right", va="bottom", fontsize=7, color="black")
a1.set_xlabel("operações contadas (vértices + vizinhos)")
a1.set_ylabel("tempo (ms)")
a1.set_title("(a) Tempo contra contadores")
a1.legend(loc="upper left", handletextpad=0.3, borderaxespad=0.2)
a1.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
    lambda x, _: {1e4: "10k", 1e5: "100k", 1e6: "1M", 1e7: "10M", 1e8: "100M", 1e9: "1B"}.get(x, "")))
a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
    lambda y, _: {1e-2: "0,01", 1e-1: "0,1", 1: "1", 10: "10", 100: "100", 1e3: "1 000",
                  1e4: "10 000"}.get(y, "")))

def grau(r):
    """Tamanho médio da lista de vizinhos que a verificação copia (2E/V ou E/V)."""
    return (r["E"] if r["IsDigraph"] else 2 * r["E"]) / r["V"]


medidos = [r for r in validos if r["TimeMS"] >= 1]
for tag, (mk, cor, nome) in estilos.items():
    rs = [r for r in medidos if r["Topology"].startswith(tag)]
    a2.plot([grau(r) for r in rs], [r["TimeMS"] * 1e6 / r["ops"] for r in rs], mk, color=cor,
            ms=4, mfc="none" if tag in ("E3", "E4") else cor, mew=1, zorder=3)
a2.axhline(k * 1e6, color=CINZA, lw=1, ls="--", zorder=1)
a2.text(15.3, k * 1e6 - 0.25, f"média da reta em (a)", color=CINZA, fontsize=7,
        ha="right", va="top")
completo = next(r for r in medidos if r["Topology"] == "E3_Completo")
a2.annotate("grafo completo", (grau(completo), completo["TimeMS"] * 1e6 / completo["ops"]),
            xytext=(-6, 4), textcoords="offset points", ha="right", fontsize=7)
estrela_in = next(r for r in medidos if r["Topology"] == "E4_Estrela" and r["DomMode"] == "IN")
a2.annotate("estrela, IN", (grau(estrela_in), estrela_in["TimeMS"] * 1e6 / estrela_in["ops"]),
            xytext=(7, -2), textcoords="offset points", ha="left", va="center", fontsize=7)
a2.set_xlabel("vizinhos por vértice (média)")
a2.set_ylabel("ns por operação contada")
a2.set_title("(b) Custo de cada operação")
a2.set_ylim(6, 15)
a2.set_xlim(-0.5, 16.5)
a2.set_xticks([0, 3, 6, 9, 12, 15])
fig.savefig(FIG / "fig_contadores.png")
plt.close(fig)


# ---------------------------------------------------------------------------
# Figura: galeria de grafos com V = 10 (MDS em cima, MWDS em baixo)
# ---------------------------------------------------------------------------
def ler_grafo(nome):
    pesos, arestas = {}, []
    with open(ANALISE / "galeria" / f"{nome}.txt") as f:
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
            a = math.pi / 2 - 2 * math.pi * (v - 1) / (n - 1)
            pos[v] = (math.cos(a), math.sin(a))
        return pos
    if nome == "caminho":  # em "S": 0..4 em cima, 5..9 em baixo da direita para a esquerda
        return {v: (0.5 * (v if v < 5 else 9 - v) - 1, 0.45 if v < 5 else -0.45) for v in range(n)}
    if nome == "grelha":
        return {v: (0.5 * (v % 5) - 1, 0.45 - 0.9 * (v // 5)) for v in range(n)}
    return {v: (math.cos(math.pi / 2 - 2 * math.pi * v / n),
                math.sin(math.pi / 2 - 2 * math.pi * v / n)) for v in range(n)}


solucoes = {}
with open(ANALISE / "galeria" / "solucoes.txt") as f:
    for linha in f:
        if linha.strip():
            nome, a, b = linha.strip().split(";")
            solucoes[nome] = ([int(x) for x in a.split()], [int(x) for x in b.split()])

nomes = ["estrela", "caminho", "ciclo", "grelha", "er"]
titulos = ["Estrela", "Caminho", "Ciclo", "Grelha 2×5", "Aleatório (p = 0,3)"]
fig, eixos = plt.subplots(2, 5, figsize=(LARGURA, 2.9), gridspec_kw={"hspace": 0.35, "wspace": 0.18})
R = 0.17  # raio dos vértices, em unidades dos eixos
for col, nome in enumerate(nomes):
    n, pesos, arestas = ler_grafo(nome)
    pos = posicoes(nome, n)
    for lin, (conj, cor, rot) in enumerate([(solucoes[nome][0], AZUL, "MDS"),
                                            (solucoes[nome][1], LARANJA, "MWDS")]):
        ax = eixos[lin][col]
        for u, v in arestas:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="#b5b5b5", lw=0.8, zorder=1)
        for v in range(n):
            dentro = v in conj
            ax.add_patch(plt.Circle(pos[v], R, facecolor=cor if dentro else "white",
                                    edgecolor=cor if dentro else "#555555", lw=0.9, zorder=2))
            ax.text(*pos[v], str(int(pesos[v])) if lin else str(v), ha="center", va="center",
                    fontsize=7, zorder=3, color="white" if dentro else "black")
        peso = sum(pesos[v] for v in conj)
        sub = f"|D| = {len(conj)}, peso {peso:.0f}"
        ax.set_title(f"{titulos[col]}\n{sub}" if lin == 0 else sub, fontsize=7, loc="center")
        if col == 0:
            ax.text(-1.55, 0, rot, rotation=90, ha="center", va="center", fontsize=8,
                    color=cor, fontweight="bold")
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")
fig.savefig(FIG / "fig_galeria.png")
plt.close(fig)

(BASE / "estatisticas.md").write_text(
    "# Números do relatório (gerado por scripts/graficos.py)\n\n" + "\n".join(num) + "\n",
    encoding="utf-8")
print("\n".join(num))
