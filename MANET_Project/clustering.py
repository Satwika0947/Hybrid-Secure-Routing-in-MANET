# clustering.py — Cluster formation for MANET

def form_clusters(nodes, comm_range):
    """
    Simple energy-based clustering:
    - Nodes with highest energy in a neighbourhood become Cluster Heads (CH).
    - Remaining nodes within range of a CH become members.
    - Nodes in range of 2+ CHs become Gateways (GW).
    Returns list of cluster-head nodes.
    """
    # Reset roles
    for n in nodes:
        n.role = "member"
        n.cluster_id = None

    # Build neighbour map
    neighbours = {n.id: [] for n in nodes}
    for i, a in enumerate(nodes):
        for b in nodes[i+1:]:
            if a.distance_to(b) <= comm_range:
                neighbours[a.id].append(b)
                neighbours[b.id].append(a)

    # Elect cluster heads: a node becomes CH if it has higher energy
    # than all its neighbours (local maximum)
    cluster_heads = []
    for node in nodes:
        if node.malicious or not node.is_alive():
            continue
        nbrs = neighbours[node.id]
        if not nbrs or node.energy >= max(n.energy for n in nbrs):
            node.role = "cluster_head"
            node.cluster_id = node.id
            cluster_heads.append(node)

    # Assign members to nearest CH
    for node in nodes:
        if node.role == "cluster_head":
            continue
        best_ch = None
        best_dist = float('inf')
        for ch in cluster_heads:
            d = node.distance_to(ch)
            if d <= comm_range and d < best_dist:
                best_dist = d
                best_ch = ch
        if best_ch:
            node.cluster_id = best_ch.id

    # Mark gateways: members connected to 2+ different clusters
    for node in nodes:
        if node.role != "member":
            continue
        connected_clusters = set()
        for nbr in neighbours[node.id]:
            if nbr.cluster_id is not None:
                connected_clusters.add(nbr.cluster_id)
        if len(connected_clusters) >= 2:
            node.role = "gateway"

    return cluster_heads
