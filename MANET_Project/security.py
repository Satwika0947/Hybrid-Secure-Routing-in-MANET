# -*- coding: utf-8 -*-
# security.py — Security module for MANET (malicious node detection & filtering)

def detect_malicious(nodes):
    """Return list of malicious node IDs detected in the network."""
    return [n.id for n in nodes if n.malicious]


def filter_trusted(nodes):
    """Return only trusted (non-malicious, alive) nodes."""
    return [n for n in nodes if not n.malicious and n.is_alive()]


def is_path_secure(path, nodes_by_id):
    """Check if every node in a path is trusted."""
    return all(not nodes_by_id[nid].malicious for nid in path)


def security_report(nodes):
    """Return a summary dict of network security status."""
    total     = len(nodes)
    malicious = detect_malicious(nodes)
    trusted   = total - len(malicious)
    return {
        "total_nodes"       : total,
        "trusted_nodes"     : trusted,
        "malicious_nodes"   : len(malicious),
        "malicious_ids"     : malicious,
        "network_secure"    : len(malicious) == 0,
    }
