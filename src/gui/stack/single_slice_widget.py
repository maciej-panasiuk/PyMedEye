import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QPainter, QPixmap
from PySide6.QtWidgets import QGraphicsPixmapItem, QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget

from src.gui.custom_q_scene import CustomQScene
from src.gui.custom_q_view import CustomQView


class SingleSliceWidget(QWidget):
    roi_added = Signal()
    slice_changed = Signal(int)
    file_dropped = Signal(str)
    folder_dropped = Signal(str)

    def __init__(self):
        super().__init__()

        self.current_slice = 0
        self.slices_num = 0
        self.needs_fit = False

        self.graphics_scene = CustomQScene()
        self.graphics_view = CustomQView(self.graphics_scene)
        self.graphics_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.graphics_view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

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

        self.graphics_scene.roi_added.connect(self.roi_added.emit)
        self.graphics_view.file_dropped.connect(self.file_dropped.emit)
        self.graphics_view.folder_dropped.connect(self.folder_dropped.emit)
        self.slice_slider.valueChanged.connect(self.slider_changed)

    def slider_changed(self, value):
        self.current_slice = value
        self.slice_label.setText(f"{self.current_slice + 1}/{self.slices_num}")
        self.slice_changed.emit(value)

    def set_volume(self, pixel_data: np.ndarray, pixel_spacing):
        self.needs_fit = True
        self.current_slice = 0
        self.graphics_scene.pixel_spacing = pixel_spacing

        if len(pixel_data.shape) == 3:
            self.slices_num = pixel_data.shape[0]
            self.slice_label.setText(f"1/{self.slices_num}")
            self.slice_slider.setMaximum(pixel_data.shape[0] - 1)
            self.slice_slider.setEnabled(True)
        else:
            self.slices_num = 1
            self.slice_label.setText("1/1")
            self.slice_slider.setMaximum(0)
            self.slice_slider.setEnabled(False)

        self.slice_slider.blockSignals(True)
        self.slice_slider.setValue(0)
        self.slice_slider.blockSignals(False)

    def clear_scenes(self):
        self.graphics_scene.clear()
        self.graphics_scene.pixmap_item = None
        self.graphics_scene.roi_items = []
        self.current_slice = 0
        self.slices_num = 1
        self.needs_fit = False
        self.slice_slider.setEnabled(False)
        self.slice_slider.setMaximum(0)
        self.slice_label.setText("0/0")

    def fit_views(self):
        if self.graphics_scene.pixmap_item is not None:
            rect = self.graphics_scene.pixmap_item.sceneBoundingRect()
            self.graphics_view.resetTransform()
            self.graphics_view.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)

    def render_views(self, pixel_data, image_processor, current_color_palette, transformation_mode):
        self.graphics_scene.set_slice_as_2d_pixel_array(pixel_data, self.current_slice)

        colored = image_processor.get_colored_slice(self.current_slice, current_color_palette)
        height, width, channels = colored.shape
        q_image = QImage(colored.data, width, height, channels * width, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)

        if self.graphics_scene.pixmap_item is None:
            self.graphics_scene.pixmap_item = QGraphicsPixmapItem(pixmap)
            self.graphics_scene.addItem(self.graphics_scene.pixmap_item)
        else:
            self.graphics_scene.pixmap_item.setPixmap(pixmap)

        if transformation_mode == "smooth":
            self.graphics_scene.pixmap_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        elif transformation_mode == "fast":
            self.graphics_scene.pixmap_item.setTransformationMode(Qt.TransformationMode.FastTransformation)

        for item in self.graphics_scene.roi_items:
            if item not in self.graphics_scene.items():
                self.graphics_scene.addItem(item)

        self.graphics_scene.setSceneRect(self.graphics_scene.pixmap_item.boundingRect())

        if self.needs_fit:
            self.needs_fit = False
            self.fit_views()
