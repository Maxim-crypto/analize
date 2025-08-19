from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

@dataclass
class LogFilter:
    keyword: Optional[str] = None
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    levels: Optional[List[str]] = None
