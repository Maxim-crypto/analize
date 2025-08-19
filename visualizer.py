from __future__ import annotations
import json
from typing import List, Iterable, Optional
from datetime import datetime
import matplotlib
matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt
from .models import LogEntry

class LogVisualizer:
    def __init__(self, entries: Iterable[LogEntry]):
        self.entries = list(entries)

    def save_counts_bar(self, out_path: str):
        levels = ["INFO", "WARNING", "ERROR", "UNKNOWN"]
        counts = {lvl: 0 for lvl in levels}
        for e in self.entries:
            counts[e.level] = counts.get(e.level, 0) + 1
        xs = list(counts.keys())
        ys = [counts[x] for x in xs]
        plt.figure()
        plt.bar(xs, ys)
        plt.title("Log entries by level")
        plt.xlabel("Level")
        plt.ylabel("Count")
        plt.tight_layout()
        plt.savefig(out_path)
        plt.close()

    def save_timeline(self, out_path: str, bucket: str = "minute"):
        # bucket can be 'minute', 'hour', 'day'
        buckets = {}
        for e in self.entries:
            if e.timestamp is None:
                continue
            ts = e.timestamp
            if bucket == "day":
                key = ts.replace(hour=0, minute=0, second=0, microsecond=0)
            elif bucket == "hour":
                key = ts.replace(minute=0, second=0, microsecond=0)
            else:
                key = ts.replace(second=0, microsecond=0)
            buckets[key] = buckets.get(key, 0) + 1
        xs = sorted(buckets.keys())
        ys = [buckets[x] for x in xs]
        plt.figure()
        plt.plot(xs, ys, marker="o")
        plt.title(f"Log frequency over time ({bucket})")
        plt.xlabel("Time")
        plt.ylabel("Entries")
        plt.tight_layout()
        plt.savefig(out_path)
        plt.close()
