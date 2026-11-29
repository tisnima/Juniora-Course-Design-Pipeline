"""Launcher so skills/hooks can run the CLI without installing it:

    python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" spec lint spec.yaml
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jcs.cli import main  # noqa: E402

sys.exit(main())
