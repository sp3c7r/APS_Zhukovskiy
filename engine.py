import random
from .config import Config
from .domain import Buffer, EventCalendar
from .services import Device, InfiniteSource, PlacementDispatcher, SelectionDispatcher, StatisticsCollector

class Simulation:
    REQUEST_GENERATED='REQUEST_GENERATED'; DEVICE_FINISHED='DEVICE_FINISHED'
    def __init__(self, config: Config, *, seed: int | None = None):
        config.validate(); self.config=config; self.rng=random.Random(config.seed if seed is None else seed); self.current_time=0.0
        self.calendar=EventCalendar(); self.buffer=Buffer(config.buffer_capacity); self.devices=[Device(i,config.lambda_rate,self.rng.randint(1,10**9)) for i in range(config.devices_count)]
        self.sources=[InfiniteSource(i,config.a,config.b,self.rng.randint(1,10**9)) for i in range(config.sources_count)]
        self.statistics=StatisticsCollector(config.devices_count,config.sources_count); self.placement=PlacementDispatcher(self.buffer,self.statistics); self.selection=SelectionDispatcher(self.buffer,self.devices); self.generated_total=0; self.actions=[]
        for source in self.sources: self._schedule_next(source)
    def _schedule_next(self, source):
        if self.generated_total < self.config.max_requests: self.calendar.schedule(self.REQUEST_GENERATED,self.current_time+source.next_interval(),source_id=source.source_id)
    def _handle_generated(self,event):
        if self.generated_total>=self.config.max_requests: self.actions.append('Достигнут max_requests: событие пропущено'); return
        source=self.sources[event.source_id or 0]; request=source.create_request(self.current_time); self.generated_total+=1; self.statistics.record_generated(request); self.actions.append(f'Источник {request.source_id}: создано {request.request_id}'); self._schedule_next(source)
        rejected, action=self.placement.put(request,self.current_time); self.actions.append(action)
        self._dispatch()
    def _handle_finished(self,event):
        device=self.devices[event.device_id or 0]; request=device.finish_service(self.current_time); self.statistics.record_finished(request,self.current_time); self.actions.append(f'Прибор {device.device_id}: завершено {request.request_id}'); self._dispatch()
    def _dispatch(self):
        for device,finish_time,request_id in self.selection.dispatch(self.current_time):
            self.calendar.schedule(self.DEVICE_FINISHED,finish_time,device_id=device.device_id); self.actions.append(f'Д2Б2: {request_id}; Д2П2: прибор {device.device_id}; завершение t={finish_time:.3f}')
        if not self.buffer.is_empty() and all(d.is_busy() for d in self.devices): self.actions.append('Д2П2: все приборы заняты; заявки остаются в буфере')
    def step(self):
        if self.calendar.is_empty(): return {'finished':True,'time':self.current_time,'actions':['Календарь пуст']}
        event=self.calendar.next(); self.current_time=event.time; self.actions=[]
        if event.event_type==self.REQUEST_GENERATED: self._handle_generated(event)
        elif event.event_type==self.DEVICE_FINISHED: self._handle_finished(event)
        return self.snapshot(event)
    def snapshot(self,event):
        generated=sum(self.statistics.generated_by_source); rejected=sum(self.statistics.rejected_by_source)
        return {'finished':False,'time':self.current_time,'event':event.event_type,'source_id':event.source_id,'device_id':event.device_id,'actions':list(self.actions),'buffer':self.buffer.snapshot(),'buffer_pointer':self.placement.buffer_pointer,'device_pointer':self.selection.device_pointer,'devices':[d.current_request.request_id if d.current_request else None for d in self.devices],'calendar':[{'time':e.time,'type':e.event_type,'source_id':e.source_id,'device_id':e.device_id} for e in self.calendar.snapshot()],'generated':generated,'rejected':rejected,'reject_probability':rejected/max(1,generated)}
    def run_auto(self):
        while not self.calendar.is_empty(): self.step()
        return self.statistics.summary(self.current_time,self.devices)
