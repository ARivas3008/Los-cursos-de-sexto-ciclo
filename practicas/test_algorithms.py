import unittest, random, itertools
from algorithms import *
class AlgorithmsTests(unittest.TestCase):
    def test_binary(self):
        self.assertEqual(binary([1,2,2,5],2),1);self.assertEqual(binary([],3),-1)
    def test_kmp(self):
        for t,p in [('ababa','aba'),('aaaa','aa'),('abc',''),('','a')]:
            self.assertEqual(kmp(t,p),[i for i in range(len(t)+1) if t.startswith(p,i)])
    def test_graphs(self):
        g={0:[1,2],1:[3],2:[3],3:[]};self.assertEqual(bfs(g,0)[3],2)
        order=topo(g);self.assertTrue(all(order.index(u)<order.index(v) for u in g for v in g[u]))
        with self.assertRaises(ValueError):topo({0:[1],1:[0]})
        self.assertEqual({frozenset(c) for c in scc({0:[1],1:[0,2],2:[]})},{frozenset([0,1]),frozenset([2])})
    def test_mst(self):
        self.assertEqual(kruskal(3,[(1,0,1),(2,1,2),(8,0,2)])[0],3)
        with self.assertRaises(ValueError):kruskal(3,[(1,0,1)])
    def test_paths(self):
        e=[(0,1,4),(1,2,-2),(0,2,8)];self.assertEqual(bellman(3,e,0),[0,4,2]);self.assertEqual(floyd(3,e)[0],[0,4,2])
        with self.assertRaises(ValueError):bellman(2,[(0,1,-1),(1,0,-1)],0)
    def test_flow_against_cuts(self):
        rng=random.Random(42)
        for _ in range(30):
            n=5;c=[[rng.randrange(4) if i!=j else 0 for j in range(n)] for i in range(n)]
            cuts=[]
            for k in range(n-1):
                for m in itertools.combinations(range(1,n-1),k):
                    S={0,*m};cuts.append(sum(c[u][v] for u in S for v in range(n) if v not in S))
            self.assertEqual(maxflow(c,0,n-1),min(cuts))
    def test_knapsack_against_enumeration(self):
        rng=random.Random(7)
        for _ in range(30):
            a=[(rng.randrange(1,6),rng.randrange(1,10)) for _ in range(6)];W=8
            opts=[sum(a[i][1] for i in range(6) if mask>>i&1) for mask in range(64) if sum(a[i][0] for i in range(6) if mask>>i&1)<=W]
            self.assertEqual(knapsack(a,W),max(opts))
if __name__=='__main__':unittest.main()
