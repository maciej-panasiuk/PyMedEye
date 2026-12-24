import random

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsScene

from src.config import reversed_polling_rate_ratio, roi_alfa_channel
from src.gui.roi_classes import PathRoi


def get_pen_with_random_colors():
    r, g, b = random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)

    pen = QPen()
    color = QColor(r, g, b)

    pen.setWidth(0)
    pen.setColor(color)

    alfa = roi_alfa_channel

    brush_color = QColor(r, g, b, alfa)
    brush = QBrush(brush_color)

    return pen, brush, color


class CustomQScene(QGraphicsScene):
    roi_added = Signal()

    def __init__(self):
        super().__init__()

        self.last_point_index = 0  # domyślna rejestracja ruchu myszą jest bardzo częsta, tworzy się bardzo dużo punktów ścieżki niepotrzebnie, poprzez zrobienie % można rejestrować tylko co niektóre przyjście eventu ruchu myszy

        self.pixel_spacing = None

        self.roi_items = []

        self.pixmap_item = None

        self.pixel_array = None

        self.currently_drawing = False
        self.currently_drawn_path = None
        self.currently_drawn_item = None

        self.drawing_mode_enabled = False

        self.draw_mode = None

    def set_slice_as_2d_pixel_array(self, pixel_array, current_slice):

        if len(pixel_array.shape) == 3:
            slice = pixel_array[current_slice, :, :]
            self.pixel_array = slice
        else:
            self.pixel_array = pixel_array

        for roi in self.roi_items:
            roi.pixel_array = self.pixel_array
            roi.mask_and_pixel_array_to_data()
        self.roi_added.emit()

    def reset_drawing_flags(self):
        if self.currently_drawn_item is not None:
            self.removeItem(self.currently_drawn_item)
        self.currently_drawn_item = None
        self.currently_drawn_path = None
        self.draw_mode = None
        self.drawing_mode_enabled = False

    def mousePressEvent(self, event):
        if not self.drawing_mode_enabled:
            super().mousePressEvent(event)
            return

        if event.button() == Qt.MouseButton.LeftButton and self.drawing_mode_enabled == True and not self.point_on_pixmap_rect(event.scenePos()):
            self.currently_drawing = False
            super().mousePressEvent(event)
            return

        if self.draw_mode == "freehand":
            if event.button() == Qt.MouseButton.LeftButton and self.drawing_mode_enabled == True and self.point_on_pixmap_rect(event.scenePos()):
                self.last_point_index = 0

                self.currently_drawing = True
                startPoint = event.scenePos()
                self.currently_drawn_path = QPainterPath(startPoint)
                self.currently_drawn_item = PathRoi()
                self.currently_drawn_item.pixel_array = self.pixel_array

                pen, brush, color = get_pen_with_random_colors()

                self.currently_drawn_item.setPen(pen)
                self.currently_drawn_item.setBrush(brush)

                self.currently_drawn_item.color = color

                self.currently_drawn_item.setPath(self.currently_drawn_path)

                self.addItem(self.currently_drawn_item)

        elif self.draw_mode == "polygon":
            if event.button() == Qt.MouseButton.LeftButton and self.drawing_mode_enabled == True and self.point_on_pixmap_rect(event.scenePos()):
                if not self.currently_drawing:
                    self.currently_drawing = True

                    startPoint = event.scenePos()
                    self.currently_drawn_path = QPainterPath(startPoint)
                    self.currently_drawn_item = PathRoi()
                    self.currently_drawn_item.pixel_array = self.pixel_array
                    pen, brush, color = get_pen_with_random_colors()
                    self.currently_drawn_item.setPen(pen)
                    self.currently_drawn_item.setBrush(brush)
                    self.currently_drawn_item.color = color

                    self.currently_drawn_item.setPath(self.currently_drawn_path)
                    self.addItem(self.currently_drawn_item)

                elif (
                    self.currently_drawing
                ):  # przy polygon tylko 1sze kliknięcie to nowy obiekt, każde kolejne to dodanie punktu, trzeba to rozgraniczyc
                    nextpos = event.scenePos()
                    self.currently_drawn_path.lineTo(nextpos)
                    self.currently_drawn_item.setPath(self.currently_drawn_path)
            else:
                if self.currently_drawing:
                    self.currently_drawing = False
                    if self.currently_drawn_item is not None:
                        self.removeItem(self.currently_drawn_item)
                        self.currently_drawn_item = None
                        self.currently_drawn_path = None

                super().mousePressEvent(event)
                return

    def mouseMoveEvent(self, event):
        if not self.drawing_mode_enabled:
            super().mouseMoveEvent(event)
            return

        if self.draw_mode == "freehand":
            if (
                self.currently_drawing
                and event.buttons() == Qt.MouseButton.LeftButton
                and self.drawing_mode_enabled == True
                and self.point_on_pixmap_rect(event.scenePos())
            ):
                if self.last_point_index % reversed_polling_rate_ratio == 0:
                    scenePos = event.scenePos()
                    self.currently_drawn_path.lineTo(scenePos)
                    self.currently_drawn_item.setPath(self.currently_drawn_path)

                self.last_point_index = self.last_point_index + 1
            else:
                super().mouseMoveEvent(event)

        elif self.draw_mode == "polygon":
            super().mouseMoveEvent(event)
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if not self.drawing_mode_enabled:
            super().mouseReleaseEvent(event)
            self.recalculate_roi_after_release(event)
            return

        if self.currently_drawn_item is None and self.currently_drawn_path is None:
            self.currently_drawing = False
            super().mouseReleaseEvent(event)
            return

        if event.button() == Qt.MouseButton.LeftButton and self.drawing_mode_enabled == True and not self.point_on_pixmap_rect(event.scenePos()):
            self.currently_drawing = False
            if self.currently_drawn_item is not None:
                self.removeItem(self.currently_drawn_item)
            self.currently_drawn_path = None
            self.currently_drawn_item = None
            super().mouseReleaseEvent(event)
            return

        if self.draw_mode == "freehand":
            if event.button() == Qt.MouseButton.LeftButton and self.drawing_mode_enabled == True and self.point_on_pixmap_rect(event.scenePos()):
                self.currently_drawing = False
                self.currently_drawn_path.closeSubpath()
                self.currently_drawn_item.setPath(self.currently_drawn_path)

                self.currently_drawn_item.update_mask(self.pixmap_item)

                self.roi_items.append(self.currently_drawn_item)

                self.currently_drawn_path = None
                self.currently_drawn_item = None

                self.roi_added.emit()
            else:
                super().mouseReleaseEvent(event)
        elif self.draw_mode == "polygon":
            super().mouseReleaseEvent(event)
        else:
            super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):

        if self.draw_mode == "polygon":
            if event.button() == Qt.MouseButton.LeftButton and self.drawing_mode_enabled == True and self.point_on_pixmap_rect(event.scenePos()):
                self.currently_drawing = False
                self.currently_drawn_path.closeSubpath()
                self.currently_drawn_item.setPath(self.currently_drawn_path)

                self.currently_drawn_item.update_mask(self.pixmap_item)

                self.roi_items.append(self.currently_drawn_item)

                self.currently_drawn_path = None
                self.currently_drawn_item = None

                self.roi_added.emit()
            else:
                super().mouseDoubleClickEvent(event)
        elif self.draw_mode == "freehand":
            super().mouseDoubleClickEvent(event)
        else:
            super().mouseDoubleClickEvent(event)

    def point_on_pixmap_rect(self, point):
        if self.pixmap_item is None:
            return False

        local_point = self.pixmap_item.mapFromScene(point)
        if self.pixmap_item.contains(local_point):
            return True
        else:
            return False

    def recalculate_roi_after_release(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            for item in self.selectedItems():
                item.pixel_array = self.pixel_array
                item.update_mask(self.pixmap_item)

        self.roi_added.emit()  # przedmiot nie jest "dodawany" tylko aktualizowany ale logika pozostaje ta sama, bezsensownym byłoby tworzenie nowego sygnału
