import heapq
import math

class MapGraph:
    def __init__(self, world_w=2000.0, world_h=2000.0):
        self.world_w = world_w      
        self.world_h = world_h
        self.nodes = {}             
        self.adj = {}               

    def add_node(self, name, nx, ny):
        self.nodes[name] = (nx, ny)
        self.adj.setdefault(name, {})

    def remove_node(self, name):
        self.nodes.pop(name, None)
        for nb in self.adj.pop(name, {}):
            self.adj[nb].pop(name, None)

    def straight(self, a, b):
        (x1, y1), (x2, y2) = self.nodes[a], self.nodes[b]
        return math.hypot((x1 - x2) * self.world_w, (y1 - y2) * self.world_h)

    def add_road(self, a, b, factor=1.0):
        w = self.straight(a, b) * factor
        self.adj[a][b] = w
        self.adj[b][a] = w

    def dijkstra(self, source):
        dist = {n: math.inf for n in self.nodes}
        prev = {}
        dist[source] = 0.0
        pq = [(0.0, source)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, w in self.adj[u].items():
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
        return dist, prev

    @staticmethod
    def build_path(prev, src, dst):
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return path[::-1]


def _leg(graph, dist, prev, a, b):
    return {"from": a, "to": b, "dist": dist[b],
            "path": MapGraph.build_path(prev, a, b)}


def solve_in_order(graph, start, dests):
    legs, cur = [], start
    for d in dests:
        dist, prev = graph.dijkstra(cur)
        legs.append(_leg(graph, dist, prev, cur, d))
        cur = d
    return {"order": [start] + list(dests), "legs": legs,
            "total": sum(l["dist"] for l in legs)}


def solve_greedy(graph, start, dests):
    remaining, legs, order, cur = set(dests), [], [start], start
    while remaining:
        dist, prev = graph.dijkstra(cur)
        nxt = min(remaining, key=lambda n: dist[n])   # inti greedy
        legs.append(_leg(graph, dist, prev, cur, nxt))
        order.append(nxt)
        remaining.remove(nxt)
        cur = nxt
    return {"order": order, "legs": legs,
            "total": sum(l["dist"] for l in legs)}