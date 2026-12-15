# Guía de preparación — Complejidad Algorítmica

> **Práctica:** [Laboratorios, ejercicios y soluciones](practicas/README.md).

> **Continuación:** [Manual ampliado, ejercicios y laboratorios adicionales](MANUAL-AMPLIADO.md).

Base: [SILABO.md](SILABO.md), 2026-1. Material de práctica original, no exámenes oficiales. Instala Python 3, VS Code y Jupyter o Colab. Recursos: [CP Algorithms](https://cp-algorithms.com/), [VisuAlgo](https://visualgo.net/en), [MIT 6.006](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/), [Python tutorial](https://docs.python.org/3/tutorial/). Aprende cada algoritmo en cuatro pasos: problema, invariante/corrección, traza a mano, implementación y complejidad. n=elementos, V=vértices, E=aristas.

## Parte 1 — Semanas 1–8: comportamiento asintótico, búsqueda y grafos

### 1.1 Conteo de operaciones
O es cota superior asintótica, Ω inferior, Θ ajustada. Ignoramos constantes y términos de orden menor para n grande. No confundir O con tiempo exacto ni con caso peor necesariamente. 3n²+5n+2 pertenece a Θ(n²). Memoria auxiliar excluye entrada/salida si se indica. Orden típico: 1, log n, n, n log n, n², n³, 2^n, n!.

```python
for i in range(n):
    for j in range(i):
        pass
```
Iteraciones=0+1+...+(n-1)=n(n-1)/2; Θ(n²), espacio auxiliar Θ(1). Si j se duplica dentro de cada iteración externa, Θ(n log n). Dos bucles sucesivos n y n² se suman, no multiplican. Una llamada recursiva divide n entre 2 → profundidad log₂n. T(n)=2T(n/2)+n → Θ(n log n); T(n)=T(n/2)+1 → Θ(log n); T(n)=T(n-1)+n → Θ(n²).

Ejercicios resueltos: n=64, búsqueda binaria hace como máximo 7 comparaciones de posiciones; un triángulo n=10 suma 45; 1000²=1 000 000 vs 1000 log₂1000≈9966. Para mediciones usa time.perf_counter, entradas reproducibles, varias repeticiones y misma máquina. No demostrar Big O solo con benchmarks.

### 1.2 Fuerza bruta, backtracking y cadenas
Fuerza bruta enumera todas las soluciones; backtracking construye parcialmente, poda las inválidas y deshace elección. Subconjuntos 2^n, permutaciones n!. Para búsqueda ingenua de patrón de m caracteres en texto de n, prueba cada posición O((n-m+1)m). KMP usa prefijos para evitar volver atrás y logra O(n+m); adicional para practicar coincidencia de cadenas.
```python
def subsets(a):
    result=[]
    def dfs(i,path):
        if i==len(a):
            result.append(path.copy()); return
        dfs(i+1,path)
        path.append(a[i]); dfs(i+1,path); path.pop()
    dfs(0,[])
    return result
assert len(subsets([1,2,3]))==8

def kmp(text,pattern):
    if not pattern: return list(range(len(text)+1))
    pi=[0]*len(pattern); j=0
    for i in range(1,len(pattern)):
        while j and pattern[i]!=pattern[j]: j=pi[j-1]
        if pattern[i]==pattern[j]: j+=1
        pi[i]=j
    ans=[]; j=0
    for i,ch in enumerate(text):
        while j and ch!=pattern[j]: j=pi[j-1]
        if ch==pattern[j]: j+=1
        if j==len(pattern):
            ans.append(i-j+1); j=pi[j-1]
    return ans
assert kmp("ababa","aba")==[0,2]
```
Subsets almacena O(n2^n) si se copian listas. Backtracking de N reinas: una reina por fila, rechaza columnas y diagonales ya usadas. Traza N=4 y comprueba dos soluciones. No podar por una condición que podría volverse válida después.

### 1.3 Divide y vencerás
Divide, resuelve recursivamente, combina. Búsqueda binaria requiere orden, reduce intervalo a la mitad; mergesort divide en mitades y fusiona en O(n), total O(n log n), memoria O(n). Quicksort promedio O(n log n), peor O(n²).
```python
def binary(a,x):
    lo,hi=0,len(a)-1
    while lo<=hi:
        mid=(lo+hi)//2
        if a[mid]==x: return mid
        if a[mid]<x: lo=mid+1
        else: hi=mid-1
    return -1
assert binary([1,3,5,7],5)==2
assert binary([],3)==-1
```
Ejercicio: buscar 7 en [1,3,5,7,9,11,13]. mid 3 → éxito. Buscar 8: mid 3, luego 5, luego 4, se agota.

### 1.4 Grafos, BFS y DFS
Grafo dirigido/aristas con sentido o no dirigido; ponderado o no. Lista de adyacencia O(V+E), matriz O(V²). BFS recorre por niveles (distancia mínima en aristas sin peso), DFS explora profundidad (componentes/ciclos). O(V+E) ambos con listas.
```python
from collections import deque
def bfs(g,s):
    dist={s:0}; q=deque([s])
    while q:
        u=q.popleft()
        for v in g[u]:
            if v not in dist:
                dist[v]=dist[u]+1; q.append(v)
    return dist

def dfs(g,s):
    seen=set(); stack=[s]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u); stack.extend(g[u])
    return seen
g={0:[1,2],1:[3],2:[3],3:[]}
assert bfs(g,0)[3]==2
assert dfs(g,0)=={0,1,2,3}
```
DAG y ordenamiento topológico: relación precedencia, solo existe si no hay ciclo. Kahn cuenta grados de entrada, extrae ceros, reduce grados de vecinos. Si salen menos de V hay ciclo. Para A→B,A→C,B→D,C→D: A,B,C,D o A,C,B,D.
```python
def topo(g):
    indeg={v:0 for v in g}
    for u in g:
        for v in g[u]: indeg[v]+=1
    q=deque(v for v in g if indeg[v]==0); order=[]
    while q:
        u=q.popleft(); order.append(u)
        for v in g[u]:
            indeg[v]-=1
            if indeg[v]==0:q.append(v)
    if len(order)!=len(g): raise ValueError("ciclo")
    return order
```
SCC: en grafo dirigido, vértices mutuamente alcanzables. Kosaraju: DFS para ordenar por finalización, transponer aristas, DFS en orden inverso de finalización. O(V+E). Ejemplo A→B→C→A, C→D, D→E→D: {A,B,C}, {D,E}. Tarjan es alternativa con lowlink, no mezclar reglas.

UFDS/DSU: mantiene conjuntos disjuntos con find (representante), union (fusiona). Compresión de caminos y unión por tamaño → coste amortizado casi constante O(α(V)).
```python
class DSU:
    def __init__(self,n):
        self.p=list(range(n)); self.sz=[1]*n
    def find(self,x):
        while self.p[x]!=x:
            self.p[x]=self.p[self.p[x]]; x=self.p[x]
        return x
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a==b:return False
        if self.sz[a]<self.sz[b]:a,b=b,a
        self.p[b]=a;self.sz[a]+=self.sz[b];return True
```

## Parte 2 — Semanas 9–12: voraces, caminos, flujos y dinámica

### 2.1 MST: Kruskal y Prim
Árbol de expansión mínima conecta V vértices de grafo no dirigido ponderado conexo con V-1 aristas de menor coste total. Kruskal ordena aristas y usa DSU para evitar ciclos, O(E log E). Prim crece desde un vértice con arista mínima que cruza el corte, O(E log V) con heap típico. La propiedad de corte justifica elecciones; no son caminos mínimos.
```python
def kruskal(n,edges):
    d=DSU(n); cost=0; chosen=[]
    for w,u,v in sorted(edges):
        if d.union(u,v):cost+=w;chosen.append((w,u,v))
    if len(chosen)!=n-1: raise ValueError("grafo desconectado")
    return cost,chosen
assert kruskal(4,[(1,0,2),(2,0,1),(3,1,3),(4,2,3)])[0]==6
```
Prim: heap [(0,start)], extrae menor, ignora visitados, agrega sus aristas salientes; suma pesos de aristas aceptadas excepto inicio. Comprueba desconexión. Traza el ejemplo anterior desde 0 y obtiene 6.

### 2.2 Caminos mínimos
Bellman-Ford relaja todas las aristas V-1 veces; permite negativos, detecta ciclos negativos alcanzables mediante pasada extra. O(VE). Floyd-Warshall calcula todos los pares: d[i][j]=min(d[i][j],d[i][k]+d[k][j]); k bucle externo; O(V³), memoria O(V²). Inicializa diagonal 0, infinito para ausencia y menor arista paralela; d[i][i]<0 indica ciclo negativo. Johnson usa Bellman-Ford desde superfuente, repondera w'=w+h(u)-h(v)≥0, ejecuta Dijkstra desde cada vértice y recupera d=d'-h(u)+h(v). Rechaza ciclos negativos. Dijkstra requiere pesos no negativos; con heap O((V+E)log V) en implementación habitual.
```python
def bellman(n,edges,s):
    d=[float("inf")]*n;d[s]=0
    for _ in range(n-1):
        changed=False
        for u,v,w in edges:
            if d[u]+w<d[v]:d[v]=d[u]+w;changed=True
        if not changed:break
    if any(d[u]+w<d[v] for u,v,w in edges):
        raise ValueError("ciclo negativo alcanzable")
    return d
assert bellman(3,[(0,1,4),(0,2,5),(1,2,-2)],0)==[0,4,2]

def floyd(d):
    d=[row[:] for row in d]; n=len(d)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    return d
```
Ejercicio Johnson: A→B=-2, A→C=4, B→C=3. Potenciales de superfuente h(A)=0,h(B)=-2,h(C)=0. Pesos nuevos 0,4,1; camino A→B→C coste nuevo 1; original 1-0+0=1. Un arco negativo no implica ciclo negativo.

### 2.3 Flujo máximo
Capacidad c(u,v), flujo conserva balance en nodos intermedios, 0≤f≤c, objetivo maximizar salida de s hacia t. Red residual incluye capacidad inversa para deshacer decisiones. Ford-Fulkerson busca cualquier camino aumentante; con capacidades enteras O(EF) donde F flujo máximo. Edmonds-Karp usa BFS y O(VE²). Dinic construye niveles BFS y envía flujo bloqueante por DFS, O(V²E) general. Max-flow min-cut: flujo máximo coincide con capacidad de corte mínimo.
```python
def edmonds_karp(cap,s,t):
    if s==t: raise ValueError("origen y destino iguales")
    n=len(cap); r=[row[:] for row in cap]; total=0
    while True:
        p=[-1]*n;p[s]=s;q=deque([s])
        while q and p[t]<0:
            u=q.popleft()
            for v,c in enumerate(r[u]):
                if c>0 and p[v]<0:p[v]=u;q.append(v)
        if p[t]<0:return total
        delta=float("inf");v=t
        while v!=s:
            u=p[v];delta=min(delta,r[u][v]);v=u
        v=t
        while v!=s:
            u=p[v];r[u][v]-=delta;r[v][u]+=delta;v=u
        total+=delta
assert edmonds_karp([[0,3,2,0],[0,0,1,2],[0,0,0,3],[0,0,0,0]],0,3)==5
```
Esta implementación educativa usa matriz, BFS O(V²) por iteración; la cota estándar Edmonds-Karp presupone listas de adyacencia. Traza s→a→t (2), s→b→t (2), s→a→b→t (1); corte de salida de s=5, por tanto óptimo. Para Dinic escribe BFS level y DFS que solo avance a level[v]=level[u]+1; usa puntero de arista actual y repite hasta bloquear. Prueba capacidad 0, redes desconectadas y aristas paralelas sumadas.

### 2.4 Voraces y programación dinámica
Voraz elige una opción local y necesita prueba de optimalidad (intercambio/corte). No siempre funciona: monedas 1,3,4 y objetivo 6: voraz 4+1+1; óptimo 3+3. DP usa estados, transición, casos base, orden de cálculo; subproblemas solapados y estructura óptima. Mochila 0/1: dp[i,w]=max(dp[i-1,w],valor_i+dp[i-1,w-peso_i]) si cabe.
```python
def knapsack(items,W):
    dp=[0]*(W+1)
    for peso,valor in items:
        for w in range(W,peso-1,-1):
            dp[w]=max(dp[w],dp[w-peso]+valor)
    return dp[W]
assert knapsack([(2,3),(3,4),(4,5)],5)==7
```
O(nW) tiempo, O(W) espacio, pseudopolinomial en W. Iterar hacia delante permitiría reutilizar elemento (mochila ilimitada). Para reconstruir elegidos usa tabla 2D y retrocede cuando dp[i,w] cambió. Ejercicio: peso 5, opciones (2,4),(3,5),(4,7) → elegir primeras dos, valor 9.

## Parte 3 — Semanas 13–16: computabilidad, P-NP y criptografía
Computable significa que existe algoritmo que termina y responde correctamente para toda entrada válida. Problema de parada general indecidible. P: problemas de decisión resolubles en tiempo polinomial; NP: certificados verificables en tiempo polinomial; P⊆NP, igualdad abierta. NP-hard: al menos tan difíciles como todo NP por reducción; NP-completo = NP y NP-hard. Ejemplo decisión de camino mínimo ∈P, SAT y decisión del viajante NP-completos. Reducción polinomial A→B significa que resolver B permite resolver A; para probar dureza de B reduce problema difícil A a B. La mochila de decisión es NP-completa (versión usual), dp O(nW) no prueba P porque W se codifica en log W bits.
Criptografía: seguridad computacional depende de supuestos de dificultad, no de decir «imposible». Distingue cifrado reversible con clave, hash unidireccional y firma para integridad/autenticidad. Ejemplo didáctico RSA: p=5,q=11,n=55,φ=40,e=3,d=27 (3*27≡1 mod40); m=7, c=7³ mod55=13, recuperación 13²⁷ mod55=7. Parámetros minúsculos, sin padding, no seguros. En proyectos usa bibliotecas estándar, no criptografía casera. Ética: reconocer fuentes, proteger datos y no afirmar complejidad sin evidencia.

## Parte 4 — Prácticas, evaluaciones y proyecto
PC1 semana 4: trazar bucles, recursión, búsqueda y algoritmos vistos. TB1 semana 7: análisis y grafos; avance semana 3. EA1 semana 8: unidad 1 completa. PC2 semana 12: hasta unidad 2. TB2/DD1 semana 15: proyecto e informe individual de ética. EB1 semana 16: tres unidades.
Simulacro EA: 1) Θ(n²) del triángulo, 2) comparar binaria vs lineal, 3) BFS de grafo dado, 4) orden topológico y ciclo, 5) SCC/UFDS. Soluciones: revisar ejemplos previos; genera variantes cambiando aristas. Simulacro EB: 1) Kruskal coste 6, 2) Bellman ejemplo distancia 2, 3) flujo 5, 4) mochila valor 7, 5) explicar NP-completo y diferencia con indecidibilidad. Cada bloque 4 puntos: procedimiento 2, resultado 1, complejidad/sustento 1.
Proyecto: planificador de transporte ficticio. TB1: grafo de rutas, BFS/DFS, representación, análisis tiempo y memoria; comparar datos de tamaños distintos. TB2: MST para infraestructura, flujo máximo para capacidad, DP para asignación; validar con instancias pequeñas enumeradas y casos borde. Incluye README, código Python, tests, mediciones, gráficos, limitaciones, responsabilidad ética. DD1: evidencia personal del aporte y riesgos.
Checklist: [ ] resolver conteos y recurrencias sin ayuda; [ ] escribir BFS/DFS/topo/SCC/DSU; [ ] trazar MST/Prim; [ ] explicar Bellman/Floyd/Johnson; [ ] implementar flujos y DP; [ ] distinguir P, NP y computabilidad; [ ] resolver dos simulacros sin IA ≥17/20. Los ejemplos se han revisado conceptualmente; no se ejecutaron en este turno.
