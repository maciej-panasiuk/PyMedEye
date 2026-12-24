from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QGridLayout, QWidget

from src.gui.custom_q_scene import CustomQScene
from src.gui.custom_q_view import CustomQView


class MprWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.crosshair = (0, 0, 0)  # z,y,x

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

        self.main_layout = QGridLayout()
        self.main_layout.addWidget(self.axial_view, 0, 0)
        self.main_layout.addWidget(self.coronal_view, 0, 1)
        self.main_layout.addWidget(self.sagittal_view, 1, 0)
        self.main_layout.addWidget(self.oblique_view, 1, 1)

        self.setLayout(self.main_layout)

    def set_volume(self, pixel_data, pixel_spacing_3d):
        pass

    def clear_scenes(self):
        pass

    def render_views(self, image_processor, current_color_palette, transformation_mode):
        pass

    def update_view(self, scene, view, slice_2d, spacing, image_processor, current_color_palette, transformation_mode):
        pass
