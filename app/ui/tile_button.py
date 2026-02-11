from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QPushButton

from app.constants import TileId


class TileButton(QPushButton):
    def __init__(self, tile_id: TileId, image_path: Path) -> None:
        super().__init__()
        self.tile_id = tile_id
        self._has_image = image_path.exists()
        self._lit_icon: QIcon | None = None
        self._dim_icon: QIcon | None = None

        self.setCheckable(True)
        self.setFixedSize(41, 64)
        self.setIconSize(QSize(39, 62))
        self.setContentsMargins(0, 0, 0, 0)

        if self._has_image:
            self._setup_icons(image_path)
            self._apply_image_state(False)
        else:
            self.setText(tile_id)
            self._apply_fallback_state(False)

    def set_safe(self, safe: bool) -> None:
        self.setChecked(safe)
        if self._has_image:
            self._apply_image_state(safe)
        else:
            self._apply_fallback_state(safe)

    def _setup_icons(self, image_path: Path) -> None:
        pixmap = QPixmap(str(image_path))
        if pixmap.isNull():
            self._has_image = False
            self.setText(self.tile_id)
            self._apply_fallback_state(False)
            return

        lit = pixmap.scaled(
            self.iconSize(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        dim = QPixmap(lit)
        painter = QPainter(dim)
        painter.fillRect(dim.rect(), QColor(0, 0, 0, 120))
        painter.end()

        self._lit_icon = QIcon(lit)
        self._dim_icon = QIcon(dim)

    def _apply_image_state(self, safe: bool) -> None:
        self.setText("")
        if safe and self._dim_icon is not None:
            self.setIcon(self._dim_icon)
        elif self._lit_icon is not None:
            self.setIcon(self._lit_icon)
        self.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid rgba(168,207,255,0.36); border-radius: 4px; padding: 0; }"
        )

    def _apply_fallback_state(self, safe: bool) -> None:
        if safe:
            style = (
                "QPushButton { background: #334661; color: #d5e7ff; border: 1px solid #5f88bf; border-radius: 6px; font-weight: bold; font-size: 12px; }"
            )
        else:
            style = (
                "QPushButton { background: #e8f2ff; color: #102036; border: 1px solid #6d98cc; border-radius: 6px; font-weight: bold; font-size: 12px; }"
            )
        self.setStyleSheet(style)
