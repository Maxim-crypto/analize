from __future__ import annotations
import argparse
from datetime import datetime
from .parser import LogParser
from .analyzer import LogAnalyzer
from .visualizer import LogVisualizer
from .report import save_json

def parse_args():
    p = argparse.ArgumentParser(description="Log Analyzer CLI")
    p.add_argument("logfile", help="Path to .log file")
    p.add_argument("--keyword", help="Filter keyword", default=None)
    p.add_argument("--start", help="Start datetime (YYYY-MM-DD HH:MM:SS)", default=None)
    p.add_argument("--end", help="End datetime (YYYY-MM-DD HH:MM:SS)", default=None)
    p.add_argument("--levels", help="Comma-separated levels (INFO,WARNING,ERROR)", default=None)
    p.add_argument("--json", help="Path to save JSON summary", default=None)
    p.add_argument("--bar", help="Path to save bar chart (png)", default=None)
    p.add_argument("--timeline", help="Path to save timeline chart (png)", default=None)
    p.add_argument("--bucket", help="Timeline bucket: minute|hour|day", default="minute")
    return p.parse_args()

def main():
    args = parse_args()
    start = datetime.strptime(args.start, "%Y-%m-%d %H:%M:%S") if args.start else None
    end = datetime.strptime(args.end, "%Y-%m-%d %H:%M:%S") if args.end else None
    levels = [s.strip() for s in args.levels.split(",")] if args.levels else None

    parser = LogParser()
    entries = list(parser.parse_file(args.logfile))

    analyzer = LogAnalyzer(entries)
    if any([args.keyword, start, end, levels]):
        entries = analyzer.filter(keyword=args.keyword, start=start, end=end, levels=levels)
        analyzer = LogAnalyzer(entries)

    summary = analyzer.summary()
    if args.json:
        save_json(summary, args.json)

    viz = LogVisualizer(entries)
    if args.bar:
        viz.save_counts_bar(args.bar)
    if args.timeline:
        viz.save_timeline(args.timeline, bucket=args.bucket)

    # Print to stdout for quick view
    import json as _json
    print(_json.dumps(summary, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
