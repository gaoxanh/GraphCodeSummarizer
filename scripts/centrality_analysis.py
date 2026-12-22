import ast, json, numpy as np, pandas as pd, networkx as nx, time
R='/home/claude/gaoxanh/graphcodesummarizer/results/'
class B:
    def __init__(s): pass
    def build(s,src):
        s.g=nx.MultiDiGraph(); s.a2g={}; s.g2a={}; s.c=0; s.lw={}
        root=ast.parse(src); s._tree(root); s._nt(); s._lw(); return s.g
    @staticmethod
    def pos(n): return (getattr(n,'lineno',-1),getattr(n,'col_offset',-1),getattr(n,'end_lineno',-1),getattr(n,'end_col_offset',-1))
    def _tree(s,n,p=None):
        i=s.c; s.c+=1; s.a2g[id(n)]=i; s.g2a[i]=n; s.g.add_node(i,node_type=type(n).__name__)
        if p is not None: s.g.add_edge(p,i,edge_type='Child'); s.g.add_edge(i,p,edge_type='Parent')
        for ch in ast.iter_child_nodes(n): s._tree(ch,i)
    def _nt(s):
        lv=[i for i,n in s.g2a.items() if not list(ast.iter_child_nodes(n))]; lv.sort(key=lambda x:s.pos(s.g2a[x]))
        for a,b in zip(lv,lv[1:]): s.g.add_edge(a,b,edge_type='NextToken')
    def _lw(s):
        nn=[(i,n) for i,n in s.g2a.items() if isinstance(n,ast.Name)]; nn.sort(key=lambda t:s.pos(t[1]))
        for i,n in nn:
            if isinstance(n.ctx,ast.Store): s.lw[n.id]=i
            elif isinstance(n.ctx,ast.Load) and n.id in s.lw: s.g.add_edge(s.lw[n.id],i,edge_type='LastWrite')
# --- sanity check on lecture example (directed, slide: betweenness 0,1.5,1.5,6,0,0)
G=nx.DiGraph([(1,2),(1,3),(2,4),(3,2),(3,4),(4,5),(4,6)])
bc=nx.betweenness_centrality(G,normalized=False); print('slide betweenness',bc)
print('slide normalized/10',{k:v/10 for k,v in bc.items()})
print('degree in/out',dict(G.in_degree()),dict(G.out_degree()))
cc_all=nx.closeness_centrality(G.to_undirected()); print('closeness undirected (nx, wf)',cc_all)
U=G.to_undirected(); print('sum dist',{v:sum(nx.single_source_shortest_path_length(U,v).values()) for v in U})
# --- data
srcs={}
for f,c in [('case_study/case_study_candidates_ranked.csv','source_code'),('case_study/nested_structure_candidates.csv','source_code'),('case_study/dataflow_candidates.csv','source_code'),('qualitative_error_analysis/qualitative_full_review.csv','source_code')]:
    d=pd.read_csv(R+f)
    for sid,sc in zip(d.sample_id,d[c]): srcs[sid]=sc
print('functions',len(srcs),flush=True)
import random; random.seed(0)
keys=sorted(srcs); random.shuffle(keys)
srcs={k:srcs[k] for k in keys}
DONE=0
rows=[];nodeagg=[];graphs={}
t=time.time()
for sid,src in srcs.items():
    try: g=B().build(src)
    except Exception as e: continue
    n=g.number_of_nodes()
    if n<30 or n>400: continue
    DONE+=1
    if DONE>90: break
    print(DONE,sid,n,flush=True)
    types=nx.get_node_attributes(g,'node_type')
    for var,keep in [('AST-only',{'Child','Parent','NextToken'}),('AST+DF',{'Child','Parent','NextToken','LastWrite'})]:
        U=nx.Graph(); U.add_nodes_from(g.nodes())
        for a,b,d in g.edges(data=True):
            if d['edge_type'] in keep and a!=b: U.add_edge(a,b)
        deg=nx.degree_centrality(U); bet=nx.betweenness_centrality(U,normalized=True); clo=nx.closeness_centrality(U); har=nx.harmonic_centrality(U)
        N=len(U); har={k:v/(N-1) for k,v in har.items()}
        try: eig=nx.eigenvector_centrality_numpy(U)
        except Exception: eig={k:np.nan for k in U}
        pr=nx.pagerank(U,alpha=0.85)
        conn=nx.is_connected(U)
        L=nx.average_shortest_path_length(U) if conn else np.nan
        D=nx.diameter(U) if conn else np.nan
        top=max(bet,key=bet.get); H=U.copy(); H.remove_node(top); lcc=max((len(c) for c in nx.connected_components(H)),default=0)/(N-1)
        rows.append(dict(sample_id=sid,variant=var,nodes=N,edges=U.number_of_edges(),density=nx.density(U),avgL=L,diam=D,mean_deg=np.mean(list(deg.values())),mean_clo=np.mean(list(clo.values())),mean_har=np.mean(list(har.values())),max_bet=max(bet.values()),mean_pr_max=max(pr.values()),lcc_after_top1=lcc,conn=conn))
        for v in U: nodeagg.append((sid,var,types[v],deg[v],bet[v],clo[v],har[v],eig[v],pr[v]))
        graphs[(sid,var)]=(U,dict(deg=deg,bet=bet,clo=clo))
print('time',time.time()-t)
df=pd.DataFrame(rows);df.to_csv('central_graph.csv',index=False)
nd=pd.DataFrame(nodeagg,columns=['sample_id','variant','node_type','deg','bet','clo','har','eig','pr']);nd.to_csv('central_node.csv.gz',index=False)
print(df.groupby('variant')[['nodes','edges','density','avgL','diam','mean_deg','mean_clo','mean_har','max_bet','lcc_after_top1']].agg(['mean','median']).T)
