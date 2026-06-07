# node.py — Node class for MANET simulation

import random
import math

class Node:
    """A single device (node) in the Mobile Ad Hoc Network."""

    def __init__(self, node_id, x, y, energy=100.0, malicious=False):
        self.id        = node_id    # Unique node ID
        self.x         = x         # X coordinate in simulation area
        self.y         = y         # Y coordinate
        self.energy    = energy    # Remaining energy (0–100)
        self.role      = "member"  # 'member', 'cluster_head', 'gateway'
        self.malicious = malicious # True = attacker node
        self.cluster_id = None     # Assigned cluster

    def consume_energy(self, amount=0.5):
        """Drain energy on packet transmit/receive."""
        self.energy = max(0.0, self.energy - amount)

    def is_alive(self):
        return self.energy > 0

    def distance_to(self, other):
        return math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)

    def __repr__(self):
        return (f"Node(id={self.id}, pos=({self.x:.0f},{self.y:.0f}), "
                f"energy={self.energy:.1f}, role={self.role}, mal={self.malicious})")


def generate_nodes(num_nodes, area_size=500, malicious_ratio=0.1):
    """
    Randomly place nodes in the area.
    malicious_ratio controls what fraction are attackers.
    """
    num_malicious = max(1, int(num_nodes * malicious_ratio))
    malicious_ids = set(random.sample(range(num_nodes), num_malicious))

    nodes = []
    for i in range(num_nodes):
        x = random.uniform(0, area_size)
        y = random.uniform(0, area_size)
        energy = random.uniform(60.0, 100.0)
        nodes.append(Node(i, x, y, energy, malicious=(i in malicious_ids)))
    return nodes


def load_nodes_from_csv(filepath):
    """Load nodes from a CSV with columns: id, x, y, energy, malicious"""
    import csv
    nodes = []
    with open(filepath, newline='') as f:
        for row in csv.DictReader(f):
            nodes.append(Node(
                node_id  = int(row['id']),
                x        = float(row['x']),
                y        = float(row['y']),
                energy   = float(row.get('energy', 100)),
                malicious= row.get('malicious', 'false').strip().lower() == 'true'
            ))
    return nodes
