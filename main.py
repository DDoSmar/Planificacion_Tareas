from collections import deque
from typing import Dict, List

TaskGraph = Dict[str, Dict]

def topological_sort(tasks: TaskGraph) -> List[str]:
    indeg = {t: 0 for t in tasks}
    succ = {t: [] for t in tasks}
    for t, info in tasks.items():
        for d in info.get("deps", []):
            succ[d].append(t)
            indeg[t] += 1
    q = deque([t for t in tasks if indeg[t] == 0])
    order = []
    while q:
        n = q.popleft()
        order.append(n)
        for s in succ[n]:
            indeg[s] -= 1
            if indeg[s] == 0:
                q.append(s)
    if len(order) != len(tasks):
        raise ValueError("Dependencias con ciclo detectadas")
    return order

def compute_cpm(tasks: TaskGraph):
    order = topological_sort(tasks)
    succ = {t: [] for t in tasks}
    for t, info in tasks.items():
        for d in info.get("deps", []):
            succ[d].append(t)

    ES, EF, LS, LF = {}, {}, {}, {}
    for t in order:
        es = 0
        for p in tasks[t].get("deps", []):
            es = max(es, EF[p])
        ES[t] = es
        EF[t] = es + tasks[t]["dur"]

    project_duration = max(EF.values())
    for t in reversed(order):
        lf = project_duration
        if succ[t]:
            lf = min(LS[s] for s in succ[t])
        LF[t] = lf
        LS[t] = LF[t] - tasks[t]["dur"]

    slack = {t: LS[t] - ES[t] for t in tasks}
    critical_path = [t for t in order if slack[t] == 0]
    return ES, EF, LS, LF, slack, project_duration, critical_path

def sample_tasks() -> TaskGraph:
    return {
        "Analisis":     {"dur": 3,  "cost": 300,  "deps": []},
        "Diseno":       {"dur": 4,  "cost": 400,  "deps": ["Analisis"]},
        "Desarrollo":   {"dur": 10, "cost": 1200, "deps": ["Diseno"]},
        "Pruebas":      {"dur": 5,  "cost": 500,  "deps": ["Desarrollo"]},
        "Documentacion":{"dur": 2,  "cost": 150,  "deps": ["Desarrollo"]},
        "Despliegue":   {"dur": 1,  "cost": 100,  "deps": ["Pruebas", "Documentacion"]},
    }

if __name__ == "__main__":
    tasks = sample_tasks()
    ES, EF, LS, LF, slack, total, crit = compute_cpm(tasks)
    print("Duración total del proyecto:", total, "días")
    print("\nResultados por tarea:")
    for t in tasks:
        print(f"{t}: ES={ES[t]}, EF={EF[t]}, LS={LS[t]}, LF={LF[t]}, holgura={slack[t]}")
    print("\nRuta crítica:", " -> ".join(crit))
