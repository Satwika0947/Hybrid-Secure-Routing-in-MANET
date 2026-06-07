# -*- coding: utf-8 -*-
# routing.py — Hybrid Routing + Security + GSO Optimization

from collections import deque
from gsa import gso_best_path
from security import is_path_secure, filter_trusted


def build_graph(nodes, comm_range):
    """
    Build adjacency list using ONLY trusted (non-malicious, alive) nodes.
    Security layer: malicious nodes are excluded from the graph entirely.
    """
    trusted = filter_trusted(nodes)
    trusted_ids = {n.id for n in trusted}

    graph = {n.id: [] for n in trusted}
    for i, a in enumerate(trusted):
        for b in trusted[i + 1:]:
            if a.distance_to(b) <= comm_range:
                graph[a.id].append(b.id)
                graph[b.id].append(a.id)

    return graph, trusted_ids


def bfs_paths(graph, src, dst, max_paths=6):
    """
    BFS to find multiple short paths from src to dst.
    Returns list of paths (each path = list of node IDs).
    """
    if src not in graph or dst not in graph:
        return []

    paths   = []
    queue   = deque([[src]])
    visited = set()

    while queue and len(paths) < max_paths:
        path = queue.popleft()
        node = path[-1]

        if node == dst:
            paths.append(path)
            continue

        if node in visited:
            continue
        visited.add(node)

        for nbr in graph.get(node, []):
            if nbr not in path:
                queue.append(path + [nbr])

    return paths


def hybrid_route(nodes, comm_range, src_id, dst_id):
    """
    Hybrid Secure Routing:

    Step 1 — SECURITY: Build graph excluding all malicious nodes
    Step 2 — ROUTING:  Find candidate paths via BFS
                       Try cluster-based paths first (via CH/GW nodes)
                       Fall back to direct paths if none found
    Step 3 — OPTIMIZATION: Use GSO to score & pick the best path
                            (distance + energy + hops + trust)

    Returns (best_path, method) or (None, 'no_route')
    """
    nodes_by_id = {n.id: n for n in nodes}

    # Step 1: Security — build trusted-only graph
    graph, trusted_ids = build_graph(nodes, comm_range)

    if src_id not in trusted_ids or dst_id not in trusted_ids:
        return None, "no_route"

    # Step 2: Routing — find candidate paths
    candidates = bfs_paths(graph, src_id, dst_id, max_paths=6)

    if not candidates:
        return None, "no_route"

    # Extra security check — verify no malicious node slipped in
    secure_candidates = [p for p in candidates if is_path_secure(p, nodes_by_id)]

    if not secure_candidates:
        return None, "no_secure_route"

    # Prefer cluster-based paths (through CH or GW nodes)
    cluster_paths = [
        p for p in secure_candidates
        if any(nodes_by_id[nid].role in ("cluster_head", "gateway")
               for nid in p[1:-1])
    ]

    # Step 3: Optimization — GSO picks best path
    if cluster_paths:
        best   = gso_best_path(cluster_paths, nodes_by_id)
        method = "hybrid-cluster"
    else:
        best   = gso_best_path(secure_candidates, nodes_by_id)
        method = "hybrid-direct"

    return best, method
