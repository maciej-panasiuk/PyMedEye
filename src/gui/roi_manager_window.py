from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class RoiManager(QMainWindow):
    all_roi_removed = Signal()
    roi_removed = Signal(int)  # int : index

    roi_hid = Signal(int, bool)  # int : index, bool : isChecked

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ROI Manager")
        self.setMinimumSize(800, 600)
        self.setFont(QFont("Arial", 11))

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        menubar = self.menuBar()

        delete_all_ROI = menubar.addMenu("Delete All ROI")
        delete_all_ROI_action = delete_all_ROI.addAction("Delete all ROI")
        delete_all_ROI_action.triggered.connect(self.delete_all_roi)

        self.roi_table = QTableWidget()
        main_layout.addWidget(self.roi_table)

        header_labels = ["Name", "Color", "Total Count", "Min", "Max", "Mean", "Pixels Covered", "Area [cm²]", "Delete", "Hide/Show"]
        self.roi_table.setColumnCount(len(header_labels))
        self.roi_table.setHorizontalHeaderLabels(header_labels)

        self.roi_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.roi_table.verticalHeader().hide()

        self.roi_items = []

        self.delete_roi_button_group = QButtonGroup()
        self.delete_roi_button_group.idClicked.connect(self.delete_roi)  # idClicked automatycznie dosyła int z indeksem do metody

        self.hide_roi_button_group = QButtonGroup()
        self.hide_roi_button_group.setExclusive(False)
        self.hide_roi_button_group.idClicked.connect(self.hide_roi)

        self.roi_table.itemChanged.connect(self.update_roi_name)

    def update_roi_name(self, item):
        header_item = self.roi_table.horizontalHeaderItem(item.column())
        header_text = header_item.text()
        if header_text == "Name":
            row = item.row()
            new_name = item.text()
            self.roi_items[row].name = new_name

    def fill_table_with_roi_items(self):

        self.roi_table.clearContents()
        self.roi_table.setRowCount(0)

        self.roi_table.setRowCount(len(self.roi_items))
        for i, roi in enumerate(self.roi_items):
            label = QLabel()
            pixmap = QPixmap(10, 10)
            pixmap.fill(roi.color)
            label.setPixmap(pixmap)
            label.setScaledContents(True)  # bez tego kolor jest bardzo mały w managerze

            self.roi_table.setItem(i, 0, QTableWidgetItem(roi.name))
            self.roi_table.setCellWidget(i, 1, label)

            item_total = QTableWidgetItem(str(roi.total_count))
            item_total.setFlags(~Qt.ItemFlag.ItemIsEditable)
            self.roi_table.setItem(i, 2, item_total)

            item_min = QTableWidgetItem(str(roi.min_value))
            item_min.setFlags(~Qt.ItemFlag.ItemIsEditable)
            self.roi_table.setItem(i, 3, item_min)

            item_max = QTableWidgetItem(str(roi.max_value))
            item_max.setFlags(~Qt.ItemFlag.ItemIsEditable)
            self.roi_table.setItem(i, 4, item_max)

            mean_display = f"{roi.mean_value:.2f}"
            item_mean = QTableWidgetItem(mean_display)
            item_mean.setFlags(~Qt.ItemFlag.ItemIsEditable)
            self.roi_table.setItem(i, 5, item_mean)

            item_pixels = QTableWidgetItem(str(roi.pixels_covered))
            item_pixels.setFlags(~Qt.ItemFlag.ItemIsEditable)
            self.roi_table.setItem(i, 6, item_pixels)

            item_area = QTableWidgetItem(str(roi.area))
            item_area.setFlags(~Qt.ItemFlag.ItemIsEditable)
            self.roi_table.setItem(i, 7, item_area)

            delete_button = QPushButton("Delete Roi")
            self.delete_roi_button_group.addButton(delete_button, id=i)
            self.roi_table.setCellWidget(i, 8, delete_button)

            hide_button = QCheckBox("Hide")

            if roi.hidden:
                hide_button.click()

            self.hide_roi_button_group.addButton(hide_button, id=i)
            self.roi_table.setCellWidget(i, 9, hide_button)

    def delete_all_roi(self):
        self.roi_table.clearContents()
        self.roi_table.setRowCount(0)

        self.all_roi_removed.emit()

    def delete_roi(self, index):
        self.roi_removed.emit(index)

        self.fill_table_with_roi_items()

    def hide_roi(self, index):
        checkbox = self.hide_roi_button_group.button(index)
        isChecked = checkbox.isChecked()

        hidden_item = self.roi_items[index]

        if isChecked:
            hidden_item.hidden = True  # jeśli przycisk chowania jest wcisniety to flaga zostaje ustawiona na True aby scena wiedziała czy pokazać ROI
        else:
            hidden_item.hidden = False

        self.roi_hid.emit(index, isChecked)
