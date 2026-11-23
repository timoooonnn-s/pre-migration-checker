"""migration-check: snapshot switches before and after a change, compare by MAC.

from migration_check.compare import compare, load
from migration_check.report import render_text

comparison = compare([load(Path("snapshots/pre"))], load(Path("snapshots/post")))
print(render_text(comparison))
"""

__version__ = "0.2.0"
