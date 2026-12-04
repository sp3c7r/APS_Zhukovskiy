from dataclasses import dataclass
from typing import Optional

@dataclass
class Request:
    source_id: int
    sequence: int
    category: str
    payload: str
    time_created: float
    time_buffered: Optional[float] = None
    time_start: Optional[float] = None
    time_finished: Optional[float] = None
    status: str = 'CREATED'

    @property
    def request_id(self) -> str:
        return f'{self.source_id}.{self.sequence}'

    def mark_buffered(self, t: float) -> None:
        self.time_buffered, self.status = t, 'IN_BUFFER'

    def mark_processing(self, t: float) -> None:
        self.time_start, self.status = t, 'PROCESSING'

    def mark_completed(self, t: float) -> None:
        self.time_finished, self.status = t, 'COMPLETED'

    def mark_refused(self, t: float) -> None:
        self.time_finished, self.status = t, 'REFUSED'
