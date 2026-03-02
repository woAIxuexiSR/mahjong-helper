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
    QSizePolicy,
    QStyle,
    QTabBar,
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
        self._opponent_buttons: dict[Opponent, QPushButton] = {}
        self._grid_layout: QGridLayout | None = None

        self.setWindowTitle("\u9ebb\u5c06\u5b89\u5168\u724c\u52a9\u624b")
        self.setFixedSize(246, 300)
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
        root.setContentsMargins(3, 3, 3, 3)
        root.setSpacing(3)
        root.addLayout(self._build_content(), 1)

        self.setCentralWidget(central)
        self._install_drag_regions()
        self._apply_theme_styles()

    def _build_content(self) -> QHBoxLayout:
        wrapper = QHBoxLayout()
        wrapper.setContentsMargins(0, 0, 0, 0)
        wrapper.setSpacing(0)

        self.opponent_sidebar = QWidget()
        self.opponent_sidebar.setObjectName("opponent_sidebar")
        self.opponent_sidebar.setFixedWidth(28)
        self.opponent_sidebar.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        opponent_layout = QVBoxLayout(self.opponent_sidebar)
        opponent_layout.setContentsMargins(0, 0, 0, 0)
        opponent_layout.setSpacing(0)
        for opponent in OPPONENT_ORDER:
            btn = QPushButton("\n".join(OPPONENT_LABELS[opponent]))
            btn.setObjectName("opponent_btn")
            btn.setCheckable(True)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            btn.clicked.connect(partial(self._on_opponent_button_clicked, opponent))
            opponent_layout.addWidget(btn)
            self._opponent_buttons[opponent] = btn
        self._refresh_opponent_buttons()
        wrapper.addWidget(self.opponent_sidebar)

        self.right_panel = QWidget()
        self.right_panel.setObjectName("right_panel")

        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(3)

        self.suit_tabbar = QTabBar()
        self.suit_tabbar.setObjectName("suit_tabbar")
        self.suit_tabbar.setExpanding(True)
        for suit in SUIT_ORDER:
            self.suit_tabbar.addTab(SUIT_LABELS[suit])
        self.suit_tabbar.currentChanged.connect(self._on_suit_changed)

        self.scenario_switch_btn = QPushButton()
        self.scenario_switch_btn.setObjectName("scenario_switch_btn")
        self.scenario_switch_btn.clicked.connect(self._toggle_scenario)
        self.scenario_switch_btn.setFixedSize(24, 24)
        self.scenario_switch_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        self.scenario_switch_btn.setIconSize(QSize(14, 14))
        self.scenario_switch_btn.setText("")

        right_layout.addWidget(self.suit_tabbar)

        self.grid_container = QWidget()
        self.grid_container.setObjectName("grid_container")
        self._grid_layout = QGridLayout(self.grid_container)
        self._grid_layout.setSpacing(3)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._grid_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        right_layout.addWidget(self.grid_container, 1)

        status_row = QHBoxLayout()
        status_row.setContentsMargins(0, 0, 0, 0)
        status_row.setSpacing(4)
        status_row.addStretch()
        self.rate_label = QLabel()
        self.rate_label.setObjectName("rate_label")
        status_row.addWidget(self.rate_label)
        status_row.addWidget(self.scenario_switch_btn)
        right_layout.addLayout(status_row)

        toolbar_row = QHBoxLayout()
        toolbar_row.setContentsMargins(0, 0, 0, 0)
        toolbar_row.setSpacing(4)
        toolbar_row.addStretch()
        toolbar_row.addWidget(QLabel("\u900f\u660e\u5ea6"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(70, 100)
        self.opacity_slider.setValue(88)
        self.opacity_slider.valueChanged.connect(self._on_opacity_changed)
        self.opacity_slider.setFixedWidth(64)
        toolbar_row.addWidget(self.opacity_slider)

        reset_all_btn = QPushButton("\u91cd\u7f6e\u5168\u90e8")
        reset_all_btn.clicked.connect(self._reset_all)
        toolbar_row.addWidget(reset_all_btn)
        right_layout.addLayout(toolbar_row)
        self._refresh_scenario_button_ui()

        wrapper.addWidget(self.right_panel, 1)
        return wrapper

    def bind_tabs(self) -> None:
        self._refresh_opponent_buttons()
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
        self.opponent_sidebar.installEventFilter(self)
        self.right_panel.installEventFilter(self)
        self.grid_container.installEventFilter(self)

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
                border-radius: 8px;
            }
            #right_panel {
                border-radius: 8px;
                padding: 2px;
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
                padding: 1px;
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
                padding: 1px 4px;
                border: 1px solid rgba(179, 211, 255, 90);
                border-radius: 6px;
                background: rgba(19, 37, 63, 145);
            }
            QPushButton {
                background: rgba(58, 106, 174, 160);
                color: #eaf3ff;
                border: 1px solid rgba(179, 211, 255, 110);
                border-radius: 6px;
                padding: 2px 5px;
                font-size: 10px;
                min-height: 18px;
            }
            QPushButton:hover {
                background: rgba(81, 137, 215, 190);
            }
            QPushButton:pressed {
                background: rgba(39, 83, 143, 205);
            }
            #opponent_sidebar {
                background: transparent;
            }
            QPushButton#opponent_btn {
                background: rgba(39, 64, 98, 150);
                color: #cfe5ff;
                border-top: 1px solid rgba(164, 203, 255, 75);
                border-bottom: 1px solid rgba(164, 203, 255, 75);
                border-left: 1px solid rgba(164, 203, 255, 75);
                border-right: 0;
                border-top-left-radius: 5px;
                border-bottom-left-radius: 5px;
                border-top-right-radius: 0;
                border-bottom-right-radius: 0;
                padding: 0;
                font-size: 10px;
                font-weight: 600;
            }
            QPushButton#opponent_btn:hover {
                background: rgba(54, 92, 143, 180);
            }
            QPushButton#opponent_btn:checked {
                background: rgba(68, 118, 183, 210);
                color: #ffffff;
            }
            QTabBar#suit_tabbar::tab {
                background: rgba(39, 64, 98, 150);
                color: #cfe5ff;
                border: 1px solid rgba(164, 203, 255, 70);
                padding: 3px 0;
                margin: 0;
                border-radius: 5px;
                min-width: 36px;
                font-size: 10px;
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
                height: 6px;
                background: rgba(18, 40, 72, 180);
            }
            QSlider::handle:horizontal {
                background: #d9ecff;
                border: 1px solid rgba(52, 92, 143, 230);
                width: 10px;
                margin: -3px 0;
                border-radius: 5px;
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

        blocked = (QPushButton, QSlider, QTabBar)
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

    def _refresh_opponent_buttons(self) -> None:
        for opponent, btn in self._opponent_buttons.items():
            btn.setChecked(opponent == self.current_opponent)

    def _on_opponent_button_clicked(self, opponent: Opponent) -> None:
        self.current_opponent = opponent
        self.current_scenario = "A"
        self._refresh_opponent_buttons()
        self._refresh_scenario_button_ui()
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _on_suit_changed(self, idx: int) -> None:
        self.current_suit = SUIT_ORDER[idx]
        self.render_tile_grid(self.current_opponent, self.current_suit)

    def _reset_all(self) -> None:
        self.model.reset_all(self.current_scenario)
        self.render_tile_grid(self.current_opponent, self.current_suit)
