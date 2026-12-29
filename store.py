import json
from pathlib import Path
from threading import RLock

ROOT = Path(__file__).resolve().parent

class Store:
    def __init__(self):
        self.sites = json.loads((ROOT / 'fixtures/sites.json').read_text())
        self.lock = RLock()
