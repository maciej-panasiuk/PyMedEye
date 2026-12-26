import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QImage, QPixmap
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStackedWidget,
    QWidget,
)
from superqt import QLabeledRangeSlider

from src.gui.console_window import ConsoleWindow
from src.gui.database_browser import DatabaseBrowser
from src.gui.menubar import setup_menubar
from src.gui.metadata_window import MetadataWindow
from src.gui.roi_manager_window import RoiManager
from src.gui.stack.mpr_widget import MprWidget
from src.gui.stack.single_slice_widget import SingleSliceWidget
from src.gui.workspace_window import WorkspaceWindow
from src.processing.dicom_loader import DICOMLoader
from src.processing.image_processor import ImageProcessor


class DICOMViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dicom_loader = DICOMLoader()
        self.image_processor = ImageProcessor()
        self.database_browser = DatabaseBrowser()
        self.metadata_window = MetadataWindow()
        self.ROI_manager = RoiManager()

        self.single_slice_widget = SingleSliceWidget()
        self.mpr_widget = MprWidget()

        global_scope = {
            "dicom_viewer": self,
            "metadata_window": self.metadata_window,
            "roi_manager": self.ROI_manager,
            "database_browser": self.database_browser,
            "dicom_loader": self.dicom_loader,
            "image_processor": self.image_processor,
            "graphics_scene": self.single_slice_widget.graphics_scene,
        }
        global_scope_for_workspace = (
            global_scope.copy()
        )  # jak jest tylko jeden łączony to po użyciu konsoli do workspace się jakiś obiekt dict dodaje który wywala program

        self.console_window = ConsoleWindow(global_scope)

        self.workspace_window = WorkspaceWindow(global_scope_for_workspace)
        self.console_window.global_scope["workspace_window"] = self.workspace_window

        self.database_browser.dicom_file_selected.connect(self.load_dicom_file_from_binary)
        self.ROI_manager.all_roi_removed.connect(self.all_roi_removed)
        self.ROI_manager.roi_removed.connect(self.roi_removed)
        self.ROI_manager.roi_hid.connect(self.hide_roi)

        self.single_slice_widget.roi_added.connect(self.update_roi_manager_list)
        self.single_slice_widget.file_dropped.connect(self.load_dicom_file_from_path)
        self.single_slice_widget.folder_dropped.connect(self.load_dcm_series)
        self.single_slice_widget.slice_changed.connect(self.update_slice)

        self.mpr_widget.file_dropped.connect(self.load_dicom_file_from_path)
        self.mpr_widget.folder_dropped.connect(self.load_dcm_series)
        self.mpr_widget.planes_changed.connect(self.display_image)

        self.current_color_palette = "gray"
        self.transformation_mode = "smooth"

        self.init_gui()

    def init_gui(self):
        self.setWindowTitle("DICOM Viewer")
        self.setMinimumSize(600, 600)
        self.setFont(QFont("Arial", 14))
        self.showMaximized()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.main_layout = QHBoxLayout()
        central_widget.setLayout(self.main_layout)

        self.view_stack = QStackedWidget()
        self.view_stack.addWidget(self.single_slice_widget)
        self.view_stack.addWidget(self.mpr_widget)

        self.scale_layout = QHBoxLayout()

        self.colorscale_label = QLabel()
        self.colorscale_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.colorscale_label.setFixedWidth(25)

        self.window_slider = QLabeledRangeSlider(Qt.Orientation.Vertical)
        self.window_slider.setEdgeLabelMode(QLabeledRangeSlider.EdgeLabelMode.NoLabel)
        self.window_slider.setHandleLabelPosition(QLabeledRangeSlider.LabelPosition.LabelsRight)
        self.window_slider.setContentsMargins(0, 0, 25, 0)
        self.window_slider.setEnabled(False)
        self.window_slider.valueChanged.connect(self.update_windowing)
        self.window_slider.setMinimumWidth(50)

        self.scale_layout.addWidget(self.colorscale_label)
        self.scale_layout.addWidget(self.window_slider)

        self.main_layout.addWidget(self.view_stack, stretch=1)
        self.main_layout.addLayout(self.scale_layout)

        setup_menubar(self)

    def set_drawing_mode(self, enabled, mode, action):
        scene = self.single_slice_widget.graphics_scene
        scene.reset_drawing_flags()

        if enabled:
            scene.draw_mode = mode
            scene.drawing_mode_enabled = True
            action.setText(f"Stop {mode} ROI drawing")
        else:
            scene.currently_drawing = False
            action.setText(f"Start {mode} ROI drawing")

    def set_polygon_drawing_mode(self, enabled):
        self.set_drawing_mode(enabled, "polygon", self.toggle_polygon_drawing)

    def set_freehand_drawing_mode(self, enabled):
        self.set_drawing_mode(enabled, "freehand", self.toggle_freehand_drawing)

    def load_dicom_setup_clear(self):
        self.single_slice_widget.clear_scenes()
        self.mpr_widget.clear_scenes()
        self.update_roi_manager_list()

    def load_dicom_setup_dataload(self, filepath=None, binary=None):
        if filepath is not None and binary is None:
            self.dicom_loader.load_dicom(filepath)
        elif binary is not None and filepath is None:
            self.dicom_loader.load_dicom_from_binary(binary)
        else:
            return None

        pixel_data = self.dicom_loader.get_pixel_data()
        self.propagate_loaded_metadata()
        self.single_slice_widget.set_volume(pixel_data, self.dicom_loader.pixel_spacing)
        self.image_processor.load_pixel_data(pixel_data)
        return pixel_data

    def load_dicom_setup_sliders(self, pixel_data):
        self.window_slider.setMinimum(np.min(pixel_data))
        self.window_slider.setMaximum(np.max(pixel_data))
        self.window_slider.setValue((np.min(pixel_data), np.max(pixel_data)))
        self.window_slider.setEnabled(True)

    def load_dicom_file_from_gui(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open DICOM File", "", "DICOM Files (*.dcm)")
        if not path:
            return
        self.load_dicom_setup_clear()
        pixel_data = self.load_dicom_setup_dataload(filepath=path)
        self.load_dicom_setup_sliders(pixel_data)
        self.display_image()
        self.update_colorscale_image()

    def load_dicom_file_from_path(self, path):
        if not path:
            return
        self.load_dicom_setup_clear()
        pixel_data = self.load_dicom_setup_dataload(filepath=path)
        self.load_dicom_setup_sliders(pixel_data)
        self.display_image()
        self.update_colorscale_image()

    def load_dicom_file_from_binary(self, dicom_binary):
        self.load_dicom_setup_clear()
        pixel_data = self.load_dicom_setup_dataload(binary=dicom_binary)
        self.load_dicom_setup_sliders(pixel_data)
        self.display_image()
        self.update_colorscale_image()

    def load_dcm_series(self, path):
        self.load_dicom_setup_clear()
        pixel_data = self.dicom_loader.load_dcm_series(path)
        self.propagate_loaded_metadata()
        self.single_slice_widget.set_volume(pixel_data, self.dicom_loader.pixel_spacing)
        self.mpr_widget.set_volume(pixel_data, self.dicom_loader.pixel_spacing_3d)
        self.image_processor.load_pixel_data(pixel_data)
        self.load_dicom_setup_sliders(pixel_data)
        self.display_image()
        self.update_colorscale_image()

    def display_image(self):
        if self.dicom_loader.dataset is None:
            return

        if self.view_stack.currentIndex() == 0:
            self.single_slice_widget.render_views(
                self.dicom_loader.pixel_data, self.image_processor, self.current_color_palette, self.transformation_mode
            )
        elif self.view_stack.currentIndex() == 1:
            self.mpr_widget.render_views(self.image_processor, self.current_color_palette, self.transformation_mode)

    def update_slice(self, value):
        self.display_image()
        self.recalculateROIS()

    def recalculateROIS(self):
        for item in self.single_slice_widget.graphics_scene.roi_items:
            item.pixel_spacing = self.single_slice_widget.graphics_scene.pixel_spacing
            item.pixel_array = self.single_slice_widget.graphics_scene.pixel_array
            item.mask_and_pixel_array_to_data()
        self.update_roi_manager_list()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.display_image()
        if self.dicom_loader.dataset is not None:
            self.update_colorscale_image()

    def set_colorscale(self, colorscale):
        self.current_color_palette = colorscale
        self.display_image()
        self.update_colorscale_image()

    def update_colorscale_image(self):
        # colorscale_values ma wymiar (256,3) bo 256 wartości i 3 kanały, nie pasuje to QImage
        colorscale_values = self.image_processor.get_colorscale_values(self.current_color_palette)

        gradient = colorscale_values[:, np.newaxis, :]  # zmiana z (256,3) -> (256,1,3)

        q_image = QImage(gradient, 1, 256, 3, QImage.Format.Format_RGB888)  # 1,256,3 -> width, height, bytesPerLine
        width = 25  # piksele
        height = self.window_slider.height()

        scaled_q_image = q_image.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        pixmap = QPixmap.fromImage(scaled_q_image)
        self.colorscale_label.setPixmap(pixmap)

    def set_scaling_mode(self, mode):
        self.image_processor.set_scaling_mode(mode)

        if mode == "global":
            self.global_scale_action.setChecked(True)
            self.slice_scale_action.setChecked(False)
        elif mode == "slice":
            self.slice_scale_action.setChecked(True)
            self.global_scale_action.setChecked(False)

        self.display_image()

    def update_windowing(self, min_val=None, max_val=None):
        if min_val is None or max_val is None:  # rozróżnienie między wywołaniem przez suwak a z konsoli
            min_val, max_val = self.window_slider.value()
        else:
            self.window_slider.setValue((min_val, max_val))

        self.image_processor.set_window_values(min_val, max_val)
        self.update_colorscale_image()
        self.display_image()

    def change_transformation_mode(self, mode):
        if mode == "smooth":
            self.transformation_mode = "smooth"
            self.smooth_transformation_action.setChecked(True)
            self.fast_transformation_action.setChecked(False)
        elif mode == "fast":
            self.transformation_mode = "fast"
            self.smooth_transformation_action.setChecked(False)
            self.fast_transformation_action.setChecked(True)
        self.display_image()

    def update_roi_manager_list(self):
        self.ROI_manager.roi_items = self.single_slice_widget.graphics_scene.roi_items
        self.ROI_manager.fill_table_with_roi_items()

    def all_roi_removed(self):
        for item in self.single_slice_widget.graphics_scene.roi_items:
            self.single_slice_widget.graphics_scene.removeItem(item)
        self.single_slice_widget.graphics_scene.roi_items.clear()
        self.ROI_manager.roi_items = self.single_slice_widget.graphics_scene.roi_items

    def roi_removed(self, index):
        removed_item = self.single_slice_widget.graphics_scene.roi_items[index]
        self.single_slice_widget.graphics_scene.removeItem(removed_item)

        self.single_slice_widget.graphics_scene.roi_items.pop(index)
        self.ROI_manager.roi_items = self.single_slice_widget.graphics_scene.roi_items

    def hide_roi(self, index, isChecked):
        item_hidden = self.single_slice_widget.graphics_scene.roi_items[index]
        if isChecked:
            item_hidden.setVisible(False)
        else:
            item_hidden.setVisible(True)

    def set_view_mode(self, mode):
        if mode == "Single Slice":
            self.view_stack.setCurrentIndex(0)
        elif mode == "3D MPR":
            self.view_stack.setCurrentIndex(1)
        self.display_image()

    def propagate_loaded_metadata(self):
        self.metadata_window.metadata = self.dicom_loader.get_metadata()
        self.metadata_window.populate_tree()
