from datetime import datetime

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QDialog, QMainWindow, QPlainTextEdit, QPushButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget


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


class MetadataWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.raw_metadata_text_placeholder = None
        self.setWindowTitle("Metadata")
        self.setMinimumSize(1200, 400)
        self.setFont(QFont("Arial", 12))

        central_widget = QWidget(self)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self.show_raw_metadata_button = QPushButton("Show Raw Metadata")
        self.show_raw_metadata_button.clicked.connect(self.show_raw_metadata)
        main_layout.addWidget(self.show_raw_metadata_button)

        self.tree_widget = QTreeWidget(self)
        self.tree_widget.setColumnCount(5)
        self.tree_widget.setHeaderLabels(["Attribute Name", "Dicom Tag", "Value", "VR", "VM"])
        main_layout.addWidget(self.tree_widget)

        self.metadata = None

        self.patient_data_attributes_to_get = ["PatientName", "PatientID", "PatientSex", "PatientAge"]

        self.study_data_attributes_to_get = ["StudyDate", "StudyTime", "Modality"]

        self.image_data_attributes_to_get = [
            "ImageType",
            "CountsAccumulated",
            "PhotometricInterpretation",
            "NumberOfFrames",
            "Rows",
            "Columns",
            "PixelSpacing",
            "BitsAllocated",
        ]

        self.technical_data_attributes_to_get = ["InstitutionName", "InstitutionAddress"]

        self.raw_metadata_window = QDialog()
        self.raw_metadata_window.setWindowTitle("Raw Metadata")
        self.raw_metadata_window.setMinimumSize(600, 400)

        layout = QVBoxLayout()
        self.raw_metadata_window.setLayout(layout)

        self.raw_metadata_text_placeholder = QPlainTextEdit()
        self.raw_metadata_text_placeholder.setReadOnly(True)
        self.raw_metadata_text_placeholder.setPlainText(str(self.metadata))
        layout.addWidget(self.raw_metadata_text_placeholder)

    def populate_tree(self):
        self.tree_widget.clear()

        self.patient_category = QTreeWidgetItem()
        self.patient_category.setText(0, "Patient Data")
        self.tree_widget.addTopLevelItem(self.patient_category)

        self.study_category = QTreeWidgetItem()
        self.study_category.setText(0, "Study Data")
        self.tree_widget.addTopLevelItem(self.study_category)

        self.image_category = QTreeWidgetItem()
        self.image_category.setText(0, "Image Data")
        self.tree_widget.addTopLevelItem(self.image_category)

        self.radiopharmaceutics_category = QTreeWidgetItem()
        self.radiopharmaceutics_category.setText(0, "Radiopharmaceutical Data")
        self.tree_widget.addTopLevelItem(self.radiopharmaceutics_category)

        self.technical_category = QTreeWidgetItem()
        self.technical_category.setText(0, "Technical Data")
        self.tree_widget.addTopLevelItem(self.technical_category)

        self.populate_patient_data()
        self.populate_study_data()
        self.populate_image_data()
        self.populate_pharmaceutics_data()
        self.populate_technical_data()
        self.update_raw_metadata()

    def populate_patient_data(self):
        for attribute in self.patient_data_attributes_to_get:
            if attribute in self.metadata:
                elem = self.metadata.data_element(attribute)
                value, tag, VR, VM = elem.value, elem.tag, elem.VR, elem.VM

                value = str(value)
                value = value.replace("^", " ")
                value = value.strip()

                elem_item = QTreeWidgetItem([attribute, str(tag), str(value), str(VR), str(VM)])
                self.patient_category.addChild(elem_item)

    def populate_study_data(self):
        for attribute in self.study_data_attributes_to_get:
            if attribute in self.metadata:
                elem = self.metadata.data_element(attribute)
                value, tag, VR, VM = elem.value, elem.tag, elem.VR, elem.VM

                value = str(value)
                if attribute == "StudyDate":
                    value = convert_date(value)
                elif attribute == "StudyTime":
                    value = convert_time(value)
                value = value.replace("^", " ")
                value = value.strip()

                elem_item = QTreeWidgetItem([attribute, str(tag), str(value), str(VR), str(VM)])
                self.study_category.addChild(elem_item)

    def populate_image_data(self):
        for attribute in self.image_data_attributes_to_get:
            if attribute in self.metadata:
                elem = self.metadata.data_element(attribute)
                value, tag, VR, VM = elem.value, elem.tag, elem.VR, elem.VM

                value = str(value)
                value = value.replace("^", " ")
                value = value.strip()

                elem_item = QTreeWidgetItem([attribute, str(tag), str(value), str(VR), str(VM)])
                self.image_category.addChild(elem_item)

    def populate_technical_data(self):
        for attribute in self.technical_data_attributes_to_get:
            if attribute in self.metadata:
                elem = self.metadata.data_element(attribute)
                value, tag, VR, VM = elem.value, elem.tag, elem.VR, elem.VM

                value = str(value)
                value = value.replace("^", " ")
                value = value.strip()

                elem_item = QTreeWidgetItem([attribute, str(tag), str(value), str(VR), str(VM)])
                self.technical_category.addChild(elem_item)

    def populate_pharmaceutics_data(self):
        if "RadiopharmaceuticalInformationSequence" not in self.metadata:
            return

        radiopharmaceutical_information_sequence = self.metadata.data_element("RadiopharmaceuticalInformationSequence")
        sequence_data = radiopharmaceutical_information_sequence[0]  # 0 ze względu że w dokumentacji to jest lista z 1 elementem

        attributes = ["Radiopharmaceutical", "RadionuclideTotalDose"]
        for attribute in attributes:
            if attribute in sequence_data:
                elem = sequence_data.data_element(attribute)
                value, tag, VR, VM = elem.value, elem.tag, elem.VR, elem.VM

                value = str(value)
                value = value.replace("^", " ")
                value = value.strip()

                elem_item = QTreeWidgetItem([attribute, str(tag), str(value), str(VR), str(VM)])
                self.radiopharmaceutics_category.addChild(elem_item)

        if "RadionuclideCodeSequence" in sequence_data:
            code_seq = sequence_data.data_element("RadionuclideCodeSequence")
            code_seq_data = code_seq[0]

            attributes = ["CodeValue", "CodingSchemeDesignator", "CodeMeaning"]
            for attribute in attributes:
                if attribute in code_seq_data:
                    elem = code_seq_data.data_element(attribute)
                    value, tag, VR, VM = elem.value, elem.tag, elem.VR, elem.VM

                    value = str(value)
                    value = value.replace("^", " ")
                    value = value.strip()

                    elem_item = QTreeWidgetItem([attribute, str(tag), str(value), str(VR), str(VM)])
                    self.radiopharmaceutics_category.addChild(elem_item)

    def show_raw_metadata(self):
        if self.metadata is None:
            return
        self.raw_metadata_window.show()

    def update_raw_metadata(self):
        if self.metadata is not None and self.raw_metadata_text_placeholder is not None:
            self.raw_metadata_text_placeholder.setPlainText(str(self.metadata))
