import math, random
from typing import Optional
from ..domain.request import Request

class Device:
    def __init__(self, device_id: int, lambda_rate: float, seed: int):
        self.device_id = device_id; self.lambda_rate = lambda_rate; self.rng = random.Random(seed)
        self.current_request: Optional[Request] = None; self.busy_since: Optional[float] = None; self.busy_time_total = 0.0
    def is_busy(self) -> bool: return self.current_request is not None
    def start_service(self, request: Request, t: float) -> None:
        if self.is_busy(): raise RuntimeError('прибор уже занят')
        self.current_request, self.busy_since = request, t; request.mark_processing(t)
    def service_time(self) -> float: return -math.log(max(self.rng.random(), 1e-12)) / self.lambda_rate
    def finish_service(self, t: float) -> Request:
        if self.current_request is None or self.busy_since is None: raise RuntimeError('прибор свободен')
        request = self.current_request; self.busy_time_total += t - self.busy_since
        request.mark_completed(t); self.current_request, self.busy_since = None, None
        return request
