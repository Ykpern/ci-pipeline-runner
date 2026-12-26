"""Dependency-aware stage planning and failure propagation."""

def schedule(stages):
    names=[x["name"] for x in stages]
    if len(set(names))!=len(names): raise ValueError("Duplicate stage")
    pending={x["name"]:x for x in stages}
    deps={name:set(stages[i].get("depends_on",names[i-1:i])) for i,name in enumerate(names)}
    if any(d-set(names) for d in deps.values()): raise ValueError("Unknown dependency")
    status={}; order=[]
    while pending:
        ready=[name for name in pending if deps[name]<=status.keys()]
        if not ready: raise ValueError("Dependency cycle")
        for name in ready:
            stage=pending.pop(name)
            outcome="blocked" if any(status[d]!="success" for d in deps[name]) else ("failed" if stage["action"]=="failure" else "success")
            status[name]=outcome
            order.append({"stage":name,"state":outcome,"dependencies":sorted(deps[name])})
    return order

def analyze(data):
    rows=schedule(data["stages"])
    return {"execution":rows,"failed":sum(x["state"]=="failed" for x in rows),
            "blocked":sum(x["state"]=="blocked" for x in rows)}
