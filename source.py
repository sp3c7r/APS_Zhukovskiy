import random
from ..domain.request import Request

class InfiniteSource:
    CATEGORIES = ('MALWARE_ALERT', 'NETWORK_ANOMALY', 'AUTH_FAILURE')
    def __init__(self, source_id: int, a: float, b: float, seed: int):
        self.source_id, self.a, self.b = source_id, a, b
        self.rng = random.Random(seed); self.counter = 0
    def next_interval(self) -> float: return self.a + (self.b - self.a) * self.rng.random()
    def create_request(self, t: float) -> Request:
        self.counter += 1
        return Request(self.source_id, self.counter, self.rng.choice(self.CATEGORIES), 'security-event', t)
