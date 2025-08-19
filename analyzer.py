from __future__ import annotations
from typing import Iterable, Dict, List, Optional, Tuple
from collections import Counter
from datetime import datetime
from .models import LogEntry

class LogAnalyzer:
    def __init__(self, entries: Iterable[LogEntry]):
        self._entries: List[LogEntry] = list(entries)

    @property
    def entries(self) -> List[LogEntry]:
        return self._entries

    def counts_by_level(self) -> Dict[str, int]:
        c = Counter(e.level for e in self._entries)
        return dict(c)

    def filter(
        self,
        keyword: Optional[str] = None,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        levels: Optional[List[str]] = None,
    ) -> List[LogEntry]:
        res: List[LogEntry] = []
        levels_set = set(l.upper() for l in levels) if levels else None
        for e in self._entries:
            if levels_set and e.level not in levels_set:
                continue
            if keyword and keyword.lower() not in e.raw.lower():
                continue
            if start and (e.timestamp is None or e.timestamp < start):
                continue
            if end and (e.timestamp is None or e.timestamp > end):
                continue
            res.append(e)
        return res

    def summary(self) -> Dict[str, object]:
        total = len(self._entries)
        with_ts = [e for e in self._entries if e.timestamp is not None]
        first = min(with_ts, key=lambda e: e.timestamp).timestamp.isoformat() if with_ts else None
        last = max(with_ts, key=lambda e: e.timestamp).timestamp.isoformat() if with_ts else None
        errors = [e.message for e in self._entries if e.level == "ERROR"]
        common_errors = Counter(errors).most_common(5)
        return {
            "total_entries": total,
            "first_log": first,
            "last_log": last,
            "counts_by_level": self.counts_by_level(),
            "common_errors": common_errors,
        }
