import sys
from pathlib import Path

from EXPLAIN import save

save.DATA_DIR = Path(sys.executable).parent / "data"
save.SAVE_FILE = save.DATA_DIR / "save.json"

from GAME.app import App

App().run()
