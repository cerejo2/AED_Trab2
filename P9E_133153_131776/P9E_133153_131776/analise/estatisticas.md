# Números do relatório (gerado por scripts/graficos.py)

## Modelo do pior caso T = c·2^V(V+2E), E1 com V >= 14

c (MDS) = 2.12 ns; c (MWDS) = 2.50 ns

| V | E | T medido (ms) | T modelo (ms) | erro | razão T(V)/T(V-2) | ops/candidato | V+2E | ops/(V+2E) | ns por op. |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 2 | 0.001 | 0.000 | -73 % | - | 4.4 | 8 | 0.55 | 14.3 |
| 6 | 4 | 0.003 | 0.002 | -37 % | - | 5.2 | 14 | 0.37 | 9.1 |
| 8 | 6 | 0.013 | 0.011 | -17 % | - | 6.8 | 20 | 0.34 | 7.5 |
| 10 | 7 | 0.059 | 0.052 | -12 % | - | 6.9 | 24 | 0.29 | 8.4 |
| 12 | 16 | 0.267 | 0.381 | +43 % | 4.53 | 7.0 | 44 | 0.16 | 9.3 |
| 14 | 21 | 2.456 | 1.941 | -21 % | 9.20 | 14.9 | 56 | 0.27 | 10.0 |
| 16 | 26 | 11.098 | 9.426 | -15 % | 4.52 | 17.2 | 68 | 0.25 | 9.9 |
| 18 | 33 | 41.701 | 46.573 | +12 % | 3.76 | 16.8 | 84 | 0.20 | 9.5 |
| 20 | 42 | 230.818 | 230.649 | -0 % | 5.54 | 22.9 | 104 | 0.22 | 9.6 |
| 22 | 51 | 1085.330 | 1100.018 | +1 % | 4.70 | 27.0 | 124 | 0.22 | 9.6 |
| 24 | 64 | 5389.687 | 5393.639 | +0 % | 4.97 | 33.3 | 152 | 0.22 | 9.6 |

Previsão do modelo (p = 0,25, E = p·V(V-1)/2):

- V = 26: 27 s
- V = 28: 2 min
- V = 30: 9 min
- V = 35: 6.7 h
- V = 40: 12 dias

Modelo do pior caso aplicado ao E2 (V = 16):

- p = 0.10: medido 2.4 ms, modelo 3.6 ms (+51 %)
- p = 0.25: medido 11.2 ms, modelo 9.4 ms (-16 %)
- p = 0.50: medido 19.8 ms, modelo 16.6 ms (-16 %)
- p = 0.75: medido 26.5 ms, modelo 25.8 ms (-3 %)
- p = 0.90: medido 26.9 ms, modelo 29.9 ms (+11 %)

## Tempo contra operações contadas (MDS, E1 a E4, T >= 0,05 ms)

n = 27 execuções; k = 9.64 ns por operação; R² (log) = 0.9957; desvio máximo = 40 %; desvio médio absoluto = 10.6 %
Maior desvio: E3_Completo V=16 OUT (+40 %)
Só com T >= 1 ms: n = 25, desvio máximo = 40 %

## MWDS contra MDS (pares com T >= 1 ms)

n = 17; tempo extra do MWDS: 5 a 21 %; r(extra, conjuntos dominantes) = 0.9995; 43 a 510 ns por conjunto dominante

## Procura por tamanho crescente (máximo de candidatos até ao 1.º dominante)

| ensaio | V | p | gama | 2^V | por tamanho (máx.) | redução |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 12 | 0.25 | 4 | 4096 | 794 | 5× |
| E1 | 14 | 0.25 | 4 | 16384 | 1471 | 11× |
| E1 | 16 | 0.25 | 4 | 65536 | 2517 | 26× |
| E1 | 18 | 0.25 | 4 | 262144 | 4048 | 65× |
| E1 | 20 | 0.25 | 5 | 1048576 | 21700 | 48× |
| E1 | 22 | 0.25 | 4 | 4194304 | 9109 | 460× |
| E1 | 24 | 0.25 | 5 | 16777216 | 55455 | 303× |
| E2 | 16 | 0.10 | 11 | 65536 | 63019 | 1× |
| E2 | 16 | 0.25 | 4 | 65536 | 2517 | 26× |
| E2 | 16 | 0.50 | 2 | 65536 | 137 | 478× |
| E2 | 16 | 0.75 | 2 | 65536 | 137 | 478× |
| E2 | 16 | 0.90 | 1 | 65536 | 17 | 3855× |
