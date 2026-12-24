import inspect

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QGridLayout,
    QHeaderView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from src.config import allowed_attribute_types


class WorkspaceWindow(QMainWindow):
    def __init__(self, objects):
        super().__init__()
        self.setWindowTitle("Workspace")
        self.setMinimumSize(800, 600)
        self.setFont(QFont("Arial", 11))

        self.tracked_objects = objects
        self.selected_object_key = None
        self.current_keys = []

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QGridLayout()
        main_widget.setLayout(main_layout)

        self.refresh_button = QPushButton("Refresh")
        main_layout.addWidget(self.refresh_button, 0, 0, 1, 2)

        self.object_list_table = QListWidget()
        main_layout.addWidget(self.object_list_table, 1, 0, 4, 1)

        self.attributes_label = QLabel("Attributes")
        self.attributes_table = QTableWidget(0, 3)
        self.attributes_table.setHorizontalHeaderLabels(["Name", "Type", "Value"])
        self.attributes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.attributes_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        main_layout.addWidget(self.attributes_label, 1, 1)
        main_layout.addWidget(self.attributes_table, 2, 1)

        self.methods_label = QLabel("Methods")
        self.methods_table = QTableWidget(0, 2)
        self.methods_table.setHorizontalHeaderLabels(["Name", "Signature"])
        self.methods_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.methods_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        main_layout.addWidget(self.methods_label, 3, 1)
        main_layout.addWidget(self.methods_table, 4, 1)

        main_layout.setColumnStretch(0, 1)
        main_layout.setColumnStretch(1, 3)

        main_layout.setRowStretch(2, 3)
        main_layout.setRowStretch(4, 2)

        self.refresh_button.clicked.connect(self.refresh)
        self.object_list_table.currentItemChanged.connect(self.object_selected)

        self.build_list()

    def build_list(self):
        self.object_list_table.clear()
        self.current_keys = sorted(self.tracked_objects.keys())
        for key in self.current_keys:
            obj = self.tracked_objects[key]
            class_name = type(obj).__name__  # z str i bez __name__ zwraca cały obiekt np. <class 'NMS.gui.roi_classes.PathRoi'>
            item = QListWidgetItem(class_name)
            self.object_list_table.addItem(item)

    def refresh(self):
        selected_key = self.selected_object_key  # zapisanie co było zaznaczone
        self.build_list()
        row = self.current_keys.index(selected_key)
        self.object_list_table.setCurrentRow(row)

        self.build_tables()

    def build_tables(self):
        selected_object = self.get_selected_object()
        self.build_attributes(selected_object)
        self.build_methods(selected_object)

    def build_attributes(self, selected_object):
        self.attributes_table.clearContents()
        self.attributes_table.setRowCount(0)
        attributes = []
        for name in dir(selected_object):
            value = getattr(selected_object, name)
            if callable(value):
                continue
            if not self.is_my_member(selected_object, name):
                continue
            if not isinstance(value, allowed_attribute_types):
                continue
            value_type = type(value)
            display = str(value)
            attributes.append((name, value_type.__name__, display))

        self.attributes_table.setRowCount(len(attributes))
        for idx, (name, type_name, display) in enumerate(attributes):
            name_item = QTableWidgetItem(name)
            type_item = QTableWidgetItem(type_name)
            value_item = QTableWidgetItem(display)
            value_item.setToolTip(display)

            self.attributes_table.setItem(idx, 0, name_item)
            self.attributes_table.setItem(idx, 1, type_item)
            self.attributes_table.setItem(idx, 2, value_item)

    def build_methods(self, selected_object):
        self.methods_table.clearContents()
        self.methods_table.setRowCount(0)
        methods = []
        for name in dir(selected_object):
            value = getattr(selected_object, name)
            if not callable(value):
                continue
            if not self.is_my_member(selected_object, name):
                continue
            try:  # try potrzebny gdy nie ma filtru bo nie da sie pobrac metod qt
                signature = str(inspect.signature(value))
            except Exception:
                signature = "()"
            methods.append((name, signature))
        self.methods_table.setRowCount(len(methods))
        for idx, (name, signature) in enumerate(methods):
            self.methods_table.setItem(idx, 0, QTableWidgetItem(name))
            self.methods_table.setItem(idx, 1, QTableWidgetItem(signature))

    def object_selected(self):
        row = self.object_list_table.currentRow()
        self.selected_object_key = self.current_keys[row]
        self.build_tables()

    def get_selected_object(self):
        row = self.object_list_table.currentRow()
        self.selected_object_key = self.current_keys[row]
        return self.tracked_objects.get(self.selected_object_key)

    def is_my_member(self, selected_object, name):
        if name.startswith("__") and name.endswith("__"):
            return False
        if name in selected_object.__dict__:  # zwraca słownik atrybutów instancji
            return True
        ignored_modules = "PySide6"
        for classs in type(
            selected_object
        ).mro():  # iteruje po wszystkich klasach zgodnie z MRO bo okno dziedziczy po mainwindow ktore tez po czyms dziedziczy itd.
            if name in classs.__dict__:
                module = classs.__module__
                if module.startswith(ignored_modules):
                    return False
                else:
                    return True
        return False
