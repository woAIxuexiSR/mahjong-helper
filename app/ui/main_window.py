from __future__ import annotations

from functools import partial

from PySide6.QtCore import QEvent, QPoint, QSize, Qt
from PySide6.QtGui import QKeySequence, QMouseEvent, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QStyle,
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
from app.model import SafetyBoardModel, Scenario
from app.ui.tile_button import TileButton


class MainOverlayWindow(QMainWindow):
    def __init__(self, model: SafetyBoardModel) -> None:
        super().__init__()
        self.model = model
        self.current_scenario: Scenario = "A"
        self.current_opponent: Opponent = OPPONENT_ORDER[0]
        self.current_suit: Suit = SUIT_ORDER[0]
        self._dragging = False
        self._drag_offset = QPoint()
        self._tile_buttons: dict[TileId, TileButton] = {}
        self._grid_layout: QGridLayout | None = None

        self.setWindowTitle("\u9ebb\u5c06\u5b89\u5168\u724c\u52a9\u624b")
        self.setFixedSize(560, 400)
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
        root.setContentsMargins(9, 9, 9, 9)
        root.setSpacing(6)

        root.addLayout(self._build_toolbar())
        root.addLayout(self._build_content(), 1)

        self.setCentralWidget(central)
        self._install_drag_regions()
        self._apply_theme_styles()

    def _build_toolbar(self) -> QHBoxLayout:
        toolbar = QHBoxLayout()
        toolbar.setSpacing(6)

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
        self.opacity_slider.setMaximumWidth(120)
        toolbar.addWidget(self.opacity_slider)

        toolbar.addStretch()
        return toolbar

    def _build_content(self) -> QHBoxLayout:
        wrapper = QHBoxLayout()
        wrapper.setSpacing(8)

        self.opponent_tabs = QTabWidget()
        self.opponent_tabs.setObjectName("opponent_tabs")
        self.opponent_tabs.setTabPosition(QTabWidget.TabPosition.West)
        self.opponent_tabs.setMovable(False)
        self.opponent_tabs.setDocumentMode(True)
        self.opponent_tabs.setMinimumWidth(78)
        self.opponent_tabs.setMaximumWidth(90)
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
        right_layout.setSpacing(8)

        self.suit_tabbar = QTabBar()
        self.suit_tabbar.setObjectName("suit_tabbar")
        self.suit_tabbar.setExpanding(True)
        for suit in SUIT_ORDER:
            self.suit_tabbar.addTab(SUIT_LABELS[suit])
        self.suit_tabbar.currentChanged.connect(self._on_suit_changed)

        self.scenario_switch_btn = QPushButton()
        self.scenario_switch_btn.setObjectName("scenario_switch_btn")
        self.scenario_switch_btn.clicked.connect(self._toggle_scenario)
        self.scenario_switch_btn.setFixedSize(28, 28)
        self.scenario_switch_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        self.scenario_switch_btn.setIconSize(QSize(16, 16))
        self.scenario_switch_btn.setText("")

        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        top_row.addWidget(self.suit_tabbar, 1)
        right_layout.addLayout(top_row)

        self.grid_container = QWidget()
        self.grid_container.setObjectName("grid_container")
        self._grid_layout = QGridLayout(self.grid_container)
        self._grid_layout.setSpacing(8)
        self._grid_layout.setContentsMargins(4, 4, 4, 4)
        self._grid_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(self.grid_container, 1)

        footer = QHBoxLayout()
        footer.addStretch()
        footer.addWidget(self.scenario_switch_btn)
        self.rate_label = QLabel()
        self.rate_label.setObjectName("rate_label")
        footer.addWidget(self.rate_label)
        right_layout.addLayout(footer)
        self._refresh_scenario_button_ui()

        wrapper.addWidget(self.right_panel, 1)
        self.opponent_tabs.currentChanged.connect(self._on_opponent_changed)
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
            safe = self.model.is_safe(opponent, tile, self.current_scenario)
            btn.set_safe(safe)
            btn.clicked.connect(partial(self._on_tile_clicked, tile))
            row, col = self._grid_position_for_tile(suit, idx)
            if suit == "honor":
                self._grid_layout.addWidget(btn, row, col, 1, 2)
            else:
                self._grid_layout.addWidget(btn, row, col)
            self._tile_buttons[tile] = btn

        self.grid_container.update()
        self._refresh_good_shape_rate()

    def _grid_position_for_tile(self, suit: Suit, idx: int) -> tuple[int, int]:
        if suit == "honor":
            if idx < 4:
                return 0, idx * 2
            return 1, idx * 2 - 7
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
                border-radius: 8px;
                padding: 8px;
            }
            #right_panel[scenario="A"] {
                background: rgba(13, 26, 45, 158);
                border: 1px solid rgba(170, 205, 255, 72);
            }
            #right_panel[scenario="B"] {
                background: rgba(44, 30, 12, 162);
                border: 1px solid rgba(239, 183, 116, 84);
            }
            #grid_container {
                border-radius: 8px;
                padding: 10px;
            }
            #grid_container[scenario="A"] {
                background: rgba(6, 14, 25, 86);
                border: 1px solid rgba(164, 203, 255, 56);
            }
            #grid_container[scenario="B"] {
                background: rgba(29, 18, 7, 92);
                border: 1px solid rgba(228, 170, 98, 70);
            }
            QLabel {
                color: #d6e8ff;
                font-size: 11px;
                font-weight: 600;
            }
            QLabel#rate_label {
                color: #eef6ff;
                font-size: 12px;
                font-weight: 700;
                padding: 3px 6px;
                border: 1px solid rgba(179, 211, 255, 90);
                border-radius: 6px;
                background: rgba(19, 37, 63, 145);
            }
            QPushButton {
                background: rgba(58, 106, 174, 160);
                color: #eaf3ff;
                border: 1px solid rgba(179, 211, 255, 110);
                border-radius: 6px;
                padding: 4px 8px;
                font-size: 11px;
                min-height: 24px;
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
                padding: 6px 4px;
                margin: 2px;
                border-radius: 5px;
                min-width: 46px;
                min-height: 46px;
                font-size: 11px;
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
                padding: 6px 0;
                margin: 2px;
                border-radius: 5px;
                min-width: 72px;
                font-size: 11px;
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
                height: 7px;
                background: rgba(18, 40, 72, 180);
            }
            QSlider::handle:horizontal {
                background: #d9ecff;
                border: 1px solid rgba(52, 92, 143, 230);
                width: 12px;
                margin: -4px 0;
                border-radius: 6px;
            }
            QPushButton#scenario_switch_btn {
                min-height: 0;
                min-width: 0;
                padding: 0;
                border-radius: 6px;
                border: 1px solid rgba(179, 211, 255, 120);
            }
            QPushButton#scenario_switch_btn[scenario="A"] {
                background: rgba(58, 106, 174, 200);
            }
            QPushButton#scenario_switch_btn[scenario="A"]:hover {
                background: rgba(81, 137, 215, 220);
            }
            QPushButton#scenario_switch_btn[scenario="A"]:pressed {
                background: rgba(39, 83, 143, 220);
            }
            QPushButton#scenario_switch_btn[scenario="B"] {
                background: rgba(194, 124, 36, 205);
            }
            QPushButton#scenario_switch_btn[scenario="B"]:hover {
                background: rgba(218, 145, 52, 220);
            }
            QPushButton#scenario_switch_btn[scenario="B"]:pressed {
                background: rgba(170, 105, 28, 220);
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
        if self.current_scenario == "B":
            new_state = self.model.toggle(self.current_opponent, tile, "B")
        else:
            new_state = self.model.toggle(self.current_opponent, tile, "A")
        self._tile_buttons[tile].set_safe(new_state)
        self._refresh_good_shape_rate()

    def _refresh_good_shape_rate(self) -> None:
        rate = self.model.good_shape_deal_in_rate(self.current_opponent, self.current_scenario)
        self.rate_label.setText(f"\u94f3\u7387\uff1a{rate:.1f}%")

    def _toggle_scenario(self) -> None:
        self.current_scenario = "B" if self.current_scenario == "A" else "A"
        self._refresh_scenario_button_ui()
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _refresh_scenario_button_ui(self) -> None:
        if not hasattr(self, "scenario_switch_btn"):
            return
        if self.current_scenario == "A":
            self.scenario_switch_btn.setProperty("scenario", "A")
            self.scenario_switch_btn.setToolTip("\u5f53\u524d\u72b6\u6001\uff1aA\uff08\u786e\u8ba4\uff09")
            scenario = "A"
        else:
            self.scenario_switch_btn.setProperty("scenario", "B")
            self.scenario_switch_btn.setToolTip("\u5f53\u524d\u72b6\u6001\uff1aB\uff08\u63a8\u6d4b\uff09")
            scenario = "B"

        self.right_panel.setProperty("scenario", scenario)
        self.grid_container.setProperty("scenario", scenario)
        for widget in (self.scenario_switch_btn, self.right_panel, self.grid_container):
            widget.style().unpolish(widget)
            widget.style().polish(widget)

    def _on_opacity_changed(self, value: int) -> None:
        self.apply_window_flags_and_opacity(value)

    def _on_opponent_changed(self, idx: int) -> None:
        self.current_opponent = OPPONENT_ORDER[idx]
        self.current_scenario = "A"
        self._refresh_scenario_button_ui()
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _on_suit_changed(self, idx: int) -> None:
        self.current_suit = SUIT_ORDER[idx]
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _reset_current_opponent(self) -> None:
        self.model.reset_opponent(self.current_opponent, self.current_scenario)
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _reset_all(self) -> None:
        self.model.reset_all(self.current_scenario)
        self.render_tile_grid(self.current_opponent, self.current_suit)
