from PySide6.QtCore import QFileInfo, Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent, QInputEvent
from PySide6.QtWidgets import QGraphicsView


class CustomQView(QGraphicsView):
    file_dropped = Signal(str)
    folder_dropped = Signal(str)
    plane_moved = Signal(int)

    def __init__(self, scene=None):
        super().__init__(scene)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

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

    def wheelEvent(self, event: QInputEvent):

        if Qt.ControlModifier in event.modifiers():
            if event.angleDelta().y() > 0:
                step = 1.1
            elif event.angleDelta().y() < 0:
                step = 0.9
            self.scale(step, step)
            super().wheelEvent(event)
            return

        if event.angleDelta().y() > 0:
            delta = 1
        elif event.angleDelta().y() < 0:
            delta = -1
        self.plane_moved.emit(delta)
        super().wheelEvent(event)
        return
