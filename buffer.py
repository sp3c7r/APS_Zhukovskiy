from typing import Optional
from .request import Request

class Buffer:
    def __init__(self, capacity: int):
        self.slots: list[Optional[Request]] = [None] * capacity

    @property
    def capacity(self) -> int: return len(self.slots)
    @property
    def size(self) -> int: return sum(x is not None for x in self.slots)
    def get(self, index: int) -> Optional[Request]: return self.slots[index]
    def put(self, index: int, request: Request) -> None: self.slots[index] = request
    def remove(self, index: int) -> Request:
        request = self.slots[index]
        if request is None: raise IndexError('попытка удалить пустую ячейку буфера')
        self.slots[index] = None
        return request
    def is_full(self) -> bool: return self.size == self.capacity
    def is_empty(self) -> bool: return self.size == 0
    def snapshot(self) -> list[Optional[str]]:
        return [r.request_id if r else None for r in self.slots]
