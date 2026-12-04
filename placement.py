from ..domain.buffer import Buffer
from ..domain.request import Request
from .statistics import StatisticsCollector

class PlacementDispatcher:
    def __init__(self, buffer: Buffer, statistics: StatisticsCollector):
        self.buffer, self.statistics, self.buffer_pointer = buffer, statistics, 0
    def put(self, request: Request, t: float) -> tuple[Request | None, str]:
        if not self.buffer.is_full():
            for offset in range(self.buffer.capacity):
                index = (self.buffer_pointer + offset) % self.buffer.capacity
                if self.buffer.get(index) is None:
                    request.mark_buffered(t); self.buffer.put(index, request); self.buffer_pointer = (index + 1) % self.buffer.capacity
                    return None, f'Д1ОЗ1: {request.request_id} -> ячейка {index}; УБ={self.buffer_pointer}'
        oldest = min((i for i, r in enumerate(self.buffer.slots) if r is not None), key=lambda i: self.buffer.slots[i].time_buffered)
        rejected = self.buffer.remove(oldest); self.statistics.record_rejected(rejected, t)
        request.mark_buffered(t); self.buffer.put(oldest, request); self.buffer_pointer = (oldest + 1) % self.buffer.capacity
        return rejected, f'Д1ОО3: {rejected.request_id} вытеснена; {request.request_id} -> ячейка {oldest}'
