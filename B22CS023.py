import random
from collections import defaultdict, Counter, deque
import sys
sys.setrecursionlimit(3000)
random.seed(0)

class KnownGraph:
    def __init__(self, colors):
        self.adj = defaultdict(set)        
        self.colors = list(colors)         
        self.node_colors = {}              
        self.precolored = set()           

    def ensure_node(self, n):
        if n not in self.node_colors:
            self.node_colors[n] = None

    def add_edge(self, u, v):
        self.ensure_node(u); self.ensure_node(v)
        self.adj[u].add(v); self.adj[v].add(u)

    def update_color(self, n, color, from_engine=False, precolored=False):
        self.ensure_node(n)
        if precolored:
            self.precolored.add(n)
        self.node_colors[n] = color

    def neighbors(self, n):
        return set(self.adj.get(n, []))

    def known_nodes(self):
        return list(self.node_colors.keys())

    def uncolored_nodes(self):
        return [n for n, c in self.node_colors.items() if c is None]

    def colored_nodes(self):
        return [n for n, c in self.node_colors.items() if c is not None]


class CSPBacktracker:

    def __init__(self, known_graph):
        self.kg = known_graph
        self.domains = {n: set(self.kg.colors) for n in self.kg.known_nodes()}
        self.assignments = {n: self.kg.node_colors.get(n) for n in self.kg.known_nodes()}
        for n, col in self.assignments.items():
            if col is not None:
                self.domains[n] = {col}

    def consistent(self, var, val):
        for nb in self.kg.neighbors(var):
            if self.assignments.get(nb) == val:
                return False
        return True

    def select_unassigned_var(self):
        unassigned = [n for n in self.assignments if self.assignments[n] is None]
        if not unassigned:
            return None
        mrv_list = []
        for n in unassigned:
            dom = self.domains.get(n, set())
            if not dom:
                return n
            neighbor_dom_sum = sum(len(self.domains.get(nb, [])) for nb in self.kg.neighbors(n) if self.assignments[nb] is None)
            mrv_list.append((len(dom), -neighbor_dom_sum, -len(self.kg.neighbors(n)), n))
        mrv_list.sort()
        best_count = mrv_list[0][0]
        best_neighbor_dom = mrv_list[0][1]
        best_degree = mrv_list[0][2]
        candidates = [t for t in mrv_list if t[0]==best_count and t[1]==best_neighbor_dom and t[2]==best_degree]
        return random.choice(candidates)[3] if candidates else mrv_list[0][3]


    def order_domain_values(self, var):
        vals = list(self.domains.get(var, []))
        def constraining_score(v):
            s = 0
            for nb in self.kg.neighbors(var):
                if self.assignments.get(nb) is None:
                    if v in self.domains.get(nb, set()):
                        s += 1
            return s
        vals.sort(key=lambda v: constraining_score(v))
        grouped = []
        last_score = None
        bucket = []
        for v in vals:
            s = constraining_score(v)
            if last_score is None or s == last_score:
                bucket.append(v)
            else:
                random.shuffle(bucket)
                grouped.extend(bucket)
                bucket = [v]
            last_score = s
        if bucket:
            random.shuffle(bucket); grouped.extend(bucket)
        return grouped

    def forward_check(self, var, val, removals):
        for nb in self.kg.neighbors(var):
            if self.assignments.get(nb) is None:
                if val in self.domains.get(nb, set()):
                    self.domains[nb].remove(val)
                    removals.append((nb, val))
                    if not self.domains[nb]:
                        return False
        return True

    def restore(self, removals):
        for (v, val) in removals:
            self.domains[v].add(val)

    def backtrack(self, limit=100000):
        for n, col in self.assignments.items():
            if col is not None:
                for nb in self.kg.neighbors(n):
                    if self.assignments.get(nb) == col:
                        return False
        if all(self.assignments[n] is not None for n in self.assignments):
            return True
        var = self.select_unassigned_var()
        if var is None:
            return True
        if not self.domains.get(var):
            return False
        for val in self.order_domain_values(var):
            if self.consistent(var, val):
                self.assignments[var] = val
                removals = []
                saved = []
                if not self.forward_check(var, val, removals):
                    self.restore(removals)
                    self.assignments[var] = None
                    continue
                result = self.backtrack(limit)
                if result:
                    return True
                self.restore(removals)
                self.assignments[var] = None
        return False

    def solve(self):
        self.domains = {n: set(self.domains.get(n, set())) for n in self.domains}
        self.assignments = {n: (self.assignments.get(n)) for n in self.assignments}
        ok = self.backtrack()
        return ok, dict(self.assignments)


class B22CS023:

    def __init__(self, initial_state):
        colors = initial_state.get('available_colors', [])
        if not colors:
            colors = ['Red', 'Green', 'Blue']
        self.kg = KnownGraph(colors)
        self.current_node = initial_state.get('current_node')
        self.kg.ensure_node(self.current_node)

        self.visit_queue = deque()     
        self.seen_order = []           
        self.assign_history = []       
        self._debug = False             
        self.visited_nodes = set()     
        self.done_nodes = set()


        self._integrate_observation(initial_state)

        if self._debug:
            print("[B22CS023] Agent initialized at node:", self.current_node)

    def _integrate_observation(self, visible_state):
        nodes = visible_state.get('visible_graph', {}).get('nodes', [])
        edges = visible_state.get('visible_graph', {}).get('edges', [])
        node_colors = visible_state.get('node_colors', {})

        for n in nodes:
            self.kg.ensure_node(n)
            if n not in self.seen_order:
                self.seen_order.append(n)
            # record color if visible
            col = node_colors.get(n)
            if col is not None:
                self.kg.update_color(n, col, from_engine=True)

        for u, v in edges:
            self.kg.add_edge(u, v)

        # Add uncolored nodes to visit queue if not already present
        for n in nodes:
            if self.kg.node_colors[n] is None and n not in self.visit_queue:
                self.visit_queue.append(n)

# -------------------------
    def get_next_move(self, visible_state):
        self._integrate_observation(visible_state)
        self.current_node = visible_state.get('current_node', self.current_node)
        visible_nodes = set(visible_state.get('visible_graph', {}).get('nodes', []))

        solver = CSPBacktracker(self.kg)
        success, assignments = solver.solve()
        target_nodes = [n for n, c in assignments.items() if self.kg.node_colors.get(n) is None]

        done_nodes = getattr(self, 'done_nodes', set())
        target_nodes = [n for n in target_nodes if n not in done_nodes]

        next_node = None
        if target_nodes:
            queue = deque([(self.current_node, [])])
            seen = {self.current_node}
            while queue:
                node, path = queue.popleft()
                if node in target_nodes:
                    next_node = path[0] if path else node
                    break
                for nb in self.kg.neighbors(node):
                    if nb not in seen:
                        seen.add(nb)
                        queue.append((nb, path + [nb]))

        if next_node is None:
            next_node = self._nearest_unvisited_node(visible_nodes)

        if next_node is None or next_node == self.current_node:
            neighbors = list(self.kg.neighbors(self.current_node))
            next_node = random.choice(neighbors) if neighbors else self.current_node

        self.current_node = next_node
        self.visited_nodes.add(next_node)

        return {'action': 'move', 'node': next_node}

    def _nearest_unvisited_node(self, visible_nodes=None):
        if visible_nodes is None:
            visible_nodes = set(self.kg.known_nodes())

        queue = deque([(self.current_node, [])])
        seen = {self.current_node}

        done_nodes = getattr(self, 'done_nodes', set())

        while queue:
            node, path = queue.popleft()
            if (self.kg.node_colors.get(node) is None
                and node in visible_nodes
                and node not in self.visited_nodes
                and node not in done_nodes):
                return path[0] if path else node

            for nb in self.kg.neighbors(node):
                if nb not in seen:
                    seen.add(nb)
                    queue.append((nb, path + [nb]))

        uncolored = [n for n in self.kg.uncolored_nodes()
                    if n in visible_nodes
                    and n not in self.visited_nodes
                    and n not in done_nodes]
        if uncolored:
            return random.choice(uncolored)

        return None

    def get_color_for_node(self, node_to_color, visible_state):
        try:
            self._integrate_observation(visible_state)
            self.current_node = visible_state.get('current_node', self.current_node)
            visible_node_colors = visible_state.get('node_colors', {})
            reported_color = visible_node_colors.get(node_to_color)
            if reported_color is not None:
                self.kg.update_color(node_to_color, reported_color, from_engine=True)
                self.done_nodes.add(node_to_color)
                if node_to_color in self.visit_queue:
                    self.visit_queue.remove(node_to_color)
                return {'action': 'color', 'node': node_to_color, 'color': reported_color}
            recorded = self.kg.node_colors.get(node_to_color)
            if recorded is not None:
                return {'action': 'color', 'node': node_to_color, 'color': recorded}
            solver = CSPBacktracker(self.kg)
            success, assignments = solver.solve()

            if success and assignments.get(node_to_color) is not None:
                chosen = assignments[node_to_color]
                forbidden = {self.kg.node_colors[nb] for nb in self.kg.neighbors(node_to_color)
                            if self.kg.node_colors.get(nb)}
                if chosen in forbidden:
                    chosen = self._heuristic_pick_color(node_to_color, visible_state)
            else:
                chosen = self._heuristic_pick_color(node_to_color, visible_state)
            self.kg.update_color(node_to_color, chosen)
            self.assign_history.append(chosen)
            self.visited_nodes.add(node_to_color)
            self.done_nodes.add(node_to_color)
            if node_to_color in self.visit_queue:
                self.visit_queue.remove(node_to_color)

            return {'action': 'color', 'node': node_to_color, 'color': chosen}

        except Exception as e:
            fallback = visible_state.get('available_colors', self.kg.colors)
            fallback_color = fallback[0] if fallback else self.kg.colors[0]
            self.kg.update_color(node_to_color, fallback_color)
            self.done_nodes.add(node_to_color)
            return {'action': 'color', 'node': node_to_color, 'color': fallback_color}

    def _heuristic_pick_color(self, node, visible_state):
        used = set()
        visible_node_colors = visible_state.get('node_colors', {})
        for nb in self.kg.neighbors(node):
            col = self.kg.node_colors.get(nb)
            if col is None:
                col = visible_node_colors.get(nb)
            if col is not None:
                used.add(col)

        candidates = [c for c in self.kg.colors if c not in used]
        if not candidates:
            candidates = list(self.kg.colors)

        neighbor_counts = Counter()
        for nb in self.kg.neighbors(node):
            if self.kg.node_colors.get(nb) is None:
                for nn in self.kg.neighbors(nb):
                    col_nn = self.kg.node_colors.get(nn)
                    if col_nn:
                        neighbor_counts[col_nn] += 1
                for c in used:
                    neighbor_counts[c] += 1

        counts = Counter(self.assign_history)
        candidates.sort(key=lambda c: (counts.get(c, 0), neighbor_counts.get(c, 0), c))

        min_count = counts.get(candidates[0], 0)
        bucket = [c for c in candidates if counts.get(c, 0) == min_count]
        return random.choice(bucket)

