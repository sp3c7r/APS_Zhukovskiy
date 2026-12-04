import argparse, json
from pathlib import Path
from .auto import ExperimentRunner
from .config import Config
from .engine import Simulation

def build_parser():
    p=argparse.ArgumentParser(description='СМО обработки событий ИБ, вариант 2'); p.add_argument('--mode',choices=['step','auto'],default='auto'); p.add_argument('--sources',type=int,default=2); p.add_argument('--devices',type=int,default=2); p.add_argument('--buffer',type=int,default=5); p.add_argument('--a',type=float,default=.5); p.add_argument('--b',type=float,default=1.5); p.add_argument('--lambda-rate',type=float,default=.8); p.add_argument('--max-requests',type=int,default=100); p.add_argument('--seed',type=int,default=42); p.add_argument('--parameter',choices=['buffer_capacity','devices_count','sources_count'],default='buffer_capacity'); p.add_argument('--values',type=int,nargs='+',default=[2,4,6,8,10]); p.add_argument('--charts-dir',type=Path,default=Path('charts')); p.add_argument('--json',type=Path); p.add_argument('--no-pause',action='store_true'); return p

def print_step(s):
    print(f"\n=== t={s['time']:.3f} | {s['event']} ==="); [print(' ',a) for a in s['actions']]; print(' Буфер:',s['buffer'],f" УБ={s['buffer_pointer']}"); print(' Приборы:',s['devices'],f" УП={s['device_pointer']}"); print(f" Сгенерировано={s['generated']}  Отказано={s['rejected']}  Pотк={s['reject_probability']:.3f}"); print(' Календарь:'); [print(f"   t={e['time']:.3f} {e['type']} source={e['source_id']} device={e['device_id']}") for e in s['calendar']]

def main(argv=None):
    a=build_parser().parse_args(argv); cfg=Config(a.sources,a.a,a.b,a.lambda_rate,a.devices,a.buffer,a.max_requests,a.seed)
    if a.mode=='step':
        sim=Simulation(cfg)
        while not sim.calendar.is_empty():
            print_step(sim.step())
            if not a.no_pause: input('Нажмите Enter для следующего шага...')
        result=sim.statistics.summary(sim.current_time,sim.devices)
    else:
        runner=ExperimentRunner(cfg); result=runner.sweep(a.parameter,tuple(a.values)); runner.save_charts(result,a.charts_dir); print(json.dumps(result,ensure_ascii=False,indent=2))
    if a.json: a.json.parent.mkdir(parents=True,exist_ok=True); a.json.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return 0
