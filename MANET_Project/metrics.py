# metrics.py — Performance metrics for MANET simulation

def compute_pdr(delivered, dropped):
    """Packet Delivery Ratio = delivered / (delivered + dropped)"""
    total = delivered + dropped
    return round(delivered / total, 4) if total > 0 else 0.0


def summarise(results):
    """
    Given a results dict from simulate.py, return a flat summary dict.
    """
    delivered = sum(results["delivered"])
    dropped   = sum(results["dropped"])
    pdr       = compute_pdr(delivered, dropped)
    avg_delay = round(sum(results["delay"]) / len(results["delay"]), 4)
    avg_energy= round(sum(results["energy_consumed"]) / len(results["energy_consumed"]), 4)

    return {
        "total_delivered"  : delivered,
        "total_dropped"    : dropped,
        "pdr"              : pdr,
        "avg_delay_ms"     : avg_delay,
        "avg_energy_per_step": avg_energy,
        "malicious_detected": results["malicious_detected"],
        "routing_method"   : results.get("routing_method", "hybrid"),
    }
