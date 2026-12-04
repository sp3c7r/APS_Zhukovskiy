"""Обратная совместимость: прежняя точка входа остаётся рабочей.

Новая архитектура разделена на config, domain, services, engine, auto и cli.
"""
from .auto import ExperimentRunner
from .config import Config
from .engine import Simulation
from .cli import main

__all__ = ['Config', 'ExperimentRunner', 'Simulation', 'main']

if __name__ == '__main__':
    raise SystemExit(main())
