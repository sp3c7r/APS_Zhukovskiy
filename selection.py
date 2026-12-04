from ..domain.buffer import Buffer
from .device import Device

class SelectionDispatcher:
    def __init__(self, buffer: Buffer, devices: list[Device]):
        self.buffer, self.devices, self.device_pointer = buffer, devices, 0
    def select_device(self) -> Device | None:
        for offset in range(len(self.devices)):
            i = (self.device_pointer + offset) % len(self.devices)
            if not self.devices[i].is_busy(): self.device_pointer = (i + 1) % len(self.devices); return self.devices[i]
        return None
    def dispatch(self, t: float) -> list[tuple[Device, float, str]]:
        assigned = []
        while not self.buffer.is_empty():
            device = self.select_device()
            if device is None: break
            request = max((r for r in self.buffer.slots if r is not None), key=lambda r: (r.time_buffered, r.request_id))
            index = next(i for i, r in enumerate(self.buffer.slots) if r is request)
            self.buffer.remove(index); device.start_service(request, t)
            assigned.append((device, t + device.service_time(), request.request_id))
        return assigned
