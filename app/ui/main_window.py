from __future__ import annotations

from functools import partial

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QCheckBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QTabBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.constants import (
    OPPONENT_LABELS,
    OPPONENT_ORDER,
    SUIT_LABELS,
    SUIT_ORDER,
    TILE_IMAGE_DIR,
    Opponent,
    Suit,
    TileId,
)
from app.model import SafetyBoardModel
from app.ui.tile_button import TileButton


class MainOverlayWindow(QMainWindow):
    def __init__(self, model: SafetyBoardModel) -> None:
        super().__init__()
        self.model = model
        self.current_opponent: Opponent = OPPONENT_ORDER[0]
        self.current_suit: Suit = SUIT_ORDER[0]
        self._locked_position = False
        self._locked_pos = None
        self._tile_buttons: dict[TileId, TileButton] = {}
        self._grid_layout: QGridLayout | None = None

        self.setWindowTitle("麻将安全牌助手")
        self.resize(760, 520)
        self.apply_window_flags_and_opacity(88)
        self._setup_ui()
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def apply_window_flags_and_opacity(self, opacity_percent: int = 88) -> None:
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        opacity = max(70, min(100, opacity_percent)) / 100.0
        self.setWindowOpacity(opacity)

    def _setup_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        root.addLayout(self._build_toolbar())
        root.addLayout(self._build_content())

        self.setCentralWidget(central)
        self._build_menu()

    def _build_menu(self) -> None:
        help_menu = self.menuBar().addMenu("帮助")
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _show_about(self) -> None:
        QMessageBox.information(
            self,
            "关于",
            "麻将安全牌助手 V1\n点击牌面切换亮/灭。\n灭表示当前选中对手的安全牌。",
        )

    def _build_toolbar(self) -> QHBoxLayout:
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        reset_current_btn = QPushButton("重置当前对手")
        reset_current_btn.clicked.connect(self._reset_current_opponent)
        toolbar.addWidget(reset_current_btn)

        reset_all_btn = QPushButton("重置全部")
        reset_all_btn.clicked.connect(self._reset_all)
        toolbar.addWidget(reset_all_btn)

        toolbar.addWidget(QLabel("透明度"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(70, 100)
        self.opacity_slider.setValue(88)
        self.opacity_slider.valueChanged.connect(self._on_opacity_changed)
        self.opacity_slider.setMaximumWidth(180)
        toolbar.addWidget(self.opacity_slider)

        self.lock_checkbox = QCheckBox("锁定位置")
        self.lock_checkbox.toggled.connect(self._on_lock_toggled)
        toolbar.addWidget(self.lock_checkbox)

        toolbar.addStretch()
        return toolbar

    def _build_content(self) -> QHBoxLayout:
        wrapper = QHBoxLayout()
        wrapper.setSpacing(10)

        self.opponent_tabs = QTabWidget()
        self.opponent_tabs.setTabPosition(QTabWidget.TabPosition.West)
        self.opponent_tabs.setMovable(False)
        self.opponent_tabs.setDocumentMode(True)
        self.opponent_tabs.currentChanged.connect(self._on_opponent_changed)

        for opponent in OPPONENT_ORDER:
            page = QWidget()
            page.setLayout(QVBoxLayout())
            self.opponent_tabs.addTab(page, OPPONENT_LABELS[opponent])

        wrapper.addWidget(self.opponent_tabs, 1)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(8)

        self.suit_tabbar = QTabBar()
        for suit in SUIT_ORDER:
            self.suit_tabbar.addTab(SUIT_LABELS[suit])
        self.suit_tabbar.currentChanged.connect(self._on_suit_changed)
        right_layout.addWidget(self.suit_tabbar)

        self.grid_container = QWidget()
        self._grid_layout = QGridLayout(self.grid_container)
        self._grid_layout.setSpacing(8)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(self.grid_container, 1)

        wrapper.addWidget(right_panel, 7)
        return wrapper

    def bind_tabs(self) -> None:
        self.opponent_tabs.setCurrentIndex(0)
        self.suit_tabbar.setCurrentIndex(0)

    def render_tile_grid(self, opponent: Opponent, suit: Suit) -> None:
        if self._grid_layout is None:
            return

        while self._grid_layout.count():
            child = self._grid_layout.takeAt(0)
            widget = child.widget()
            if widget is not None:
                widget.deleteLater()
        self._tile_buttons.clear()

        tiles = self.model.tiles_for_suit(suit)
        for idx, tile in enumerate(tiles):
            btn = TileButton(tile, TILE_IMAGE_DIR / f"{tile}.png")
            safe = self.model.is_safe(opponent, tile)
            btn.set_safe(safe)
            btn.clicked.connect(partial(self._on_tile_clicked, tile))
            row = idx // 9
            col = idx % 9
            self._grid_layout.addWidget(btn, row, col)
            self._tile_buttons[tile] = btn

        self.grid_container.update()

    def _on_tile_clicked(self, tile: TileId) -> None:
        new_state = self.model.toggle(self.current_opponent, tile)
        self._tile_buttons[tile].set_safe(new_state)

    def _on_opacity_changed(self, value: int) -> None:
        self.apply_window_flags_and_opacity(value)

    def _on_lock_toggled(self, checked: bool) -> None:
        self._locked_position = checked
        if checked:
            self._locked_pos = self.pos()

    def _on_opponent_changed(self, idx: int) -> None:
        self.current_opponent = OPPONENT_ORDER[idx]
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _on_suit_changed(self, idx: int) -> None:
        self.current_suit = SUIT_ORDER[idx]
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _reset_current_opponent(self) -> None:
        self.model.reset_opponent(self.current_opponent)
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _reset_all(self) -> None:
        self.model.reset_all()
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def moveEvent(self, event) -> None:  # type: ignore[override]
        super().moveEvent(event)
        if self._locked_position and self._locked_pos is not None and self.pos() != self._locked_pos:
            self.move(self._locked_pos)
