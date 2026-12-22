from lead_enrichment.innovative import detect_why_now, KnowledgeGraph, update_twin, simulate

signals={"funding":"Series B announced","hiring":"8 ML roles","product_launch":"new AI product"}
print(detect_why_now(signals))
g=KnowledgeGraph(); g.add_node("acme","company",name="Acme"); g.add_node("cto","person",role="CTO"); g.add_edge("cto","works_at","acme"); print(g.to_dict())
print(update_twin({},signals))
print(simulate([{"name":"A","industry":"SaaS","score":90},{"name":"B","industry":"Retail","score":60}],{"industry":"SaaS"}))
