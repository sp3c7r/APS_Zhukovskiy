import statistics
from ..domain.request import Request
from .device import Device

class StatisticsCollector:
    def __init__(self, devices_count: int, sources_count: int):
        self.generated_by_source=[0]*sources_count; self.rejected_by_source=[0]*sources_count; self.processed_by_source=[0]*sources_count
        self.wait_times=[]; self.service_times=[]; self.system_times=[]
    def record_generated(self, request: Request) -> None: self.generated_by_source[request.source_id] += 1
    def record_rejected(self, request: Request, t: float) -> None:
        self.rejected_by_source[request.source_id] += 1; request.mark_refused(t); self.system_times.append(t-request.time_created)
    def record_finished(self, request: Request, t: float) -> None:
        self.processed_by_source[request.source_id] += 1
        if request.time_buffered is not None and request.time_start is not None: self.wait_times.append(request.time_start-request.time_buffered)
        if request.time_start is not None: self.service_times.append(t-request.time_start)
        self.system_times.append(t-request.time_created)
    def summary(self, end_time: float, devices: list[Device]) -> dict:
        mean=lambda x: statistics.fmean(x) if x else 0.0; generated=sum(self.generated_by_source); rejected=sum(self.rejected_by_source)
        return {'generated':generated,'processed':sum(self.processed_by_source),'rejected':rejected,'reject_probability':rejected/generated if generated else 0.0,'avg_wait':mean(self.wait_times),'avg_service':mean(self.service_times),'avg_system_time':mean(self.system_times),'wait_variance':statistics.pvariance(self.wait_times) if len(self.wait_times)>1 else 0.0,'service_variance':statistics.pvariance(self.service_times) if len(self.service_times)>1 else 0.0,'device_load':[d.busy_time_total/end_time if end_time else 0.0 for d in devices],'end_time':end_time}
