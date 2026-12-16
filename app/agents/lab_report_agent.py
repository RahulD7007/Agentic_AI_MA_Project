import importlib.util
from pathlib import Path

_source_path = Path(__file__).resolve().parents[2] / 'agents' / 'lab_report_agent.py'
spec = importlib.util.spec_from_file_location('legacy_' + _source_path.stem, _source_path)
if spec is None or spec.loader is None:
    raise ImportError(f'Unable to load module from {_source_path}')
_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(_module)

for _name in dir(_module):
    if _name.startswith('__'):
        continue
    globals()[_name] = getattr(_module, _name)

__all__ = [name for name in dir(_module) if not name.startswith('__')]
