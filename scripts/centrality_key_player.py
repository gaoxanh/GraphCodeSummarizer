import ast, numpy as np, pandas as pd, networkx as nx, random, json
exec(open('central.py').read().split('# --- sanity')[0])
R='/home/claude/gaoxanh/graphcodesummarizer/results/'
srcs={}
for f in ['case_study/case_study_candidates_ranked.csv','case_study/nested_structure_candidates.csv','case_study/dataflow_candidates.csv','qualitative_error_analysis/qualitative_full_review.csv']:
    d=pd.read_csv(R+f)
    for sid,sc in zip(d.sample_id,d.source_code): srcs[sid]=sc
ids=set(pd.read_csv('central_graph.csv').sample_id)
VAR={'Cây AST (Child+Parent)':{'Child','Parent'},'AST-only':{'Child','Parent','NextToken'},'AST+DF':{'Child','Parent','NextToken','LastWrite'}}
def frag(U):
    n=len(U)
    if n<2: return 0.
    s=[len(c) for c in nx.connected_components(U)]
    return 1-sum(x*(x-1) for x in s)/(n*(n-1))
rng=random.Random(0); ks=[1,2,3,5,8,10]
out=[]
for sid in sorted(ids):
    g=B().build(srcs[sid])
    for vn,keep in VAR.items():
        U=nx.Graph(); U.add_nodes_from(g.nodes())
        for a,b,d in g.edges(data=True):
            if d['edge_type'] in keep and a!=b: U.add_edge(a,b)
        bet=nx.betweenness_centrality(U); deg=dict(U.degree())
        for strat,score in [('betweenness',bet),('degree',deg)]:
            order=sorted(U,key=lambda v:(-score[v],v))
            for k in ks:
                H=U.copy(); H.remove_nodes_from(order[:k]); out.append((sid,vn,strat,k,frag(H)))
        for k in ks:
            f=[]
            for _ in range(20):
                H=U.copy(); H.remove_nodes_from(rng.sample(list(U),k)); f.append(frag(H))
            out.append((sid,vn,'random',k,np.mean(f)))
df=pd.DataFrame(out,columns=['sample_id','variant','strategy','k','F']);df.to_csv('central_frag.csv',index=False)
print(df.groupby(['variant','strategy','k']).F.mean().unstack().round(3))
