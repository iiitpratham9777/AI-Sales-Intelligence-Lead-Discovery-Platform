"""Lightweight relationship graph for companies, people, tech and competitors."""
class KnowledgeGraph:
    def __init__(self): self.nodes={}; self.edges=[]
    def add_node(self,node_id,kind,**attrs): self.nodes[node_id]={"kind":kind,**attrs}; return node_id
    def add_edge(self,source,relation,target,evidence=None):
        self.edges.append({"source":source,"relation":relation,"target":target,"evidence":evidence}); return self.edges[-1]
    def neighbors(self,node_id,relation=None):
        return [e for e in self.edges if e["source"]==node_id and (relation is None or e["relation"]==relation)]
    def to_dict(self): return {"nodes":self.nodes,"edges":self.edges}
