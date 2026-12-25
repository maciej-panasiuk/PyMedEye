from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from src.gui.custom_q_scene import CustomQScene
from src.gui.custom_q_view import CustomQView


class SingleSliceWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.graphics_scene = CustomQScene()
        self.graphics_view = CustomQView(self.graphics_scene)
        self.graphics_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        self.slice_label = QLabel("0/0")

        self.slice_slider = QSlider(Qt.Orientation.Horizontal)
        self.slice_slider.setMinimum(0)
        self.slice_slider.setMaximum(0)
        self.slice_slider.setValue(0)
        self.slice_slider.setEnabled(False)

        self.slice_layout = QHBoxLayout()
        self.slice_layout.addWidget(self.slice_label)
        self.slice_layout.addWidget(self.slice_slider)

        self.view_layout = QVBoxLayout()
        self.view_layout.addWidget(self.graphics_view)
        self.view_layout.addLayout(self.slice_layout)

        self.setLayout(self.view_layout)
