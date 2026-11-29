import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "jcs"
sys.path.insert(0, str(PLUGIN / "cli"))
sys.path.insert(0, str(PLUGIN / "hooks"))

FIXTURES = Path(__file__).parent / "fixtures"
