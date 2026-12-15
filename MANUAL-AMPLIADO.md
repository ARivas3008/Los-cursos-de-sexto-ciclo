# Manual ampliado — Complejidad Algorítmica

Complementa [GUIA.md](GUIA.md), siguiendo las tres unidades de [SILABO.md](SILABO.md). Los problemas son originales. Referencias para contrastar implementaciones: [CP Algorithms](https://cp-algorithms.com/), [MIT 6.006](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/), [VisuAlgo](https://visualgo.net/en). La meta es demostrar corrección y complejidad, no memorizar código.

## 1. Análisis matemático y recurrencias
### Método de examen
1. Identifica tamaño de entrada (n, V/E, longitud en bits).
2. Cuenta la operación dominante, escribe sumatoria o recurrencia.
3. Resuelve cota ajustada, separa mejor/promedio/peor si interesa.
4. Cuenta memoria auxiliar, incluida pila recursiva.
Ejemplo A: for i=1..n, j=1..i². Total Σi²=n(n+1)(2n+1)/6, Θ(n³), espacio Θ(1).
Ejemplo B: i=n; mientras i>1, i=floor(i/2); en cada paso recorre n elementos. Hay floor(log₂n) pasos, Θ(n log n).
Ejemplo C: i=1; mientras i<n, recorre i elementos, duplica i. Suma 1+2+4+…<2n, Θ(n), no Θ(n log n).
Ejemplo D: T(n)=3T(n/2)+n. En nivel k hay 3^k llamadas, coste n(3/2)^k. Dominan hojas, Θ(n^log₂3). Caso maestro T(n)=aT(n/b)+f(n): compara f con n^log_b(a), verifica condiciones; no aplica automáticamente a T(n)=T(n-1)+n.
Prueba de O: 5n²+7n+3≤15n² para n≥1; c=15,n0=1. Ω: ≥5n²; entonces Θ(n²).
Ejercicio: n bucles externos; dentro j=1 y j*=3 hasta j≥n. Solución Θ(n log n). Recursión T(n)=4T(n/2)+n² → Θ(n² log n). T(n)=2T(n/2)+1→Θ(n).
### Divide y vencerás: implementación mergesort
```python
def merge_sort(a):
    if len(a)<2:return a[:]
    k=len(a)//2
    l,r=merge_sort(a[:k]),merge_sort(a[k:])
    i=j=0;out=[]
    while i<len(l) and j<len(r):
        if l[i]<=r[j]:out.append(l[i]);i+=1
        else:out.append(r[j]);j+=1
    return out+l[i:]+r[j:]
assert merge_sort([4,1,3,1])==[1,1,3,4]
```
Traza [4,1,3,1]→[4,1],[3,1]→[1,4],[1,3]→[1,1,3,4]. Correctitud por inducción: base 0/1; si mitades ordenadas, tomar menor frente garantiza salida ordenada y conserva elementos. T(n)=2T(n/2)+Θ(n); tiempo Θ(n log n), espacio auxiliar máximo O(n).

## 2. Backtracking y coincidencia de cadenas
N reinas: una por fila; no comparten columna ni diagonales r-c, r+c. Árbol con a lo sumo n! elecciones completas si se impiden columnas repetidas, coste de copiar soluciones aparte. No afirmar complejidad exacta sin contar poda.
```python
def queens(n):
    out=[];cols=set();d1=set();d2=set();path=[]
    def visit(r):
        if r==n:out.append(path.copy());return
        for c in range(n):
            if c in cols or r-c in d1 or r+c in d2:continue
            cols.add(c);d1.add(r-c);d2.add(r+c);path.append(c)
            visit(r+1)
            path.pop();cols.remove(c);d1.remove(r-c);d2.remove(r+c)
    visit(0);return out
assert queens(4)==[[1,3,0,2],[2,0,3,1]]
```
Invariante: antes de visit(r), path contiene r reinas compatibles. Poda es segura porque agregar más reinas no elimina conflicto previo. Caso n=1 una solución, n=2 ninguna.
KMP: patrón ABABAC, prefijos pi=[0,0,1,2,3,0]. Al fallar tras 5 coincidencias, retrocede a pi[4]=3, conservando prefijo válido; no vuelve a posición inicial del texto. En ABABABAC aparece en índice 2. Compara con búsqueda ingenua en texto repetido. Implementación KMP en GUIA.md.

## 3. Grafos: trazas y código adicional
Grafo A→B,C; B→D; C→D,E; D→E. BFS desde A: niveles 0:A,1:B,C,2:D,E. DFS depende orden de vecinos. Topológico A,B,C,D,E válido; si E→A, existe ciclo y Kahn termina con menos de V nodos.
### SCC (Kosaraju)
```python
def scc(g):
    seen=set(); order=[]
    def dfs(u):
        seen.add(u)
        for v in g[u]:
            if v not in seen:dfs(v)
        order.append(u)
    for u in g:
        if u not in seen:dfs(u)
    rev={u:[] for u in g}
    for u in g:
        for v in g[u]:rev[v].append(u)
    seen.clear(); components=[]
    def collect(u,c):
        seen.add(u);c.append(u)
        for v in rev[u]:
            if v not in seen:collect(v,c)
    for u in reversed(order):
        if u not in seen:
            c=[];collect(u,c);components.append(c)
    return components
g={0:[1],1:[2],2:[0,3],3:[4],4:[3],5:[]}
assert {frozenset(c) for c in scc(g)}=={frozenset([0,1,2]),frozenset([3,4]),frozenset([5])}
```
O(V+E), memoria O(V+E) por transpuesto; pila O(V). En grafos grandes Python puede alcanzar límite de recursión: usa DFS iterativo. Cada clave debe existir incluso sin aristas. Condensación de SCC forma DAG.
DSU ejemplo con 5 elementos: union(0,1), union(2,3), union(1,3) → {0,1,2,3},{4}; union(0,2) retorna False. Aplica a detección de ciclos no dirigidos y Kruskal, no a ciclos dirigidos.

## 4. Caminos y árboles mínimos
### Prim
```python
import heapq
def prim(g,start):
    seen=set();heap=[(0,start)];cost=0
    while heap:
        w,u=heapq.heappop(heap)
        if u in seen:continue
        seen.add(u);cost+=w
        for v,c in g[u]:
            if v not in seen:heapq.heappush(heap,(c,v))
    if len(seen)!=len(g):raise ValueError("desconectado")
    return cost
g=[[(1,1),(2,4)],[(0,1),(2,2)],[(0,4),(1,2)]]
assert prim(g,0)==3
```
Usa grafo no dirigido, pesos negativos son válidos para MST. Caso con empate puede haber varios MST. Heap con entradas duplicadas O(E log E), usualmente O(E log V) en grafo simple. Dijkstra minimiza distancias desde origen, no suma de árbol.
### Johnson completo
```python
def johnson(n,edges):
    h=[0]*n # equivalente a superfuente con arcos cero
    for _ in range(n-1):
        changed=False
        for u,v,w in edges:
            if h[v]>h[u]+w:h[v]=h[u]+w;changed=True
        if not changed:break
    if any(h[v]>h[u]+w for u,v,w in edges):raise ValueError("ciclo negativo")
    adj=[[] for _ in range(n)]
    for u,v,w in edges:adj[u].append((v,w+h[u]-h[v]))
    ans=[]
    for s in range(n):
        d=[float('inf')]*n;d[s]=0;q=[(0,s)]
        while q:
            du,u=heapq.heappop(q)
            if du!=d[u]:continue
            for v,w in adj[u]:
                if d[v]>du+w:d[v]=du+w;heapq.heappush(q,(d[v],v))
        ans.append([d[v]-h[s]+h[v] for v in range(n)])
    return ans
assert johnson(3,[(0,1,-2),(1,2,3),(0,2,4)])[0]==[0,-2,1]
```
La reponderación cambia cada camino u→v por constante h(u)-h(v), así conserva orden. Bellman-Ford O(VE), Dijkstra desde cada origen O(V(V+E)log V) en grafo simple, salida O(V²). Floyd O(V³) puede ser más sencillo en denso. Si hay ciclo negativo no hay distancia mínima finita para pares afectados.

## 5. Flujos: Ford-Fulkerson y Dinic
Ford-Fulkerson: encuentra camino residual, mínimo de capacidades, actualiza directo e inverso, repite. Con enteros termina, O(EF) con lista. Edmonds-Karp elige menor cantidad de aristas BFS. Dinic envía flujo bloqueante dentro de grafo de niveles.
```python
from collections import deque
class Dinic:
    def __init__(self,n):self.g=[[] for _ in range(n)]
    def add(self,u,v,c):
        if u==v or c<0:raise ValueError("arista inválida")
        self.g[u].append([v,c,len(self.g[v])])
        self.g[v].append([u,0,len(self.g[u])-1])
    def maxflow(self,s,t):
        if s==t:raise ValueError("s=t")
        n=len(self.g);flow=0
        while True:
            level=[-1]*n;level[s]=0;q=deque([s])
            while q:
                u=q.popleft()
                for v,c,_ in self.g[u]:
                    if c>0 and level[v]<0:level[v]=level[u]+1;q.append(v)
            if level[t]<0:return flow
            it=[0]*n
            def send(u,f):
                if u==t:return f
                while it[u]<len(self.g[u]):
                    e=self.g[u][it[u]];v,c,rev=e
                    if c>0 and level[v]==level[u]+1:
                        pushed=send(v,min(f,c))
                        if pushed:
                            e[1]-=pushed;self.g[v][rev][1]+=pushed;return pushed
                    it[u]+=1
                return 0
            while True:
                x=send(s,float('inf'))
                if not x:break
                flow+=x
d=Dinic(4)
for u,v,c in [(0,1,3),(0,2,2),(1,2,1),(1,3,2),(2,3,3)]:d.add(u,v,c)
assert d.maxflow(0,3)==5
```
La llamada modifica red residual; nueva llamada devuelve flujo adicional. Complejidad general O(V²E). Corte mínimo: después de terminar, vértices alcanzables desde s en residual forman S; suma capacidades originales de S a complemento = flujo. No sumes capacidades residuales para corte original.
Caso de aplicación: dos almacenes con oferta 4 y 3, dos clientes demandan 3 y 4; red superorigen→almacenes→clientes→superdestino, capacidades de rutas. Si máximo 6, no se satisface demanda 7: identifica cuello de botella.

## 6. Programación dinámica: tabla completa y recuperación
Mochila 0/1, capacidad 5, objetos (peso,valor)=(2,3),(3,4),(4,5).
| i/w | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
|0|0|0|0|0|0|0|
|1|0|0|3|3|3|3|
|2|0|0|3|4|4|7|
|3|0|0|3|4|5|7|
Retrocede desde (3,5): mismo valor que (2,5), no toma 3; (2,5) diferente de (1,5), toma 2, queda w2; toma 1. Valor7.
```python
def knapsack_trace(items,W):
    n=len(items);dp=[[0]*(W+1) for _ in range(n+1)]
    for i,(p,v) in enumerate(items,1):
        for w in range(W+1):
            dp[i][w]=dp[i-1][w]
            if p<=w:dp[i][w]=max(dp[i][w],v+dp[i-1][w-p])
    chosen=[];w=W
    for i in range(n,0,-1):
        if dp[i][w]!=dp[i-1][w]:
            chosen.append(i-1);w-=items[i-1][0]
    return dp[n][W],chosen[::-1]
assert knapsack_trace([(2,3),(3,4),(4,5)],5)==(7,[0,1])
```
DP vs divide: DP reutiliza estados repetidos, divide normalmente resuelve subproblemas independientes. Ejercicio adicional: monedas 1,3,4, objetivo6, dp[0]=0, dp[x]=1+min(dp[x-c]) con c≤x; dp[6]=2, monedas 3+3. Complejidad O(W*k).

## 7. Computabilidad y reducciones
Decisión: ¿existe ruta de longitud ≤K? Optimización: hallar mínimo. Verificador recibe instancia y certificado; si certificado tiene tamaño polinomial y se verifica polinomialmente, problema está en NP. Ejemplo Clique: lista k vértices, comprobar todos los pares O(k²) con matriz.
Reducción Clique→Independent Set: reemplaza grafo G por complemento G', mismo k. Un conjunto de k vértices tiene todos los pares unidos en G si y solo si no tiene aristas en G'. Construcción O(V²). Para demostrar NP-hard se parte de problema conocido difícil hacia el objetivo, no al revés.
Cifrado de juguete RSA de la guía: verifica con pow(7,3,55) y pow(13,27,55). Factores pequeños son didácticos, no seguridad real. Cifrado simétrico/asimétrico, hash y firma cumplen finalidades distintas. No deducir que romper cualquier cifrado equivale a resolver P=NP.

## 8. Banco adicional y simulacros
PC1 60 min: (4) sumatoria i², (4) bucle duplicación con coste creciente, (4) recurrencia 4T(n/2)+n², (4) búsqueda binaria, (4) traza N reinas. Clave secciones 1–2.
EA1 90 min: (4) representación y BFS, (4) DFS, (4) Kahn con ciclo, (4) SCC, (4) DSU. Usa grafo de sección 3; cambia E→A y explica diferencia.
PC2 90 min: (4) MST en triángulo, (4) Bellman con peso negativo, (4) Floyd/Johnson, (4) Dinic y corte, (4) tabla mochila. Claves secciones 4–6.
EB1 120 min: combina 2 ejercicios asintóticos, grafo dirigido con SCC y topológico de condensación, camino mínimo con negativos, flujo/corte, mochila y reducción. Rúbrica 20: procedimiento 8, corrección 6, complejidad 4, justificación 2. No son exámenes reales.
Proyecto: crea módulo algorithms.py, tests con unittest, tabla comparativa tiempo/memoria. Genera casos pequeños y verifica MST contra enumeración de árboles, flujo contra enumeración de cortes, mochila contra subconjuntos. Usa semillas y casos borde. No afirmes que se ejecutaron estos fragmentos: se revisaron por lectura, deben comprobarse con Python.
