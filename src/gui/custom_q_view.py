from PySide6.QtCore import QFileInfo, Signal
from PySide6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent
from PySide6.QtWidgets import QGraphicsView


class CustomQView(QGraphicsView):
    file_dropped = Signal(str)
    folder_dropped = Signal(str)

    def __init__(self, scene=None):
        super().__init__(scene)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dragMoveEvent(self, event: QDragMoveEvent):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            path_info = QFileInfo(path)

            if path_info.isFile():
                self.file_dropped.emit(path)
            elif path_info.isDir():
                self.folder_dropped.emit(path)
