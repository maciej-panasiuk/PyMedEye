import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QImage, QPainter
from PySide6.QtWidgets import QGraphicsItem, QGraphicsPathItem


class RoiBase:
    instance_count = 0

    def __init__(self):

        self.name = ""
        self.color = None
        self.total_count = None
        self.min_value = None
        self.max_value = None
        self.mean_value = None
        self.mode = None
        self.pixels_covered = None
        self.area = None

        self.hidden = False

        self.binary_mask = None
        self.pixel_array = None
        RoiBase.instance_count += 1

        self.get_starting_data()

    def get_starting_data(self):
        self.name = "ROI" + str(self.instance_count)


class PathRoi(RoiBase, QGraphicsPathItem):
    def __init__(self):
        RoiBase.__init__(self)
        QGraphicsPathItem.__init__(self)

        self.mode = "Path"

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)

    def itemChange(
        self, change, value
    ):  # metoda była używana gdy każde przeniesienie ROI powodowało przeliczenie parametrów, bylo to bardzo obciażające obliczeniowo, teraz przeliczenie jest tylko po puszczeniu więc metoda nic nie robi
        return QGraphicsItem.itemChange(self, change, value)

    def mask_and_pixel_array_to_data(self):

        pixel_count = int(np.sum(self.binary_mask))
        self.pixels_covered = pixel_count
        try:
            row_spacing, col_spacing = self.scene().pixel_spacing
            self.area = float(pixel_count) * float(row_spacing) * float(col_spacing) / 100
        except Exception:
            self.area = 0.0
        self.area = round(self.area, 2)

        if pixel_count == 0:
            self.total_count = 0
            self.min_value = 0
            self.max_value = 0
            self.mean_value = 0.0
            return

        roi_values = self.pixel_array[self.binary_mask]

        self.total_count = int(np.sum(roi_values))
        self.min_value = int(np.min(roi_values))
        self.max_value = int(np.max(roi_values))
        self.mean_value = float(np.mean(roi_values))

    def update_mask(self, pixmap_item):
        width, height = int(pixmap_item.boundingRect().width()), int(pixmap_item.boundingRect().height())
        mask_image = QImage(width, height, QImage.Format.Format_Grayscale8)
        mask_image.fill(0)

        color = QColor(255, 255, 255)
        brush = QBrush(color)

        qpainter = QPainter(mask_image)
        qpainter.setPen(Qt.PenStyle.NoPen)
        qpainter.setBrush(brush)

        path = self.path()
        mapped_to_pixmap_path = self.mapToItem(pixmap_item, path)

        # qpainter.drawPath(local_path)
        qpainter.fillPath(mapped_to_pixmap_path, brush)
        qpainter.end()

        image_ptr = mask_image.constBits()
        array = np.frombuffer(image_ptr, dtype=np.uint8).reshape(height, width)

        mask = array > 0
        self.binary_mask = mask
        self.mask_and_pixel_array_to_data()
