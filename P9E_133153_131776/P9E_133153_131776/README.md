# AED 2026/27 · 2.º Trabalho: Grafos e Conjuntos de Vértices Dominantes

Implementação em C dos TADs **IndicesSet** e **Graph** e da procura exaustiva do conjunto dominante com menos vértices (MDS) e com menor peso (MWDS), em grafos e em grafos orientados (out-dominância e in-dominância).

| | |
|---|---|
| Autores | Rodrigo Gomes Cerejo (133153) e Bohdan Bazhaluk (131776) |
| Turma / Grupo | P9 / P9E |
| Disciplina | Algoritmos e Estruturas de Dados, 2026/27 |
| Docente | Joaquim Madeira |
| Instituição | Universidade de Aveiro, DETI |
| Entrega | 21 de dezembro de 2026 |

## Estrutura do projeto

```
src/        código (.h e .c fornecidos, os 4 ficheiros _student.c completados) e Makefile
analise/    resultados do benchmark (CSV, saída do terminal, galeria), os scripts que geram
            as figuras do relatório e estatisticas.md, com os números citados no relatório
```

O relatório e a declaração de utilização de IA são entregues à parte, em PDF.

### Ficheiros em `src/`

| Ficheiro | Origem |
|---|---|
| `*.h`, `Counters.c`, `test_*.c` | Do professor, sem alterações |
| `GraphGenerator.c` | Do professor, com uma correção em `GraphGenCycle` (ver abaixo) |
| `IndicesSet_student.c` | Completado por nós: `Invert`, `IsSubset`, `Difference` |
| `Graph_student.c` | Completado por nós: pesos e atividade dos vértices, `HasEdge`, `GetEdgeWeight`, graus |
| `GraphDominatingSets_student.c` | Completado por nós: verificação de dominância, MDS e MWDS |
| `benchmark_DominatingSets_student.c` | Ensaios E1 a E4 e galeria, a partir do modelo fornecido |
| `Makefile` | Do professor; acrescentámos a pasta `galeria/` e o modo `rapido` no `valgrind-benchmark` |

### Ficheiros em `analise/`

| Ficheiro | Conteúdo |
|---|---|
| `benchmark_results.csv`, `benchmark_output.txt` | Resultados de `make benchmark` (CSV e saída do terminal) |
| `galeria/` | Cinco grafos com V = 10 e as suas soluções, para desenhar |
| `graficos.py` | Figuras de dados do relatório e `estatisticas.md` (modelo, ajuste tempo contra contadores, correlações) |
| `diagramas.py` | Figura 1 (conceitos) e fluxogramas |
| `estatisticas.md` | Todos os números citados no relatório |

## Como compilar e executar

Precisa de Linux ou WSL com `gcc`, `make` e `valgrind`. Todos os comandos correm dentro de `src/`.

```bash
cd src

make                      # compila tudo
make tests                # corre os testes fornecidos
make valgrind             # Valgrind aos testes
make benchmark            # ensaios do relatório (cerca de 1 minuto); cria benchmark_results.csv e galeria/
make valgrind-benchmark   # Valgrind ao benchmark, com V até 14
make clean                # apaga o que foi gerado
```

Para refazer as figuras e os números do relatório (Python 3 com matplotlib):

```bash
cp src/benchmark_results.csv analise/ && cp -r src/galeria analise/
cd analise
python graficos.py        # figuras/fig_e1_e2.png, fig_contadores.png, fig_galeria.png e estatisticas.md
python diagramas.py       # figuras/fig_conceitos.png e fluxogramas.svg
```

## Testes e validação

- Passam todos os testes fornecidos: `test_IndicesSet`, `test_Graph` (8), `test_GraphGenerator` (5), `test_Counters` (2) e `test_GraphDominatingSets` (4).
- O Valgrind não dá erros nem fugas nos testes nem no benchmark.
- Os tamanhos ótimos do ensaio E3 coincidem com a teoria: caminho e ciclo com 16 vértices dão 6 (⌈16/3⌉) e a grelha 4×4 dá 4.

## Alteração ao código fornecido

Em `GraphGenCycle` (`GraphGenerator.c`), a condição `i < next` deixava de fora a aresta (V − 1, 0) nos grafos não orientados, e o ciclo saía um caminho. Mudámos a condição para só saltar a aresta repetida quando V = 2 e deixámos um comentário no código.

## Resultados principais

| Ensaio | Resultado |
|---|---|
| Crescimento, aleatório com p = 0,25 | 5,4 s com V = 24; cada 2 vértices a mais multiplicam o tempo por 3,8 a 9,2 |
| Modelo c·2<sup>V</sup>(V + 2E) | Fica a menos de 2 % do medido de V = 20 a 24; prevê 9 minutos com V = 30 e 12 dias com V = 40 |
| Tempo contra contadores | 9,6 ns por operação contada (R² = 0,996 em 27 execuções); o custo por operação sobe com o grau, de 7,8 a 13,5 ns |
| Densidade, V = 16 | De p = 0,10 para 0,90 o tempo sobe 11 vezes e γ desce de 11 para 1 |
| MWDS contra MDS | 5 a 21 % mais lento; na grelha 4×4 usa 6 vértices em vez de 4, mas pesa 87 em vez de 125 |

Medições em Ubuntu (WSL2), `gcc -O2`, Intel Core i7-13650HX. A análise completa está no relatório.

## Utilização de IA

Usámos o Claude (Anthropic) no código e no relatório. Os detalhes estão na declaração de utilização de IA, entregue com o relatório.
