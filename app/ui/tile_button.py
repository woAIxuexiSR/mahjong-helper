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
        self.setFixedSize(56, 76)
        self.setIconSize(QSize(48, 68))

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
            "QPushButton { background: rgba(255,255,255,0.2); border: 1px solid #777; border-radius: 6px; }"
        )

    def _apply_fallback_state(self, safe: bool) -> None:
        if safe:
            style = (
                "QPushButton { background: #555; color: #d0d0d0; border: 1px solid #666; border-radius: 6px; font-weight: bold; }"
            )
        else:
            style = (
                "QPushButton { background: #f2f2f2; color: #111; border: 1px solid #888; border-radius: 6px; font-weight: bold; }"
            )
        self.setStyleSheet(style)
