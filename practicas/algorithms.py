from collections import deque
from heapq import heappush, heappop
from itertools import combinations

def binary(a,x):
    lo,hi=0,len(a)
    while lo<hi:
        m=(lo+hi)//2
        if a[m]<x:lo=m+1
        else:hi=m
    return lo if lo<len(a) and a[lo]==x else -1

def kmp(t,p):
    if not p:return list(range(len(t)+1))
    pi=[0]*len(p);j=0
    for i in range(1,len(p)):
        while j and p[i]!=p[j]:j=pi[j-1]
        if p[i]==p[j]:j+=1
        pi[i]=j
    out=[];j=0
    for i,c in enumerate(t):
        while j and c!=p[j]:j=pi[j-1]
        if c==p[j]:j+=1
        if j==len(p):out.append(i-j+1);j=pi[j-1]
    return out

def bfs(g,s):
    d={s:0};q=deque([s])
    while q:
        u=q.popleft()
        for v in g[u]:
            if v not in d:d[v]=d[u]+1;q.append(v)
    return d

def topo(g):
    deg={u:0 for u in g}
    for vs in g.values():
        for v in vs:deg[v]+=1
    q=deque(u for u in g if not deg[u]);out=[]
    while q:
        u=q.popleft();out.append(u)
        for v in g[u]:
            deg[v]-=1
            if not deg[v]:q.append(v)
    if len(out)!=len(g):raise ValueError('ciclo')
    return out

def scc(g):
    seen=set();order=[]
    def visit(u):
        seen.add(u)
        for v in g[u]:
            if v not in seen:visit(v)
        order.append(u)
    for u in g:
        if u not in seen:visit(u)
    rev={u:[] for u in g}
    for u in g:
        for v in g[u]:rev[v].append(u)
    seen.clear();out=[]
    for u in reversed(order):
        if u in seen:continue
        c=[];stack=[u];seen.add(u)
        while stack:
            v=stack.pop();c.append(v)
            for w in rev[v]:
                if w not in seen:seen.add(w);stack.append(w)
        out.append(c)
    return out

def kruskal(n,edges):
    p=list(range(n));size=[1]*n
    def find(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    cost=0;chosen=[]
    for w,u,v in sorted(edges):
        a,b=find(u),find(v)
        if a==b:continue
        if size[a]<size[b]:a,b=b,a
        p[b]=a;size[a]+=size[b];cost+=w;chosen.append((w,u,v))
    if len(chosen)!=max(0,n-1):raise ValueError('desconectado')
    return cost,chosen

def bellman(n,edges,s):
    d=[float('inf')]*n;d[s]=0
    for _ in range(n-1):
        changed=False
        for u,v,w in edges:
            if d[u]+w<d[v]:d[v]=d[u]+w;changed=True
        if not changed:break
    if any(d[u]+w<d[v] for u,v,w in edges):raise ValueError('ciclo negativo')
    return d

def floyd(n,edges):
    d=[[float('inf')]*n for _ in range(n)]
    for i in range(n):d[i][i]=0
    for u,v,w in edges:d[u][v]=min(d[u][v],w)
    for k in range(n):
        for i in range(n):
            for j in range(n):d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    if any(d[i][i]<0 for i in range(n)):raise ValueError('ciclo negativo')
    return d

def maxflow(cap,s,t):
    if s==t:raise ValueError('s=t')
    n=len(cap);r=[row[:] for row in cap];total=0
    while True:
        p=[-1]*n;p[s]=s;q=deque([s])
        while q and p[t]<0:
            u=q.popleft()
            for v,c in enumerate(r[u]):
                if c>0 and p[v]<0:p[v]=u;q.append(v)
        if p[t]<0:return total
        v=t;f=float('inf')
        while v!=s:u=p[v];f=min(f,r[u][v]);v=u
        v=t
        while v!=s:u=p[v];r[u][v]-=f;r[v][u]+=f;v=u
        total+=f

def knapsack(items,W):
    dp=[0]*(W+1)
    for p,v in items:
        for w in range(W,p-1,-1):dp[w]=max(dp[w],dp[w-p]+v)
    return dp[W]
