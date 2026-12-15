# Soluciones y criterios

A1: n(n+1)/2, Θ(n²). A2: nivel k coste n²/2^k, suma geométrica Θ(n²). A3: lo=0,hi=8,m=4 (13), hi=4; m=2 (7), lo=3; m=3 (9), lo=4; retorna índice 4. A4: [0,0,1,2,3]; índices 0,2. A5: un coste negativo futuro podría reducir el parcial, así se perderían soluciones válidas.

B1: [0,1,1,2,2]. B2: 0,1,2,3,4 respeta cada flecha. B3: {1,3,4} forma ciclo; {0},{2} restantes; condensación 0→2,0→S,2→S. B4: sí; conjuntos {0,1,2,3},{4,5}. B5: matriz 1 000 000 celdas; lista O(V+E), normalmente preferible en disperso.

C1: Kruskal BC1, AB2, CD3, coste6. Prim desde A: AB2, BC1, CD3, coste6. C2: A0,B-2,C2,D1. C3: B→C→B coste -3, ciclo negativo alcanzable. C4: flujo6 (S-A-T 2, S-B-T 3, S-A-B-T 1); corte {S,A,B}→{T} capacidad6, prueba optimalidad. C5: elegir objetos 2 y 3 (pesos 3+4, valor13), o 1 y 4 (2+5, valor13). Tabla final w0…7: 0,0,4,5,8,9,12,13.

D1: P decisión polinomial; NP certificado verificable polinomial; NP-hard al menos tan difícil como todo NP; NP-completo pertenece NP y es NP-hard; indecidible sin algoritmo total correcto. D2: clique de tamaño k equivale a independiente de tamaño k en complemento; construcción O(V²). D3: n=33, φ=20, d=7, c=4³ mod33=31, 31⁷ mod33=4. Ejemplo inseguro. D4: grafo, rutas mínimas según pesos, flujo para capacidad, mochila para selección; justificar supuestos y validar. D5: Bellman O(VE) por origen y negativos sin ciclo alcanzable; Floyd O(V³), O(V²) memoria y todos pares; Johnson repondera con Bellman y usa Dijkstra por origen, adecuado disperso, no ciclos negativos. Justifica implementación y memoria de salida.

Rúbrica propia por bloque: cada ejercicio 4 puntos, 2 procedimiento, 1 resultado, 1 justificación.
