# Banco de ejercicios — resolver sin ayuda

## A. PC1
A1. Cuenta las iteraciones exactas de for i in range(1,n+1), for j in range(i) y deduce Θ.
A2. Resuelve T(n)=2T(n/2)+n² con árbol de recursión.
A3. Busca 13 en [2,5,7,9,13,20,25,30]; traza búsqueda binaria de intervalo semiabierto.
A4. Calcula prefijos KMP de ABABA y ocurrencias en ABABABA.
A5. Explica por qué una poda que elimina cualquier solución parcial de coste mayor que el objetivo solo es segura si los costes futuros son no negativos.

## B. EA1
B1. Grafo dirigido 0→1,2; 1→3; 2→3,4; 3→4; 4 sin salida. Distancias BFS desde 0.
B2. Da un orden topológico y demuestra validez.
B3. Agrega 4→1; identifica SCC y grafo condensado.
B4. UFDS de 6 vértices: union(0,2),(1,3),(2,3),(4,5); find(0)==find(3)?
B5. Compara matriz y lista con V=1000,E=1500.

## C. PC2
C1. Grafo no dirigido: AB=2, AC=5, BC=1, BD=4, CD=3, AD=8. Traza Kruskal y Prim desde A.
C2. Dirigido A→B=5,A→C=2,C→B=-4,B→D=3,C→D=8. Calcula distancias desde A.
C3. Explica qué sucede al agregar B→C=1.
C4. Red S→A=4,S→B=3,A→B=2,A→T=2,B→T=4. Halla flujo y corte mínimo.
C5. Mochila capacidad 7: (2,4),(3,5),(4,8),(5,9). Construye tabla DP y recupera objetos.

## D. EB1
D1. Distingue P, NP, NP-hard, NP-completo e indecidible.
D2. Demuestra reducción Clique a Independent Set por complemento.
D3. RSA didáctico p=3,q=11,e=3. Halla d, cifra m=4 y descifra. No usar estas claves en un sistema real.
D4. Diseña proyecto de planificación de rutas, capacidad y selección de carga; elige algoritmos y justifica.
D5. Compara memoria/tiempo de Bellman-Ford, Floyd-Warshall y Johnson, e indica restricciones.
