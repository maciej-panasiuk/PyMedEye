import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QPainter, QPixmap, QTransform
from PySide6.QtWidgets import QGraphicsPixmapItem, QGridLayout, QWidget

from src.gui.custom_q_scene import CustomQScene
from src.gui.custom_q_view import CustomQView


class MprWidget(QWidget):
    file_dropped = Signal(str)
    folder_dropped = Signal(str)

    def __init__(self):
        super().__init__()

        self.crosshair = (0, 0, 0)  # z,y,x
        self.needs_fit = False

        self.image_volume = None
        self.pixel_spacing_3d = None

        self.axial_scene = CustomQScene()
        self.axial_view = CustomQView(self.axial_scene)
        self.axial_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        self.coronal_scene = CustomQScene()
        self.coronal_view = CustomQView(self.coronal_scene)
        self.coronal_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        self.sagittal_scene = CustomQScene()
        self.sagittal_view = CustomQView(self.sagittal_scene)
        self.sagittal_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        self.oblique_scene = CustomQScene()
        self.oblique_view = CustomQView(self.oblique_scene)
        self.oblique_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        self.axial_view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.coronal_view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.sagittal_view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.oblique_view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        self.views = [self.axial_view, self.coronal_view, self.sagittal_view]
        self.scenes = [self.axial_scene, self.coronal_scene, self.sagittal_scene]

        for view in self.views:
            view.file_dropped.connect(self.file_dropped.emit)
            view.folder_dropped.connect(self.folder_dropped.emit)

        self.main_layout = QGridLayout()
        self.main_layout.addWidget(self.axial_view, 0, 0)
        self.main_layout.addWidget(self.coronal_view, 0, 1)
        self.main_layout.addWidget(self.sagittal_view, 1, 0)
        self.main_layout.addWidget(self.oblique_view, 1, 1)

        self.setLayout(self.main_layout)

    def set_volume(self, pixel_data: np.ndarray, pixel_spacing_3d):
        self.needs_fit = True  # nowy wolumen wymaga fitowania do okna przed możliwością scrollowania i zoomowania

        pixel_data = np.squeeze(pixel_data)

        self.image_volume = pixel_data
        self.pixel_spacing_3d = tuple(pixel_spacing_3d[0:3]) if len(pixel_spacing_3d) == 3 else (1.0, 1.0, 1.0)

        if pixel_data.ndim == 3:
            z, y, x = pixel_data.shape
            self.crosshair = (z // 2, y // 2, x // 2)
        else:
            self.crosshair = (0, 0, 0)

    def clear_scenes(self):
        self.needs_fit = False

        self.image_volume = None
        self.crosshair = (0, 0, 0)
        self.pixel_spacing_3d = None

        for scene in self.scenes:
            scene.clear()
            scene.pixmap_item = None

    def fit_views(self):
        for view, scene in zip(self.views, self.scenes):
            if scene.pixmap_item is not None:
                rect = scene.pixmap_item.sceneBoundingRect()
                view.resetTransform()
                view.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)

    def render_views(self, image_processor, current_color_palette, transformation_mode):
        z, y, x = self.crosshair

        axial_slice = self.image_volume[z, :, :]
        coronal_slice = self.image_volume[:, y, :]
        coronal_slice = np.flip(coronal_slice, 0).copy()  # bez tego widoki są flipniete do góry nogami
        sagittal_slice = self.image_volume[:, :, x]
        sagittal_slice = np.flip(sagittal_slice, 0).copy()

        sx, sy, sz = self.pixel_spacing_3d if self.pixel_spacing_3d else (1.0, 1.0, 1.0)

        self.update_view(self.axial_scene, axial_slice, (sx, sy), image_processor, current_color_palette, transformation_mode)
        self.update_view(self.coronal_scene, coronal_slice, (sx, sz), image_processor, current_color_palette, transformation_mode)
        self.update_view(self.sagittal_scene, sagittal_slice, (sy, sz), image_processor, current_color_palette, transformation_mode)

        if self.needs_fit:
            self.needs_fit = False
            self.fit_views()

    def update_view(self, scene, slice_2d, spacing, image_processor, current_color_palette, transformation_mode):
        colored = image_processor.color_slice_2d(slice_2d, current_color_palette)

        height, width, channels = colored.shape
        q_image = QImage(colored.data, width, height, channels * width, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)

        if scene.pixmap_item is None:
            scene.pixmap_item = QGraphicsPixmapItem(pixmap)
            scene.addItem(scene.pixmap_item)
        else:
            scene.pixmap_item.setPixmap(pixmap)

        if transformation_mode == "smooth":
            scene.pixmap_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        elif transformation_mode == "fast":
            scene.pixmap_item.setTransformationMode(Qt.TransformationMode.FastTransformation)

        s1, s2 = spacing[0], spacing[1]
        scene.pixmap_item.setTransform(QTransform.fromScale(1.0, s2 / s1))

        rect = scene.pixmap_item.sceneBoundingRect()
        scene.setSceneRect(rect)
