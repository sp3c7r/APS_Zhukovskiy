import heapq
from dataclasses import dataclass, field
from typing import Optional

@dataclass(order=True)
class Event:
    time: float
    order: int
    event_type: str = field(compare=False)
    source_id: Optional[int] = field(default=None, compare=False)
    device_id: Optional[int] = field(default=None, compare=False)

class EventCalendar:
    def __init__(self): self._events: list[Event] = []; self._counter = 0
    def schedule(self, event_type: str, time: float, *, source_id=None, device_id=None) -> None:
        self._counter += 1
        heapq.heappush(self._events, Event(time, self._counter, event_type, source_id, device_id))
    def next(self) -> Event: return heapq.heappop(self._events)
    def is_empty(self) -> bool: return not self._events
    def snapshot(self) -> list[Event]: return sorted(self._events)
