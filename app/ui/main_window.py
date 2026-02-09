from __future__ import annotations

from functools import partial

from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtGui import QKeySequence, QMouseEvent, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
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
        self._dragging = False
        self._drag_offset = QPoint()
        self._tile_buttons: dict[TileId, TileButton] = {}
        self._grid_layout: QGridLayout | None = None

        self.setWindowTitle("\u9ebb\u5c06\u5b89\u5168\u724c\u52a9\u624b")
        self.setFixedSize(700, 500)
        self._enable_frameless_window()
        self.apply_window_flags_and_opacity(88)
        self._setup_ui()
        self._bind_escape_shortcut()
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _enable_frameless_window(self) -> None:
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

    def apply_window_flags_and_opacity(self, opacity_percent: int = 88) -> None:
        opacity = max(70, min(100, opacity_percent)) / 100.0
        self.setWindowOpacity(opacity)

    def _setup_ui(self) -> None:
        central = QWidget()
        central.setObjectName("central_root")

        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        root.addLayout(self._build_toolbar())
        root.addLayout(self._build_content(), 1)

        self.setCentralWidget(central)
        self._install_drag_regions()
        self._apply_theme_styles()

    def _build_toolbar(self) -> QHBoxLayout:
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        reset_current_btn = QPushButton("\u91cd\u7f6e\u5f53\u524d\u5bf9\u624b")
        reset_current_btn.clicked.connect(self._reset_current_opponent)
        toolbar.addWidget(reset_current_btn)

        reset_all_btn = QPushButton("\u91cd\u7f6e\u5168\u90e8")
        reset_all_btn.clicked.connect(self._reset_all)
        toolbar.addWidget(reset_all_btn)

        toolbar.addWidget(QLabel("\u900f\u660e\u5ea6"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(70, 100)
        self.opacity_slider.setValue(88)
        self.opacity_slider.valueChanged.connect(self._on_opacity_changed)
        self.opacity_slider.setMaximumWidth(150)
        toolbar.addWidget(self.opacity_slider)

        toolbar.addStretch()
        return toolbar

    def _build_content(self) -> QHBoxLayout:
        wrapper = QHBoxLayout()
        wrapper.setSpacing(12)

        self.opponent_tabs = QTabWidget()
        self.opponent_tabs.setObjectName("opponent_tabs")
        self.opponent_tabs.setTabPosition(QTabWidget.TabPosition.West)
        self.opponent_tabs.setMovable(False)
        self.opponent_tabs.setDocumentMode(True)
        self.opponent_tabs.setMinimumWidth(94)
        self.opponent_tabs.setMaximumWidth(110)
        self.opponent_tabs.currentChanged.connect(self._on_opponent_changed)
        self.opponent_tabs.tabBar().setObjectName("opponent_tabbar")

        for opponent in OPPONENT_ORDER:
            page = QWidget()
            page.setLayout(QVBoxLayout())
            self.opponent_tabs.addTab(page, OPPONENT_LABELS[opponent])

        wrapper.addWidget(self.opponent_tabs)

        self.right_panel = QWidget()
        self.right_panel.setObjectName("right_panel")

        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        self.suit_tabbar = QTabBar()
        self.suit_tabbar.setObjectName("suit_tabbar")
        self.suit_tabbar.setExpanding(True)
        for suit in SUIT_ORDER:
            self.suit_tabbar.addTab(SUIT_LABELS[suit])
        self.suit_tabbar.currentChanged.connect(self._on_suit_changed)
        right_layout.addWidget(self.suit_tabbar)

        self.grid_container = QWidget()
        self.grid_container.setObjectName("grid_container")
        self._grid_layout = QGridLayout(self.grid_container)
        self._grid_layout.setSpacing(12)
        self._grid_layout.setContentsMargins(6, 6, 6, 6)
        self._grid_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(self.grid_container, 1)

        wrapper.addWidget(self.right_panel, 1)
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
            row, col = self._grid_position_for_tile(suit, idx)
            self._grid_layout.addWidget(btn, row, col)
            self._tile_buttons[tile] = btn

        self.grid_container.update()

    def _grid_position_for_tile(self, suit: Suit, idx: int) -> tuple[int, int]:
        if suit == "honor":
            if idx < 4:
                return 0, idx
            return 1, idx - 4
        return idx // 3, idx % 3

    def _bind_escape_shortcut(self) -> None:
        self._close_shortcut = QShortcut(QKeySequence("Escape"), self)
        self._close_shortcut.activated.connect(self.close)

    def _install_drag_regions(self) -> None:
        central = self.centralWidget()
        if central is not None:
            central.installEventFilter(self)
        self.right_panel.installEventFilter(self)
        self.grid_container.installEventFilter(self)
        for idx in range(self.opponent_tabs.count()):
            page = self.opponent_tabs.widget(idx)
            if page is not None:
                page.installEventFilter(self)

    def _apply_theme_styles(self) -> None:
        self.setStyleSheet(
            """
            #central_root {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(24, 40, 63, 232),
                    stop:1 rgba(11, 22, 40, 242)
                );
                border: 1px solid rgba(179, 211, 255, 90);
                border-radius: 10px;
            }
            #right_panel {
                background: rgba(13, 26, 45, 158);
                border: 1px solid rgba(170, 205, 255, 72);
                border-radius: 8px;
                padding: 8px;
            }
            #grid_container {
                background: rgba(6, 14, 25, 86);
                border: 1px solid rgba(164, 203, 255, 56);
                border-radius: 8px;
                padding: 10px;
            }
            QLabel {
                color: #d6e8ff;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton {
                background: rgba(58, 106, 174, 160);
                color: #eaf3ff;
                border: 1px solid rgba(179, 211, 255, 110);
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 12px;
                min-height: 28px;
            }
            QPushButton:hover {
                background: rgba(81, 137, 215, 190);
            }
            QPushButton:pressed {
                background: rgba(39, 83, 143, 205);
            }
            QTabWidget#opponent_tabs::pane {
                border: 1px solid rgba(164, 203, 255, 78);
                border-radius: 8px;
                background: rgba(13, 26, 45, 142);
            }
            QTabBar#opponent_tabbar::tab {
                background: rgba(39, 64, 98, 150);
                color: #cfe5ff;
                border: 1px solid rgba(164, 203, 255, 75);
                padding: 8px 6px;
                margin: 2px;
                border-radius: 5px;
                min-width: 54px;
                min-height: 54px;
                font-size: 12px;
                font-weight: 600;
            }
            QTabBar#opponent_tabbar::tab:selected {
                background: rgba(68, 118, 183, 210);
                color: #ffffff;
            }
            QTabBar#opponent_tabbar::tab:hover {
                background: rgba(54, 92, 143, 180);
            }
            QTabBar#suit_tabbar::tab {
                background: rgba(39, 64, 98, 150);
                color: #cfe5ff;
                border: 1px solid rgba(164, 203, 255, 70);
                padding: 8px 0;
                margin: 2px;
                border-radius: 5px;
                min-width: 90px;
                font-size: 12px;
                font-weight: 600;
            }
            QTabBar#suit_tabbar::tab:selected {
                background: rgba(68, 118, 183, 210);
                color: #ffffff;
            }
            QTabBar#suit_tabbar::tab:hover {
                background: rgba(54, 92, 143, 180);
            }
            QSlider::groove:horizontal {
                border-radius: 4px;
                height: 8px;
                background: rgba(18, 40, 72, 180);
            }
            QSlider::handle:horizontal {
                background: #d9ecff;
                border: 1px solid rgba(52, 92, 143, 230);
                width: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }
            """
        )

    def _is_drag_allowed(self, global_pos: QPoint) -> bool:
        widget = QApplication.widgetAt(global_pos)
        if widget is None:
            return False

        blocked = (QPushButton, QSlider, QTabBar, QTabWidget)
        cursor = widget
        while cursor is not None:
            if isinstance(cursor, blocked):
                return False
            cursor = cursor.parentWidget()
        return True

    def _start_drag(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        global_pos = event.globalPosition().toPoint()
        if not self._is_drag_allowed(global_pos):
            return
        self._dragging = True
        self._drag_offset = global_pos - self.frameGeometry().topLeft()

    def _drag_move(self, event: QMouseEvent) -> None:
        if not self._dragging:
            return
        target = event.globalPosition().toPoint() - self._drag_offset
        self.move(target)

    def _stop_drag(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False

    def eventFilter(self, watched: object, event: QEvent) -> bool:
        if isinstance(event, QMouseEvent):
            if event.type() == QEvent.Type.MouseButtonPress:
                self._start_drag(event)
            elif event.type() == QEvent.Type.MouseMove:
                self._drag_move(event)
            elif event.type() == QEvent.Type.MouseButtonRelease:
                self._stop_drag(event)
        return super().eventFilter(watched, event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        self._start_drag(event)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        self._drag_move(event)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._stop_drag(event)
        super().mouseReleaseEvent(event)

    def _on_tile_clicked(self, tile: TileId) -> None:
        new_state = self.model.toggle(self.current_opponent, tile)
        self._tile_buttons[tile].set_safe(new_state)

    def _on_opacity_changed(self, value: int) -> None:
        self.apply_window_flags_and_opacity(value)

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
