"""Közös robotkamera és személyre szabható natív munkafelület."""
import json
import math

from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QMenu, QTabWidget, QToolButton, QWidget

from core.robot import Robot
from gui.game_view import GameView
from gui.notifications import NotificationCenter
from gui.workspace_panel import WorkspacePanel


class GameWorkspace(QWidget):
    SETTINGS_KEY = 'workspace/layoutV1'

    def __init__(self, robot: Robot, parent=None, *, settings=None) -> None:
        super().__init__(parent)
        self.setObjectName('workspace')
        self.settings = settings
        self.immersive = False
        self.block_mode = True
        self.ui_scale = 1.
        self.hud_hidden = False
        self.custom = {'game': {}, 'editor': {}}
        self.hidden = {'game': set(), 'editor': set()}
        self.order = {'game': [], 'editor': []}
        self.camera = GameView(robot, self)
        self.camera.hide()
        self.header = WorkspacePanel('workspaceHeader', self, glass=False)
        self.header.setMinimumSize(800, 78)
        self.map_panel, self.map_layout = self.panel('BÁNYA // TÉRKÉP', 'mapPanel', right=True)
        self.editor_panel, self.editor_layout = self.panel('ROBOTPROGRAM', 'editorPanel')
        self.inspector_panel, self.inspector_layout = self.panel('KÉZI VEZÉRLÉS', 'inspectorPanel')
        self.panels = {'header': self.header, 'editor': self.editor_panel,
                       'map': self.map_panel, 'inspector': self.inspector_panel}
        self.camera.backdrop_changed.connect(self.refresh_glass)
        self.inspector = QTabWidget()
        self.inspector.setMinimumHeight(64)
        self.inspector_layout.addWidget(self.inspector, 1)
        self.panel_button = QToolButton(self)
        self.panel_button.setText('Panelek')
        self.panel_button.setObjectName('panelMenuButton')
        self.panel_button.setToolTip('Panelek megjelenítése és elrendezése (F4)')
        self.panel_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.panel_menu = QMenu(self.panel_button)
        self.panel_button.setMenu(self.panel_menu)
        self.panel_actions = {}
        for key, label in [('header', 'Fejléc'), ('editor', 'Robotprogram'),
                           ('map', 'Bánya / térkép'), ('inspector', 'Kézi vezérlés és futási adatok')]:
            action = self.panel_menu.addAction(label)
            action.setCheckable(True)
            action.triggered.connect(lambda checked, name=key: self.set_panel_visible(name, checked))
            self.panel_actions[key] = action
            panel = self.panels[key]
            panel.geometry_edited.connect(lambda name=key: self.remember_geometry(name))
            panel.hide_requested.connect(lambda name=key: self.set_panel_visible(name, False))
            panel.activated.connect(lambda name=key: self.activate_panel(name))
        self.panel_menu.addSeparator()
        self.hud_action = self.panel_menu.addAction('Felület elrejtése (F11)', self.toggle_hud)
        self.panel_menu.addAction('Elrendezés visszaállítása', self.reset_layout)
        self.panel_menu.aboutToShow.connect(self.sync_menu)
        self.notifications = NotificationCenter(self)
        self.load_layout()
        self.set_ui_scale(1.)

    def set_ui_scale(self, scale):
        self.ui_scale = scale
        for name, size in {'header': (800, 78), 'editor': (420, 300),
                           'map': (230, 170), 'inspector': (310, 210)}.items():
            self.panels[name].setMinimumSize(*(round(value * scale) for value in size))
            self.panels[name].set_ui_scale(scale)
        self.inspector.setMinimumHeight(round(64 * scale))
        for panel in self.panels.values():
            if panel.layout() is not None:
                panel.layout().invalidate()
                panel.layout().activate()
        self.arrange_panels()

    @property
    def mode(self):
        return 'game' if self.immersive else 'editor'

    def panel(self, title, name, *, right=False):
        panel = WorkspacePanel(name, self, title, right=right)
        shadow = QGraphicsDropShadowEffect(panel)
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 120))
        panel.setGraphicsEffect(shadow)
        return panel, panel.content_layout

    def refresh_glass(self):
        if self.immersive:
            for panel in self.panels.values():
                if panel.isVisible():
                    panel.update()

    def load_layout(self):
        if self.settings is None:
            return
        try:
            data = json.loads(self.settings.value(self.SETTINGS_KEY, '{}'))
        except (ValueError, TypeError):
            return
        if not isinstance(data, dict):
            return
        for mode in self.custom:
            state = data.get(mode, {})
            if not isinstance(state, dict):
                continue
            geometry = state.get('geometry', {})
            if isinstance(geometry, dict):
                for name, values in geometry.items():
                    if (name in self.panels and isinstance(values, list) and len(values) == 4
                            and all(type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1 for v in values)
                            and values[2] > 0 and values[3] > 0):
                        self.custom[mode][name] = values
            hidden, order = state.get('hidden', []), state.get('order', [])
            if isinstance(hidden, list):
                self.hidden[mode] = {name for name in hidden if isinstance(name, str) and name in self.panels}
            if isinstance(order, list):
                self.order[mode] = list(dict.fromkeys(name for name in order if isinstance(name, str) and name in self.panels))

    def save_layout(self):
        if self.settings is not None:
            data = {mode: {'geometry': self.custom[mode], 'hidden': sorted(self.hidden[mode]),
                           'order': self.order[mode]} for mode in self.custom}
            self.settings.setValue(self.SETTINGS_KEY, json.dumps(data))
            self.settings.sync()

    def remember_geometry(self, name):
        rect = self.panels[name].geometry()
        self.custom[self.mode][name] = [rect.x() / self.width(), rect.y() / self.height(),
                                        rect.width() / self.width(), rect.height() / self.height()]
        self.save_layout()

    def activate_panel(self, name):
        order = self.order[self.mode]
        if name in order:
            order.remove(name)
        order.append(name)
        self.panels[name].raise_()
        self.panel_button.raise_()
        self.notifications.raise_()

    def set_panel_visible(self, name, visible):
        if visible:
            self.hidden[self.mode].discard(name)
            self.hud_hidden = False
            self.activate_panel(name)
        else:
            self.hidden[self.mode].add(name)
        self.update_visibility()
        self.save_layout()
        if not visible:
            (self.camera if self.immersive else self.panel_button).setFocus()

    def reveal_panel(self, name):
        if self.hud_hidden or name in self.hidden[self.mode]:
            self.set_panel_visible(name, True)
        self.activate_panel(name)

    def sync_menu(self):
        for name, action in self.panel_actions.items():
            action.setChecked(not self.hud_hidden and name not in self.hidden[self.mode])
        self.hud_action.setText('Felület visszahozása (F11)' if self.hud_hidden else 'Felület elrejtése (F11)')

    def show_panel_menu(self):
        self.panel_menu.popup(self.panel_button.mapToGlobal(QPoint(0, self.panel_button.height())))

    def update_visibility(self):
        for name, panel in self.panels.items():
            panel.setVisible(not self.hud_hidden and name not in self.hidden[self.mode])
        self.panel_button.raise_()
        self.notifications.raise_()
        self.sync_menu()

    def toggle_hud(self):
        self.hud_hidden = not self.hud_hidden
        self.update_visibility()
        (self.camera if self.immersive else self.panel_button).setFocus()

    def reset_layout(self):
        self.custom[self.mode].clear()
        self.hidden[self.mode].clear()
        self.order[self.mode].clear()
        self.hud_hidden = False
        self.arrange_panels()
        self.save_layout()

    def set_immersive(self, enabled):
        self.immersive = enabled
        self.hud_hidden = False
        self.camera.setVisible(enabled)
        self.arrange_panels()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'panels'):
            self.arrange_panels()

    def set_block_mode(self, enabled):
        self.block_mode = enabled
        self.arrange_panels()

    def arrange_panels(self):
        width, height = self.width(), self.height()
        scale = self.ui_scale
        sx, sy = max(round(12 * scale), round(width * .035)), max(round(12 * scale), round(height * .03))
        self.camera.setGeometry(self.rect())
        self.notifications.setGeometry(self.rect())
        self.panel_button.adjustSize()
        self.panel_button.move(width - self.panel_button.width() - 16, 8)
        bottom = height - sy
        sy = max(sy, self.panel_button.height() + 8)
        gap = max(round(12 * scale), round(height * .018))
        header_height = max(round(78 * scale), self.header.minimumSizeHint().height())
        top = sy + header_height + gap
        available = max(1, bottom - top)
        usable = width - 2 * sx
        map_min = self.map_panel.minimumSize().expandedTo(self.map_panel.minimumSizeHint()).height()
        inspector_min = self.inspector_panel.minimumSize().expandedTo(self.inspector_panel.minimumSizeHint()).height()
        right_min = self.inspector_panel.minimumSize().expandedTo(self.inspector_panel.minimumSizeHint()).width()
        if self.immersive:
            right_width = max(right_min, round(usable * .31))
            left_width = min(round(usable * .56), usable - right_width - gap)
            editor_height = min(available, max(round(360 * scale), round(height * .55)))
            inspector_height = max(inspector_min, min(round(height * .33), available - map_min - gap))
            map_width = max(round(230 * scale), round(usable * .24))
            maze = self.camera.robot.maze
            map_content = round(map_width * min(1., maze.rows / maze.cols)) + round(130 * scale)
            map_height = max(map_min, min(max(round(height * .27), map_content), available - inspector_height - gap))
            defaults = {'editor': QRect(sx, bottom - editor_height, left_width, editor_height),
                        'inspector': QRect(width - sx - right_width, bottom - inspector_height, right_width, inspector_height),
                        'map': QRect(width - sx - map_width, top, map_width, map_height)}
        else:
            right_width = max(right_min, round(usable * .38))
            left_width = usable - right_width - gap
            inspector_height = max(inspector_min, min(round(available * .46), available - map_min - gap))
            map_height = available - inspector_height - gap
            defaults = {'editor': QRect(sx, top, left_width, available),
                        'map': QRect(width - sx - right_width, top, right_width, map_height),
                        'inspector': QRect(width - sx - right_width, bottom - inspector_height, right_width, inspector_height)}
        defaults['header'] = QRect(sx, sy, usable, header_height)
        for name, panel in self.panels.items():
            rect = defaults[name]
            if name in self.custom[self.mode]:
                x, y, w, h = self.custom[self.mode][name]
                rect = QRect(round(x * width), round(y * height), round(w * width), round(h * height))
            panel.setGeometry(panel.bounded_geometry(rect))
            if panel.graphicsEffect():
                panel.graphicsEffect().setEnabled(self.immersive)
        self.camera.lower()
        self.header.raise_()
        for name in self.order[self.mode]:
            self.panels[name].raise_()
        self.update_visibility()
