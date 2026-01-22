import json
import pandas as pd

def compare_results():
    try:
        with open('smart-retrieval-poc/tests/evaluation_report_prev.json') as f:
            prev = json.load(f)
        with open('smart-retrieval-poc/tests/evaluation_report.json') as f:
            curr = json.load(f)
    except FileNotFoundError:
        print("Previous report not found. Cannot compare.")
        return

    # Convert to dict for easier lookup
    prev_map = {p['id']: p for p in prev}
    
    print("\n# ⏱️ Performance Comparison (Parallel vs Sequential)\n")
    print("| Query ID | Type | Prev Time (s) | New Time (s) | Improvement |")
    print("|----------|------|---------------|--------------|-------------|")
    
    total_prev = 0
    total_curr = 0

    for c in curr:
        p = prev_map.get(c['id'])
        if p:
            diff = p['duration'] - c['duration']
            percent = (diff / p['duration']) * 100 if p['duration'] > 0 else 0
            emoji = "🟢" if diff > 0 else "🔴"
            
            print(f"| {c['id']} | {c['type']} | {p['duration']} | {c['duration']} | {emoji} {percent:.1f}% |")
            
            total_prev += p['duration']
            total_curr += c['duration']
    
    avg_improvement = ((total_prev - total_curr) / total_prev) * 100 if total_prev > 0 else 0
    print(f"\n**Overall Improvement:** {avg_improvement:.1f}% (Total: {total_prev:.1f}s -> {total_curr:.1f}s)")

if __name__ == "__main__":
    compare_results()
