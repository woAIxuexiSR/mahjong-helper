from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.model import SafetyBoardModel
from app.ui.main_window import MainOverlayWindow


def main() -> int:
    app = QApplication(sys.argv)
    model = SafetyBoardModel()
    window = MainOverlayWindow(model)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
