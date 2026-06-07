# -*- coding: utf-8 -*-
# gsa.py — GSO Optimization + Security hybrid path scoring

import math

def score_path(path, nodes_by_id):
    """
    Score a path combining OPTIMIZATION + SECURITY:

    Optimization factors:
      - Total distance       (shorter = better)
      - Average node energy  (higher = better)
      - Hop count            (fewer = better)

    Security penalty:
      - Any malicious node in path = infinite score (path rejected)
      - Low energy nodes get penalized
    """
    if len(path) < 2:
        return float('inf')

    total_dist   = 0.0
    total_energy = 0.0

    for nid in path:
        node = nodes_by_id[nid]
        # SECURITY: immediately reject path with malicious node
        if node.malicious:
            return float('inf')
        # SECURITY: penalize dead/low-energy nodes
        if not node.is_alive():
            return float('inf')
        total_energy += node.energy

    for i in range(len(path) - 1):
        a = nodes_by_id[path[i]]
        b = nodes_by_id[path[i + 1]]
        total_dist += math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

    avg_energy = total_energy / len(path)
    hops       = len(path) - 1

    # Security trust score: ratio of trusted nodes (all must be trusted here)
    trust_score = 1.0  # already guaranteed above (no malicious passed)

    # Hybrid score: optimize distance+hops, reward energy+trust
    score = (0.5 * total_dist) + (2.0 * hops) - (0.4 * avg_energy) - (5.0 * trust_score)
    return score


def gso_best_path(candidate_paths, nodes_by_id):
    """
    Hybrid GSO + Security:
    - Filters out any path containing malicious nodes (security layer)
    - Scores remaining paths by distance, energy, hops (optimization layer)
    - Returns the best scoring secure path
    """
    if not candidate_paths:
        return None

    best_path  = None
    best_score = float('inf')

    for path in candidate_paths:
        s = score_path(path, nodes_by_id)
        if s < best_score:
            best_score = s
            best_path  = path

    return best_path  # None if all paths were insecure
