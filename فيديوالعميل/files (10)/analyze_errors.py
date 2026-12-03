"""Flags suspicious events in crossings_log.csv (run after the main script)."""
import csv, sys, collections
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "crossings_log.csv", encoding="utf-8")))
ev = [(float(r["Timestamp (sec)"]), int(r["Frame Index"]), int(r["Track ID"]), r["Direction"]) for r in rows]
print("IN:", sum(e[3] == "IN" for e in ev), "OUT:", sum(e[3] == "OUT" for e in ev), "events:", len(ev))
by = collections.defaultdict(list)
for e in ev: by[e[2]].append(e)
print("\n[Jitter / double count] same ID crossing again within 1.0s:")
for tid, l in by.items():
    for a, b in zip(l, l[1:]):
        if b[0] - a[0] <= 1.0:
            print(f"  ID {tid}: {a[3]}@{a[0]:.2f}s (frame {a[1]}) -> {b[3]}@{b[0]:.2f}s (frame {b[1]})")
print("\n[Same-frame multiple events] (check visually: two real people or one split ID?):")
fr = collections.defaultdict(list)
for e in ev: fr[e[1]].append(e)
for k, l in fr.items():
    if len(l) > 1: print(f"  frame {k} ({l[0][0]:.2f}s):", [(x[2], x[3]) for x in l])
