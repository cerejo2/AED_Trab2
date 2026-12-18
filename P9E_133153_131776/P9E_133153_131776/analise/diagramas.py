"""
Diagramas do relatório (versão do Claude):
  figuras/fig_conceitos.png   o que é dominar, out contra in, e os 8 candidatos de 0 - 1 - 2
  figuras/fluxogramas.svg     verificação (a) e procura exaustiva (b)

Uso:  python diagramas.py
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

AQUI = Path(__file__).resolve().parent
FIG = (AQUI.parent if AQUI.name == "scripts" else AQUI) / "figuras"
FIG.mkdir(exist_ok=True)

AZUL, CINZA = "#1f63a8", "#555555"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8,
    "axes.titlelocation": "left", "savefig.dpi": 300, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})
R = 0.21  # raio dos vértices


def vertice(ax, xy, nome, em_d):
    ax.add_patch(Circle(xy, R, facecolor=AZUL if em_d else "white",
                        edgecolor=AZUL if em_d else CINZA, lw=1, zorder=2))
    ax.text(*xy, nome, ha="center", va="center", fontsize=7.5, zorder=3,
            color="white" if em_d else "black")


def ligacao(ax, a, b, seta=False):
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    p = (x1 + ux * R, y1 + uy * R)
    q = (x2 - ux * R, y2 - uy * R)
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>" if seta else "-", mutation_scale=8,
                                 color="#888888", lw=1, zorder=1, shrinkA=0, shrinkB=0))


fig = plt.figure(figsize=(6.9, 1.85))
gs = fig.add_gridspec(1, 4, width_ratios=[1.3, 1, 1, 1.4], wspace=0.1, top=0.86)
titulos = []

# (a) caminho 0 - 1 - 2 - 3 - 4 com D = {1, 3}
ax = fig.add_subplot(gs[0])
pos = {v: (0.62 * v, 0) for v in range(5)}
for v in range(4):
    ligacao(ax, pos[v], pos[v + 1])
for v in range(5):
    vertice(ax, pos[v], str(v), v in (1, 3))
ax.text(1.24, -0.62, "0 e 2 são vizinhos de 1;\n4 é vizinho de 3", ha="center", va="center",
        fontsize=7)
titulos.append("(a) D = {1, 3} domina")
ax.set_xlim(-0.35, 2.83)
ax.set_ylim(-1.05, 0.75)

# (b) e (c) a mesma estrela orientada, nos dois modos
folhas = 5
centro = (0, 0)
pos = {0: centro}
for i in range(folhas):
    a = math.pi / 2 - 2 * math.pi * i / folhas
    pos[i + 1] = (0.78 * math.cos(a), 0.78 * math.sin(a))
for idx, (modo, em_d, titulo) in enumerate([
        ("OUT", {0}, "(b) Out-dominância"),
        ("IN", set(range(1, folhas + 1)), "(c) In-dominância")]):
    ax = fig.add_subplot(gs[1 + idx])
    for i in range(1, folhas + 1):
        ligacao(ax, pos[0], pos[i], seta=True)
    for v, xy in pos.items():
        vertice(ax, xy, str(v), v in em_d)
    titulos.append(titulo)
    ax.text(0, -1.2, "γ = 1: o centro\nchega a todos" if modo == "OUT" else
            "γ = 5: das folhas\nnão sai nenhum arco", ha="center", va="top", fontsize=7)
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.85, 1.0)

# (d) os 8 candidatos do caminho 0 - 1 - 2, pela ordem do contador binário
ax = fig.add_subplot(gs[3])
titulos.append("(d) Os 8 candidatos de 0 – 1 – 2")
linhas = []
for n in range(8):
    conj = [v for v in range(3) if n >> v & 1]
    dominante = 1 in conj or {0, 2} <= set(conj)
    linhas.append((format(n, "03b"), "{" + ", ".join(map(str, conj)) + "}", dominante))
y0, dy = 0.86, 0.118
ax.text(0.02, y0 + 0.02, "bits", fontsize=7, color=CINZA, transform=ax.transAxes, va="bottom")
ax.text(0.27, y0 + 0.02, "D", fontsize=7, color=CINZA, transform=ax.transAxes, va="bottom")
ax.text(0.62, y0 + 0.02, "dominante?", fontsize=7, color=CINZA, transform=ax.transAxes, va="bottom")
for i, (bits, conj, dom) in enumerate(linhas):
    y = y0 - dy * (i + 0.5)
    melhor = conj == "{1}"
    if melhor:
        ax.add_patch(plt.Rectangle((0, y - dy / 2), 1, dy, transform=ax.transAxes,
                                   facecolor="#dfe9f5", edgecolor="none", zorder=0))
    ax.text(0.02, y, bits, fontsize=7, family="DejaVu Sans Mono", va="center", transform=ax.transAxes)
    ax.text(0.27, y, conj, fontsize=7, va="center", transform=ax.transAxes)
    ax.text(0.62, y, ("sim" if dom else "não") + ("  ← MDS" if melhor else ""), fontsize=7,
            va="center", transform=ax.transAxes, color=AZUL if melhor else "black",
            fontweight="bold" if melhor else "normal")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

for a in fig.axes:
    if a is not ax:
        a.set_aspect("equal")
    a.axis("off")
for i, t in enumerate(titulos):  # títulos todos à mesma altura
    caixa_gs = gs[i].get_position(fig)
    centrado = i in (1, 2)
    fig.text((caixa_gs.x0 + caixa_gs.x1) / 2 if centrado else caixa_gs.x0, 0.97, t, fontsize=8,
             ha="center" if centrado else "left", va="top")
fig.savefig(FIG / "fig_conceitos.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# Fluxogramas em SVG. viewBox com 760 de largura: no relatório a figura ocupa
# 176 mm, por isso 11 unidades dão cerca de 7 pt.
# ---------------------------------------------------------------------------
partes = []
LETRA, ALTURA_LINHA = 11, 13.5


def texto(x, y, linhas, tamanho=LETRA, extra=""):
    y0 = y - (len(linhas) - 1) * ALTURA_LINHA / 2
    for i, linha in enumerate(linhas):
        partes.append(f'<text x="{x}" y="{y0 + i * ALTURA_LINHA + 3.8:.1f}" text-anchor="middle" '
                      f'font-size="{tamanho}" {extra}>{linha}</text>')


def caixa(x, y, w, h, linhas, cor="#ffffff", rx=6):
    partes.append(f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{rx}" '
                  f'fill="{cor}" stroke="#333" stroke-width="1.1"/>')
    texto(x, y, linhas)


def decisao(x, y, w, h, linhas):
    pts = f"{x - w / 2},{y} {x},{y - h / 2} {x + w / 2},{y} {x},{y + h / 2}"
    partes.append(f'<polygon points="{pts}" fill="#eaecf0" stroke="#333" stroke-width="1.1"/>')
    texto(x, y, linhas)


def seta(pontos, rotulo=None, onde=None):
    d = "M" + " L".join(f"{x},{y}" for x, y in pontos)
    partes.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.1" marker-end="url(#s)"/>')
    if rotulo:
        partes.append(f'<text x="{onde[0]}" y="{onde[1]}" font-size="{LETRA}" font-style="italic" '
                      f'fill="#333">{rotulo}</text>')


FIM = "#f3f4f6"
# (a) verificação ------------------------------------------------------------
X = 190
texto(X, 16, ["(a) Verificar se D é dominante"], 12, 'font-weight="bold"')
texto(X, 32, ["acaba no primeiro vértice que ninguém domina"], LETRA, 'fill="#444" font-style="italic"')
caixa(X, 56, 190, 24, ["v = primeiro vértice ativo"])
seta([(X, 68), (X, 77)])
decisao(X, 99, 220, 44, ["ainda há", "vértice v?"])
seta([(X + 110, 99), (X + 128, 99)], "não", (X + 108, 91))
caixa(X + 175, 99, 92, 24, ["devolve true"], FIM, 12)
seta([(X, 121), (X, 130)], "sim", (X + 5, 129))
decisao(X, 150, 200, 40, ["v está em D?"])
seta([(X - 100, 150), (X - 135, 150), (X - 135, 287), (X - 92, 287)], "sim", (X - 128, 143))
seta([(X, 170), (X, 179)], "não", (X + 5, 178))
caixa(X, 196, 232, 34, ["copia os vizinhos ativos de v", "(OUT: antecessores; IN: sucessores)"])
seta([(X, 213), (X, 222)])
decisao(X, 244, 220, 44, ["algum vizinho", "está em D?"])
seta([(X + 110, 244), (X + 128, 244)], "não", (X + 108, 236))
caixa(X + 175, 244, 92, 24, ["devolve false"], FIM, 12)
seta([(X, 266), (X, 275)], "sim", (X + 5, 274))
caixa(X, 287, 184, 24, ["v = próximo vértice ativo"])
seta([(X, 299), (X, 311), (X - 172, 311), (X - 172, 73), (X - 2, 73)])

# (b) procura exaustiva -----------------------------------------------------
X = 585
texto(X, 16, ["(b) Procura exaustiva (MDS e MWDS)"], 12, 'font-weight="bold"')
texto(X, 32, ["melhor: menos vértices (MDS) ou menos peso (MWDS)"], LETRA,
      'fill="#444" font-style="italic"')
caixa(X, 60, 236, 34, ["melhor = todos os vértices ativos", "candidato = { }"])
seta([(X, 77), (X, 86)])
decisao(X, 108, 220, 44, ["candidato só tem", "vértices ativos?"])
seta([(X, 130), (X, 139)], "sim", (X + 5, 138))
decisao(X, 161, 220, 44, ["candidato é", "dominante? (a)"])
seta([(X, 183), (X, 192)], "sim", (X + 5, 191))
decisao(X, 214, 220, 44, ["é melhor do que", "o melhor?"])
seta([(X, 236), (X, 245)], "sim", (X + 5, 244))
caixa(X, 257, 200, 24, ["melhor = cópia do candidato"])
seta([(X, 269), (X, 278)])
caixa(X, 295, 236, 34, ["candidato = próximo subconjunto", "(IndicesSetNextSubset)"])
seta([(X, 312), (X, 321)])
decisao(X, 343, 220, 44, ["voltou ao", "conjunto vazio?"])
seta([(X, 365), (X, 374)], "sim", (X + 5, 373))
caixa(X, 386, 120, 24, ["devolve melhor"], FIM, 12)
# os três "não" juntam-se numa linha que leva ao próximo subconjunto
seta([(X + 110, 108), (X + 150, 108), (X + 150, 295), (X + 118, 295)], "não", (X + 113, 101))
for y in (161, 214):
    partes.append(f'<path d="M{X + 110},{y} L{X + 150},{y}" fill="none" stroke="#333" stroke-width="1.1"/>')
    partes.append(f'<text x="{X + 113}" y="{y - 7}" font-size="{LETRA}" font-style="italic" fill="#333">não</text>')
seta([(X - 110, 343), (X - 150, 343), (X - 150, 108), (X - 112, 108)], "não", (X - 140, 336))

svg = ['<svg viewBox="0 0 760 402" xmlns="http://www.w3.org/2000/svg" '
       'font-family="Arial, \'Liberation Sans\', Helvetica, sans-serif">',
       '<defs><marker id="s" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="6.5" '
       'markerHeight="6.5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>',
       '<rect width="760" height="402" fill="#fff"/>'] + partes + ["</svg>"]
(FIG / "fluxogramas.svg").write_text("\n".join(svg), encoding="utf-8")
print("figuras/fig_conceitos.png e figuras/fluxogramas.svg")
