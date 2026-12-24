from datetime import datetime

from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QAbstractItemView, QGridLayout, QHeaderView, QMainWindow, QPushButton, QTableWidget, QTableWidgetItem, QWidget

from src.database.functions import *


def convert_date(date_str):
    if date_str == "":
        return ""
    else:
        try:
            return datetime.strptime(date_str, "%Y%m%d").strftime("%d.%m.%Y")
        except Exception:
            return date_str


def convert_time(time_str):
    if time_str == "":
        return ""
    try:
        if "." in time_str:
            return datetime.strptime(time_str, "%H%M%S.%f").strftime("%H:%M:%S")
        else:
            return datetime.strptime(time_str, "%H%M%S").strftime("%H:%M:%S")
    except Exception:
        return time_str


class DatabaseBrowser(QMainWindow):
    dicom_file_selected = Signal(bytes)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Database Browser")
        self.setMinimumSize(800, 600)
        self.setFont(QFont("Arial", 13))

        self.central_widget = QWidget()
        self.layout = QGridLayout()
        self.central_widget.setLayout(self.layout)
        self.setCentralWidget(self.central_widget)

        self.add_widgets()

    def add_widgets(self):
        self.patient_table = QTableWidget(self)
        self.layout.addWidget(self.patient_table, 1, 0, 3, 4)
        self.patient_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.patient_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.patient_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.patient_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.patient_table.itemSelectionChanged.connect(self.on_patient_table_check)
        self.patient_table.verticalHeader().setVisible(False)
        self.patient_table.setSortingEnabled(True)

        self.studies_table = QTableWidget(self)
        self.layout.addWidget(self.studies_table, 4, 0, 1, 4)
        self.studies_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.studies_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.studies_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.studies_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.studies_table.itemSelectionChanged.connect(self.on_studies_table_check)
        self.studies_table.verticalHeader().setVisible(False)
        self.studies_table.setSortingEnabled(True)

        self.series_table = QTableWidget(self)
        self.layout.addWidget(self.series_table, 5, 0, 1, 4)
        self.series_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.series_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.series_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.series_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.series_table.itemSelectionChanged.connect(self.on_series_table_check)
        self.series_table.verticalHeader().setVisible(False)
        self.series_table.setSortingEnabled(True)

        self.instances_table = QTableWidget(self)
        self.layout.addWidget(self.instances_table, 6, 0, 1, 4)
        self.instances_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.instances_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.instances_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.instances_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.instances_table.verticalHeader().setVisible(False)
        self.instances_table.setSortingEnabled(True)

        self.load_chosen_record_button = QPushButton("Load chosen record", self)
        self.layout.addWidget(self.load_chosen_record_button, 7, 0, 1, 2)
        self.load_chosen_record_button.clicked.connect(self.load_chosen_record)

        self.refresh_database_button = QPushButton("Refresh database", self)
        self.layout.addWidget(self.refresh_database_button, 7, 2, 1, 2)
        self.refresh_database_button.clicked.connect(self.refresh_database)

        self.layout.setRowStretch(1, 3)
        self.layout.setRowStretch(2, 0)
        self.layout.setRowStretch(5, 2)
        self.layout.setRowStretch(7, 2)

        self.fill_patient_table()

    def clear_given_table(self, table):
        table.clearContents()
        table.setRowCount(0)

    def set_table_item(self, table, row, col, text):
        item = QTableWidgetItem(str(text))
        item.setToolTip(str(text))
        table.setItem(row, col, item)

    def fill_patient_table(self):
        self.clear_given_table(self.patient_table)

        patients_data = get_patients_for_gui()
        self.patient_table.setRowCount(len(patients_data))
        labels = ["Patient ID", "Patient Name", "Patient UID", "Birth Date", "Sex"]
        self.patient_table.setColumnCount(len(labels))
        self.patient_table.setHorizontalHeaderLabels(labels)

        for row_idx, row in enumerate(patients_data):
            self.set_table_item(self.patient_table, row_idx, 0, row[0])
            self.set_table_item(self.patient_table, row_idx, 1, row[1])
            self.set_table_item(self.patient_table, row_idx, 2, row[2])
            self.set_table_item(self.patient_table, row_idx, 3, convert_date(str(row[3])))
            self.set_table_item(self.patient_table, row_idx, 4, row[4])

    def fill_studies_table(self, patient_id):
        self.clear_given_table(self.studies_table)

        studies_data = get_studies_by_patientID_for_gui(patient_id)
        self.studies_table.setRowCount(len(studies_data))
        labels = ["Study Instance UID", "Study Date", "Study Time", "Study Description", "Patient Age", "Patient Weight"]
        self.studies_table.setColumnCount(len(labels))
        self.studies_table.setHorizontalHeaderLabels(labels)

        for row_idx, row in enumerate(studies_data):
            self.set_table_item(self.studies_table, row_idx, 0, row[0])
            self.set_table_item(self.studies_table, row_idx, 1, convert_date(str(row[1])))
            self.set_table_item(self.studies_table, row_idx, 2, convert_time(str(row[2])))
            self.set_table_item(self.studies_table, row_idx, 3, row[3])
            self.set_table_item(self.studies_table, row_idx, 4, row[4])
            self.set_table_item(self.studies_table, row_idx, 5, row[5])

    def fill_series_table(self, study_instance_uid):
        self.clear_given_table(self.series_table)

        series_data = get_series_by_studyUID_for_gui(study_instance_uid)
        self.series_table.setRowCount(len(series_data))
        labels = ["Series Instance UID", "Modality", "Series Number", "Series Description", "Series Date", "Series Time", "Body Part Examined"]
        self.series_table.setColumnCount(len(labels))
        self.series_table.setHorizontalHeaderLabels(labels)

        for row_idx, row in enumerate(series_data):
            self.set_table_item(self.series_table, row_idx, 0, row[0])
            self.set_table_item(self.series_table, row_idx, 1, row[1])
            self.set_table_item(self.series_table, row_idx, 2, row[2])
            self.set_table_item(self.series_table, row_idx, 3, row[3])
            self.set_table_item(self.series_table, row_idx, 4, convert_date(str(row[4])))
            self.set_table_item(self.series_table, row_idx, 5, convert_time(str(row[5])))
            self.set_table_item(self.series_table, row_idx, 6, row[6])

    def fill_instances_table(self, series_instance_uid):
        self.clear_given_table(self.instances_table)

        instances_data = get_instances_by_seriesUID_for_gui(series_instance_uid)
        self.instances_table.setRowCount(len(instances_data))
        labels = ["SOP Instance UID", "File Name", "Rows", "Columns", "Number of Frames", "Photometric Interpretation"]
        self.instances_table.setColumnCount(len(labels))
        self.instances_table.setHorizontalHeaderLabels(labels)

        for row_idx, row in enumerate(instances_data):
            self.set_table_item(self.instances_table, row_idx, 0, row[0])
            self.set_table_item(self.instances_table, row_idx, 1, row[1])
            self.set_table_item(self.instances_table, row_idx, 2, row[2])
            self.set_table_item(self.instances_table, row_idx, 3, row[3])
            self.set_table_item(self.instances_table, row_idx, 4, row[4])
            self.set_table_item(self.instances_table, row_idx, 5, row[5])

    def on_patient_table_check(self):
        selected_row_as_memory = self.patient_table.selectedItems()  # Zwraca obiekt pythona, na tekst -> .text()
        headers = [self.patient_table.horizontalHeaderItem(i).text() for i in range(self.patient_table.columnCount())]

        selected_data = {}
        for idx, item in enumerate(selected_row_as_memory):
            header_name = headers[idx]
            selected_data[header_name] = item.text()

        patient_id = selected_data.get("Patient ID")

        self.fill_studies_table(patient_id)
        self.clear_given_table(self.series_table)
        self.clear_given_table(self.instances_table)

    def on_studies_table_check(self):
        selected_row_as_memory = self.studies_table.selectedItems()
        headers = [self.studies_table.horizontalHeaderItem(i).text() for i in range(self.studies_table.columnCount())]

        selected_data = {}
        for idx, item in enumerate(selected_row_as_memory):
            header_name = headers[idx]
            selected_data[header_name] = item.text()

        study_id = selected_data.get("Study Instance UID")
        self.fill_series_table(study_id)
        self.clear_given_table(self.instances_table)

    def on_series_table_check(self):
        selected_row_as_memory = self.series_table.selectedItems()
        headers = [self.series_table.horizontalHeaderItem(i).text() for i in range(self.series_table.columnCount())]

        selected_data = {}
        for idx, item in enumerate(selected_row_as_memory):
            header_name = headers[idx]
            selected_data[header_name] = item.text()

        series_instance_uid = selected_data.get("Series Instance UID")
        self.fill_instances_table(series_instance_uid)

    def load_chosen_record(self):
        if self.instances_table.selectionModel().hasSelection():
            selected_row_as_memory = self.instances_table.selectedItems()

            headers = [self.instances_table.horizontalHeaderItem(i).text() for i in range(self.instances_table.columnCount())]

            selected_data = {}
            for idx, item in enumerate(selected_row_as_memory):
                header_name = headers[idx]
                selected_data[header_name] = item.text()
        else:
            return

        sop_instance_uid = selected_data.get("SOP Instance UID")

        path = get_filepath_by_sopInstanceUID(sop_instance_uid)

        with open(path, "rb") as file:
            dicom_bytes = file.read()
            self.dicom_file_selected.emit(dicom_bytes)

    def refresh_database(self):
        self.clear_given_table(self.patient_table)
        self.clear_given_table(self.studies_table)
        self.clear_given_table(self.series_table)
        self.clear_given_table(self.instances_table)

        directories_rows = get_imported_directories()
        directories = []
        for row in directories_rows:
            directory = row[0]
            if directory not in directories:
                directories.append(directory)
        if not directories:
            return
        for directory in directories:
            add_folder_to_db(directory)
        self.fill_patient_table()
