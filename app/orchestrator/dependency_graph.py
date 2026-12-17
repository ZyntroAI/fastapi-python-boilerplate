from collections import defaultdict, deque

class DependencyGraph:
    def __init__(self):
        self.dependencies = defaultdict(set)

    def add_task(self, task_id: str, depends_on: list[str] | None = None):
        self.dependencies[task_id].update(depends_on or [])

    def validate(self) -> bool:
        nodes = set(self.dependencies)
        for deps in self.dependencies.values():
            missing = deps - nodes
            if missing:
                raise ValueError(f"Missing dependencies: {missing}")

        indegree = {n: len(deps) for n, deps in self.dependencies.items()}
        children = defaultdict(list)
        for node, deps in self.dependencies.items():
            for dep in deps:
                children[dep].append(node)

        queue = deque(n for n, d in indegree.items() if d == 0)
        visited = 0
        while queue:
            node = queue.popleft()
            visited += 1
            for child in children[node]:
                indegree[child] -= 1
                if indegree[child] == 0:
                    queue.append(child)

        if visited != len(nodes):
            raise ValueError("Dependency cycle detected")
        return True

    def ready_tasks(self, completed: set[str], submitted: set[str]) -> list[str]:
        return [t for t, deps in self.dependencies.items()
                if deps.issubset(completed) and t not in completed and t not in submitted]
