from dataclasses import dataclass

@dataclass
class Config:
    sources_count: int = 2
    a: float = 0.5
    b: float = 1.5
    lambda_rate: float = 0.8
    devices_count: int = 2
    buffer_capacity: int = 5
    max_requests: int = 100
    seed: int = 42

    def validate(self) -> None:
        if self.sources_count < 1 or self.devices_count < 1:
            raise ValueError('sources_count и devices_count должны быть не меньше 1')
        if self.buffer_capacity < 1 or self.max_requests < 1:
            raise ValueError('buffer_capacity и max_requests должны быть больше 0')
        if self.a < 0 or self.b < self.a:
            raise ValueError('должно выполняться 0 <= a <= b')
        if self.lambda_rate <= 0:
            raise ValueError('lambda_rate должен быть больше 0')
