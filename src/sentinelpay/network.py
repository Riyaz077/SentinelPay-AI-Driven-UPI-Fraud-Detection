import networkx as nx
def build_network(df):
    g=nx.DiGraph()
    if {"sender_id","beneficiary_id"}.issubset(df.columns):
        for _,r in df.iterrows():
            s,b=str(r.sender_id),str(r.beneficiary_id)
            g.add_edge(s,b,weight=float(r.get("amount",0) or 0))
    return g
def network_summary(g):
    return {"nodes":g.number_of_nodes(),"edges":g.number_of_edges(),
            "top_degree":sorted(g.degree, key=lambda x:x[1], reverse=True)[:10],
            "cycles":sum(1 for _ in nx.simple_cycles(g)) if g.number_of_nodes()<300 else None}
