from __future__ import annotations
import re
from typing import Iterable, Iterator, Optional
from datetime import datetime
from .models import LogEntry

class LogParser:
    """Parse .log lines into LogEntry objects.
    
    Supported levels: INFO, WARNING, ERROR (case-insensitive).
    Tries multiple timestamp formats commonly seen in logs.
    Malformed lines are yielded as level='UNKNOWN' with timestamp=None.
    """

    LEVELS = {"INFO", "WARNING", "ERROR"}
    # Example formats:
    # 2025-08-19 14:03:55,123 [INFO] Message
    # 2025-08-19 14:03:55 [ERROR] Message
    # [2025-08-19 14:03:55] WARNING: Message
    # INFO 2025-08-19 14:03:55 Something happened
    # 2025-08-19T14:03:55Z INFO Something
    # Fallback: no ts -> None

    _ts_patterns = [
        "%Y-%m-%d %H:%M:%S,%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S",
    ]

    # Regex attempts to capture [timestamp]? [level] message in flexible ways
    _regexes = [
        re.compile(r"^(?P<ts>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:,\d+|Z)?)\s*\[?(?P<level>INFO|WARNING|ERROR)\]?[:\- ]\s*(?P<msg>.*)$", re.IGNORECASE),
        re.compile(r"^\[(?P<ts>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]\s*(?P<level>INFO|WARNING|ERROR)[:\- ]\s*(?P<msg>.*)$", re.IGNORECASE),
        re.compile(r"^(?P<level>INFO|WARNING|ERROR)\s+(?P<ts>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:,\d+|Z)?)\s+(?P<msg>.*)$", re.IGNORECASE),
        re.compile(r"^(?P<level>INFO|WARNING|ERROR)[:\- ]\s*(?P<msg>.*)$", re.IGNORECASE),  # no timestamp
    ]

    def _parse_ts(self, text: str) -> Optional[datetime]:
        for fmt in self._ts_patterns:
            try:
                return datetime.strptime(text, fmt)
            except Exception:
                continue
        return None

    def parse_lines(self, lines: Iterable[str]) -> Iterator[LogEntry]:
        for raw in lines:
            line = raw.rstrip("\n")
            matched = None
            for rx in self._regexes:
                matched = rx.match(line)
                if matched:
                    break
            if not matched:
                yield LogEntry(None, "UNKNOWN", line, raw)
                continue

            gd = matched.groupdict()
            ts = self._parse_ts(gd.get("ts")) if gd.get("ts") else None
            level = gd.get("level", "UNKNOWN").upper()
            if level not in self.LEVELS:
                level = "UNKNOWN"
            msg = gd.get("msg", "").strip()
            yield LogEntry(ts, level, msg, raw)

    def parse_file(self, path: str) -> Iterator[LogEntry]:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for entry in self.parse_lines(f):
                yield entry
