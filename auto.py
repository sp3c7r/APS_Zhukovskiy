import statistics
from pathlib import Path
from .config import Config
from .engine import Simulation

class ExperimentRunner:
    def __init__(self, base_config: Config): self.base_config=base_config
    def sweep(self, parameter: str, values: tuple[int,...]) -> dict:
        series={'parameter':parameter,'x':list(values),'reject_probability':[],'avg_system_time':[],'device_load':[]}
        for i,value in enumerate(values):
            fields=self.base_config.__dict__.copy(); fields[parameter]=int(value); cfg=Config(**fields); result=Simulation(cfg,seed=cfg.seed+i).run_auto()
            series['reject_probability'].append(result['reject_probability']); series['avg_system_time'].append(result['avg_system_time']); series['device_load'].append(statistics.fmean(result['device_load']) if result['device_load'] else 0.0)
        return series
    @staticmethod
    def save_charts(series: dict, output_dir: Path):
        import matplotlib.pyplot as plt
        output_dir.mkdir(parents=True,exist_ok=True)
        for key,title,ylabel in [('reject_probability','Вероятность отказа','P_отк'),('avg_system_time','Среднее время пребывания','T_преб'),('device_load','Средняя загрузка приборов','K_загр')]:
            plt.figure(figsize=(7,4)); plt.plot(series['x'],series[key],marker='o'); plt.xlabel(series['parameter']); plt.ylabel(ylabel); plt.title(title); plt.grid(True,alpha=.3); plt.tight_layout(); plt.savefig(output_dir/f'{key}.png',dpi=160); plt.close()
