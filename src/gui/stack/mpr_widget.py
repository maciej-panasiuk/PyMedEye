import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap, QTransform
from PySide6.QtWidgets import QGraphicsLineItem, QGraphicsPixmapItem, QGridLayout, QWidget

from src.gui.custom_q_scene import CustomQScene
from src.gui.custom_q_view import CustomQView


class MprWidget(QWidget):
    file_dropped = Signal(str)
    folder_dropped = Signal(str)
    planes_changed = Signal()

    def __init__(self):
        super().__init__()

        self.current_z = 0  # axial, red
        self.current_y = 0  # coronal, green
        self.current_x = 0  # sagittal, blue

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

        self.axial_view.plane_moved.connect(lambda move: self.update_planes(move, "axial"))
        self.coronal_view.plane_moved.connect(lambda move: self.update_planes(move, "coronal"))
        self.sagittal_view.plane_moved.connect(lambda move: self.update_planes(move, "sagittal"))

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
            self.current_z = z // 2
            self.current_y = y // 2
            self.current_x = x // 2
        else:
            self.current_z = 0
            self.current_y = 0
            self.current_x = 0

        self.init_crosshair_lines()

    def clear_scenes(self):
        self.needs_fit = False

        self.image_volume = None

        self.current_z = 0
        self.current_y = 0
        self.current_x = 0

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
        z = self.current_z
        y = self.current_y
        x = self.current_x

        axial_slice = self.image_volume[z, :, :]
        coronal_slice = self.image_volume[:, y, :]
        coronal_slice = np.flip(coronal_slice, 0).copy()  # bez tego widoki są flipniete do góry nogami
        sagittal_slice = self.image_volume[:, :, x]
        sagittal_slice = np.flip(sagittal_slice, 0).copy()

        sx, sy, sz = self.pixel_spacing_3d if self.pixel_spacing_3d else (1.0, 1.0, 1.0)

        self.update_view(self.axial_scene, axial_slice, (sx, sy), image_processor, current_color_palette, transformation_mode)
        self.update_view(self.coronal_scene, coronal_slice, (sx, sz), image_processor, current_color_palette, transformation_mode)
        self.update_view(self.sagittal_scene, sagittal_slice, (sy, sz), image_processor, current_color_palette, transformation_mode)

        if self.axial_scene.pixmap_item is not None and self.coronal_scene.pixmap_item is not None and self.sagittal_scene.pixmap_item is not None:
            self.axial_line_to_coronal.setParentItem(self.coronal_scene.pixmap_item)
            self.axial_line_to_sagittal.setParentItem(self.sagittal_scene.pixmap_item)
            self.coronal_line_to_axial.setParentItem(self.axial_scene.pixmap_item)
            self.coronal_line_to_sagittal.setParentItem(self.sagittal_scene.pixmap_item)
            self.sagittal_line_to_axial.setParentItem(self.axial_scene.pixmap_item)
            self.sagittal_line_to_coronal.setParentItem(self.coronal_scene.pixmap_item)

        self.update_crosshairs()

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

    def init_crosshair_lines(self):
        axial_pen = QPen(QColor(255, 0, 0))
        axial_pen.setWidth(0)
        coronal_pen = QPen(QColor(0, 255, 0))
        coronal_pen.setWidth(0)
        sagittal_pen = QPen(QColor(0, 0, 255))
        sagittal_pen.setWidth(0)

        self.axial_line_to_coronal = QGraphicsLineItem()  # in coronal & sagittal
        self.axial_line_to_coronal.setPen(axial_pen)
        self.axial_line_to_sagittal = QGraphicsLineItem()
        self.axial_line_to_sagittal.setPen(axial_pen)

        self.coronal_line_to_axial = QGraphicsLineItem()  # in axial & sagittal
        self.coronal_line_to_axial.setPen(coronal_pen)
        self.coronal_line_to_sagittal = QGraphicsLineItem()
        self.coronal_line_to_sagittal.setPen(coronal_pen)

        self.sagittal_line_to_axial = QGraphicsLineItem()  # in axial & coronal
        self.sagittal_line_to_axial.setPen(sagittal_pen)
        self.sagittal_line_to_coronal = QGraphicsLineItem()
        self.sagittal_line_to_coronal.setPen(sagittal_pen)

        self.update_crosshairs()

    def update_crosshairs(self):
        z_max, y_max, x_max = np.asarray(self.image_volume.shape) - 1
        z_min, y_min, x_min = 0, 0, 0
        z_flipped = z_min + z_max - self.current_z

        self.coronal_line_to_axial.setLine(x_min, self.current_y, x_max, self.current_y)  # unbelievably hard to visualize
        self.sagittal_line_to_axial.setLine(self.current_x, y_min, self.current_x, y_max)

        self.axial_line_to_coronal.setLine(x_min, z_flipped, x_max, z_flipped)
        self.sagittal_line_to_coronal.setLine(self.current_x, z_min, self.current_x, z_max)

        self.axial_line_to_sagittal.setLine(y_min, z_flipped, y_max, z_flipped)
        self.coronal_line_to_sagittal.setLine(self.current_y, z_min, self.current_y, z_max)

    def update_planes(self, move: int, plane: str):
        z_max, y_max, x_max = np.asarray(self.image_volume.shape) - 1
        z_min, y_min, x_min = 0, 0, 0

        if plane == "axial":
            if move == 1 and self.current_z < z_max:
                self.current_z += 1
            elif move == -1 and self.current_z > z_min:
                self.current_z -= 1
        elif plane == "coronal":
            if move == 1 and self.current_y < y_max:
                self.current_y += 1
            elif move == -1 and self.current_y > y_min:
                self.current_y -= 1
        elif plane == "sagittal":
            if move == 1 and self.current_x < x_max:
                self.current_x += 1
            elif move == -1 and self.current_x > x_min:
                self.current_x -= 1

        self.planes_changed.emit()
