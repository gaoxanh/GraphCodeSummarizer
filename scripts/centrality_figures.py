import pandas as pd, numpy as np, networkx as nx, ast
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
exec(open('central.py').read().split('# --- sanity')[0])
plt.rcParams.update({'font.family':'Liberation Serif','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25,'figure.dpi':200,'savefig.bbox':'tight'})
C={'ast':'#2a6fb0','df':'#d9822b','gray':'#8a8a8a'}
def save(n): plt.savefig(f'fig/{n}.png'); plt.close()
d=pd.read_csv('central_graph.csv'); nd=pd.read_csv('central_node.csv.gz'); fr=pd.read_csv('central_frag.csv')
a=d[d.variant=='AST-only'].set_index('sample_id').sort_index(); b=d[d.variant=='AST+DF'].set_index('sample_id').sort_index()
# 1 paired slopes
fig,axs=plt.subplots(1,3,figsize=(9.2,3.4))
for ax,(c,t,u) in zip(axs,[('avgL','Đường đi ngắn nhất trung bình','số bước'),('mean_clo','Closeness trung bình','giá trị chuẩn hóa'),('max_bet','Betweenness lớn nhất','giá trị chuẩn hóa')]):
    for x,y in zip(a[c],b[c]): ax.plot([0,1],[x,y],color='#bbbbbb',lw=.7,zorder=1)
    for i,(v,col) in enumerate([(a[c],C['ast']),(b[c],C['df'])]):
        ax.scatter(np.full(len(v),i),v,s=10,color=col,zorder=2); ax.plot([i-.12,i+.12],[v.mean()]*2,color='k',lw=2,zorder=3)
        ax.text(i,v.max()*1.0+ (v.max()-v.min())*.06,f'TB {v.mean():.3f}'.replace('.',','),ha='center',fontsize=9)
    ax.set_xticks([0,1]);ax.set_xticklabels(['AST-only','AST+DF']);ax.set_title(t,fontsize=10,pad=16);ax.set_ylabel(u,fontsize=9);ax.set_xlim(-.4,1.4)
plt.tight_layout();save('cent_graph')
# 2 corr heatmap (AST+DF)
ms=['deg','bet','clo','har','eig','pr'];lab=['Degree','Betweenness','Closeness','Harmonic','Eigenvector','PageRank']
M=np.nanmean([g[ms].corr(method='spearman').values for _,g in nd[nd.variant=='AST+DF'].groupby('sample_id')],axis=0)
fig,ax=plt.subplots(figsize=(5.2,4.4));im=ax.imshow(M,cmap='Blues',vmin=-.1,vmax=1);ax.grid(False)
ax.set_xticks(range(6));ax.set_xticklabels(lab,rotation=35,ha='right');ax.set_yticks(range(6));ax.set_yticklabels(lab)
for i in range(6):
    for j in range(6): ax.text(j,i,f'{M[i,j]:.2f}'.replace('.',','),ha='center',va='center',fontsize=9,color='white' if M[i,j]>.6 else 'black')
plt.colorbar(im,fraction=.046,label='Hệ số Spearman trung bình');save('cent_corr');np.save('cent_M.npy',M)
# 3 node-type mean betweenness
t=nd.groupby(['variant','node_type']).bet.mean().unstack(0)
top=t['AST+DF'].sort_values(ascending=False).head(8).index
fig,ax=plt.subplots(figsize=(6.4,3.4));w=.38;x=np.arange(len(top))
b1=ax.bar(x-w/2,t.loc[top,'AST-only'],w,color=C['ast'],label='AST-only');b2=ax.bar(x+w/2,t.loc[top,'AST+DF'],w,color=C['df'],label='AST+DF')
ax.set_xticks(x);ax.set_xticklabels(top,rotation=30,ha='right');ax.set_ylabel('Betweenness trung bình');ax.legend(frameon=False);save('cent_nodetype')
t.loc[top].to_csv('cent_nodetype.csv')
# 4 fragmentation
fig,ax=plt.subplots(figsize=(6.2,3.6))
st={'Cây AST (Child+Parent)':C['gray'],'AST-only':C['ast'],'AST+DF':C['df']}
g=fr[fr.strategy=='betweenness'].groupby(['variant','k']).F.mean().unstack(0);r=fr[fr.strategy=='random'].groupby(['variant','k']).F.mean().unstack(0)
for v,c in st.items():
    ax.plot(g.index,g[v],'-o',color=c,lw=2,ms=5,label=f'{v}: loại theo betweenness')
ax.plot(r.index,r['Cây AST (Child+Parent)'],'--',color=C['gray'],lw=1.2,label='Cây AST: loại ngẫu nhiên')
ax.set_xlabel('Số nút bị loại k');ax.set_ylabel('Mức phân mảnh F (0–1)');ax.set_ylim(0,1.02);ax.legend(frameon=False,fontsize=8.5,loc='center right');save('cent_frag')
# 5 worked example
sid='test-100-57ca6785b8';src=pd.read_csv(R+'case_study/dataflow_candidates.csv')
allsrc={}
for f in ['case_study/case_study_candidates_ranked.csv','case_study/nested_structure_candidates.csv','case_study/dataflow_candidates.csv','qualitative_error_analysis/qualitative_full_review.csv']:
    q=pd.read_csv(R+f); allsrc.update(dict(zip(q.sample_id,q.source_code)))
bb=B();g=bb.build(allsrc[sid]);print(allsrc[sid])
types=nx.get_node_attributes(g,'node_type')
T=nx.DiGraph([(u,v) for u,v,k in g.edges(keys=True) if g[u][v][k]['edge_type']=='Child'])
depth=nx.single_source_shortest_path_length(T,0)
leaves=sorted([n for n in T if T.out_degree(n)==0],key=lambda n:B.pos(bb.g2a[n]))
xs={n:i for i,n in enumerate(leaves)}
def X(n):
    if n in xs:return xs[n]
    v=np.mean([X(c) for c in T.successors(n)]);xs[n]=v;return v
X(0)
pos={n:(xs[n],-depth[n]) for n in T}
U=nx.Graph();U.add_nodes_from(g.nodes())
lw=[]
for u,v,k,dd in g.edges(keys=True,data=True):
    if dd['edge_type']!='LastWrite':U.add_edge(u,v)
    else:lw.append((u,v))
U2=U.copy();U2.add_edges_from(lw)
bet=nx.betweenness_centrality(U2);clo=nx.closeness_centrality(U2)
fig,ax=plt.subplots(figsize=(9,4.8));ax.axis('off')
nx.draw_networkx_edges(T,pos,ax=ax,arrows=False,edge_color='#bbbbbb',width=1)
nt=[(u,v) for u,v,k,dd in g.edges(keys=True,data=True) if dd['edge_type']=='NextToken']
nx.draw_networkx_edges(nx.Graph(nt),pos,ax=ax,edge_color='#7aa7d0',width=.8,style=':')
nx.draw_networkx_edges(nx.Graph(lw),pos,ax=ax,edge_color=C['df'],width=1.8,style='--')
nodes=list(T);sz=[40+900*bet[n] for n in nodes];col=[clo[n] for n in nodes]
sc=ax.scatter([pos[n][0] for n in nodes],[pos[n][1] for n in nodes],s=sz,c=col,cmap='Blues',vmin=min(col)-.05,vmax=max(col),edgecolors='#333',linewidths=.5,zorder=3)
for n in sorted(nodes,key=lambda n:-bet[n])[:6]:ax.text(pos[n][0],pos[n][1]+.28,f'{types[n]}',ha='center',fontsize=7.5,zorder=4)
plt.colorbar(sc,ax=ax,fraction=.025,label='Closeness (AST+DF)')
ax.plot([],[],'--',color=C['df'],label='LastWrite');ax.plot([],[],':',color='#7aa7d0',label='NextToken');ax.plot([],[],color='#bbb',label='Child/Parent');ax.legend(frameon=False,loc='lower right',fontsize=8)
save('cent_example');print(len(g),lw.__len__(),sorted(((round(bet[n],3),types[n]) for n in nodes),reverse=True)[:6])
