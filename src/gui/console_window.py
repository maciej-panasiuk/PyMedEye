from PySide6.QtWidgets import QDialog, QGridLayout, QMainWindow, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget


class ConsoleWindow(QMainWindow):
    def __init__(self, global_scope):
        super().__init__()
        self.global_scope = global_scope

        self.help_text = """Available methods:
            dicom_viewer.load_dicom_file_from_path("path") -> loads a DICOM file from path
            dicom_viewer.load_dicom_file_from_gui() -> opens a file dialog to select a DICOM file
            dicom_viewer.update_windowing(min, max) -> sets the image windowing (min/max values)
            dicom_viewer.set_colorscale("palette") -> changes the color palette
            dicom_viewer.set_scaling_mode("global"/"slice") -> changes scaling mode (global for 3D volumen vs current slice)
            dicom_viewer.change_transformation_mode("smooth"/"fast") -> changes interpolation mode (bilinear vs nearest neighbor)
            dicom_viewer.update_slice(slice_nr) -> changes the current slice
            dicom_viewer.set_freehand_drawing_mode(True/False) -> enables/disables freehand ROI drawing mode
            dicom_viewer.set_polygon_drawing_mode(True/False) -> enables/disables polygon ROI drawing mode
            roi_manager.show() -> opens the ROI manager window
            metadata_window.show() -> opens the metadata window
            database_browser.show() -> opens the database browser window
            workspace_window.show() -> opens the workspace window (object inspector)
            metadata_window.show_raw_metadata() -> shows raw metadata
            roi_manager.delete_all_roi() -> deletes all ROI objects from the scene
            """

        self.setWindowTitle("Console")
        self.setMinimumSize(600, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.grid_layout = QGridLayout()
        central_widget.setLayout(self.grid_layout)

        self.exec_button = QPushButton("Execute Input")
        self.exec_button.clicked.connect(self.execute_code)

        self.help_window = QDialog()
        self.help_window.setWindowTitle("Help Window")
        self.help_window.setMinimumSize(300, 400)

        self.show_help_button = QPushButton("Help")
        self.show_help_button.clicked.connect(self.show_help_window)

        self.text_edit = QPlainTextEdit()

        self.grid_layout.addWidget(self.exec_button, 0, 0, 1, 1)
        self.grid_layout.addWidget(self.show_help_button, 0, 2, 1, 1)
        self.grid_layout.addWidget(self.text_edit)

    def execute_code(self):
        text = self.text_edit.toPlainText()
        try:
            exec(text, globals=self.global_scope)
        except Exception as e:
            print(e)

    def show_help_window(self):

        layout = QVBoxLayout()
        self.help_window.setLayout(layout)

        help_text_placeholder = QPlainTextEdit()
        help_text_placeholder.setReadOnly(True)
        help_text_placeholder.setPlainText(self.help_text)

        layout.addWidget(help_text_placeholder)
        self.help_window.show()
