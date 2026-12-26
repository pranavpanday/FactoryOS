"""Desktop entry point. The FactoryOS desktop icon runs this with pythonw.exe (no console window)."""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from app.desktop import main  # noqa: E402

main()
