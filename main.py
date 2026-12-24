import sys

from PySide6.QtWidgets import QApplication

from src.gui.dicom_viewer import DICOMViewer


def main():
    app = QApplication(sys.argv)
    dicom_viewer = DICOMViewer()
    dicom_viewer.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
