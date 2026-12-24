import os
import time

import pydicom
import pyodbc

from src.config import conn_str


def get_connection():
    return pyodbc.connect(conn_str, autocommit=True)


def drop_tables():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS Patients CASCADE")
    cursor.execute("DROP TABLE IF EXISTS Studies CASCADE")
    cursor.execute("DROP TABLE IF EXISTS Series CASCADE")
    cursor.execute("DROP TABLE IF EXISTS Instances CASCADE")
    cursor.execute("DROP TABLE IF EXISTS StudyFolders CASCADE")
    cursor.execute("DROP TABLE IF EXISTS ImportedDirectories CASCADE")
    print("Tables dropped")


def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
                   CREATE TABLE Patients
                   (
                       patient_id           SERIAL PRIMARY KEY,
                       patient_uid          VARCHAR(64) UNIQUE NOT NULL,
                       patient_name         VARCHAR(64),
                       patient_birth_date   VARCHAR(16),
                       patient_sex          VARCHAR(16),
                       issuer_of_patient_id VARCHAR(64),
                       type_of_patient_id   VARCHAR(64),
                       patient_birth_time   VARCHAR(16),
                       other_patient_name   VARCHAR(128),
                       other_id_sequence    VARCHAR(128),
                       patient_comments     VARCHAR(255)
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE Studies
                   (
                       study_id                          SERIAL PRIMARY KEY,
                       study_instance_uid                VARCHAR(128) UNIQUE NOT NULL,
                       patient_id                        INTEGER             NOT NULL REFERENCES Patients (patient_id),
                       study_date                        VARCHAR(8),
                       study_time                        VARCHAR(16),
                       study_description                 VARCHAR(255),
                       referring_physician               VARCHAR(64),
                       study_id_local                    VARCHAR(64),
                       admitting_diagnoses_description   VARCHAR(255),
                       admitting_diagnoses_code_sequence VARCHAR(255),
                       patient_age                       VARCHAR(8),
                       patient_size                      VARCHAR(32),
                       patient_weight                    VARCHAR(32),
                       patient_state                     VARCHAR(64)
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE StudyFolders
                   (
                       folder_id   SERIAL PRIMARY KEY,
                       study_id    INTEGER      NOT NULL REFERENCES Studies (study_id),
                       folder_path VARCHAR(512) NOT NULL
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE Series
                   (
                       series_id                        SERIAL PRIMARY KEY,
                       series_instance_uid              VARCHAR(128) UNIQUE NOT NULL,
                       study_id                         INTEGER             NOT NULL REFERENCES Studies (study_id),
                       modality                         VARCHAR(16),
                       series_number                    INTEGER,
                       series_description               VARCHAR(255),
                       body_part_examined               VARCHAR(64),
                       series_date                      VARCHAR(8),
                       series_time                      VARCHAR(16),
                       performing_physician_name        VARCHAR(128),
                       series_description_code_sequence VARCHAR(255),
                       operators_name                   VARCHAR(128),
                       anatomical_orientation_type      VARCHAR(64)
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE Instances
                   (
                       instance_id                SERIAL PRIMARY KEY,
                       sop_instance_uid           VARCHAR(128) UNIQUE NOT NULL,
                       series_id                  INTEGER             NOT NULL REFERENCES Series (series_id),
                       folder_id                  INTEGER REFERENCES StudyFolders (folder_id),
                       file_name                  VARCHAR(255),
                       image_type                 VARCHAR(128),
                       patient_orientation        VARCHAR(64),
                       image_laterality           VARCHAR(16),
                       photometric_interpretation VARCHAR(64),
                       rows                       INTEGER,
                       columns                    INTEGER,
                       bits_stored                INTEGER,
                       bits_allocated             INTEGER,
                       pixel_spacing              VARCHAR(64),
                       number_of_frames           INTEGER,
                       number_of_energy_windows   INTEGER,
                       number_of_detectors        INTEGER,
                       number_of_phases           INTEGER,
                       number_of_rotations        INTEGER,
                       number_of_slices           INTEGER,
                       counts_accumulated         VARCHAR(64),
                       count_rate                 VARCHAR(64),
                       manufacturer               VARCHAR(128),
                       institution_name           VARCHAR(128),
                       institution_address        VARCHAR(255),
                       station_name               VARCHAR(128),
                       model_name                 VARCHAR(128)
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE ImportedDirectories
                   (
                       DirectoryPath TEXT
                   )
                   """)

    conn.close()
    print("Database schema created successfully")


def add_folder_to_db(folder_path):
    if not folder_path:
        print("No folder path")
        return

    start = time.time()
    conn = get_connection()
    cursor = conn.cursor()

    for path, folders, files in os.walk(folder_path):
        for filename in files:
            if not filename.lower().endswith(".dcm"):
                continue

            filepath = os.path.join(path, filename)
            try:
                d = pydicom.dcmread(filepath, stop_before_pixels=True)

                patient_name = str(
                    d.get("PatientName", "") or ""
                )  # DICOMY z NMS mają wpisane w niektóre pola None, odczyt metodą get, spowodowałby wpisanie do bazy "None" -> zamiast tego or wpisze "" (ale i tak aktualnie nie są wpisywane do bazy więc to nadwymiarowe bezpieczeństwo)
                patient_uid = str(d.get("PatientID", "") or "")
                sex = str(d.get("PatientSex", "") or "")
                age = str(d.get("PatientAge", "") or "")
                birth_date = str(d.get("PatientBirthDate", "") or "")
                issuer_of_patient_id = str(d.get("IssuerOfPatientID", "") or "")
                type_of_patient_id = str(d.get("TypeOfPatientID", "") or "")
                patient_birth_time = str(d.get("PatientBirthTime", "") or "")
                other_patient_name = str(d.get("OtherPatientNames", "") or "")
                other_id_sequence = str(d.get("OtherPatientIDsSequence", "") or "")
                patient_comments = str(d.get("PatientComments", "") or "")

                study_instance_uid = str(d.get("StudyInstanceUID", "") or "")
                study_date = str(d.get("StudyDate", "") or "")
                study_time = str(d.get("StudyTime", "") or "")
                study_description = str(d.get("StudyDescription", "") or "")
                referring_physician = str(d.get("ReferringPhysicianName", "") or "")
                study_id_local = str(d.get("StudyID", "") or "")
                admitting_diagnoses_description = str(d.get("AdmittingDiagnosesDescription", "") or "")
                admitting_diagnoses_code_sequence = str(d.get("AdmittingDiagnosesCodeSequence", "") or "")
                patient_size = str(d.get("PatientSize", "") or "")
                patient_weight = str(d.get("PatientWeight", "") or "")
                patient_state = str(d.get("PatientState", "") or "")

                series_instance_uid = str(d.get("SeriesInstanceUID", "") or "")
                series_number = int(d.get("SeriesNumber", 0) or 0)
                series_description = str(d.get("SeriesDescription", "") or "")
                modality = str(d.get("Modality", "") or "")
                body_part_examined = str(d.get("BodyPartExamined", "") or "")
                series_date = str(d.get("SeriesDate", "") or "")
                series_time = str(d.get("SeriesTime", "") or "")
                performing_physician_name = str(d.get("PerformingPhysicianName", "") or "")
                series_description_code_sequence = str(d.get("SeriesDescriptionCodeSequence", "") or "")
                operators_name = str(d.get("OperatorsName", "") or "")
                anatomical_orientation_type = str(d.get("AnatomicalOrientationType", "") or "")

                sop_instance_uid = str(d.get("SOPInstanceUID", "") or "")
                image_type = str(d.get("ImageType", "") or "")
                patient_orientation = str(d.get("PatientOrientation", "") or "")
                image_laterality = str(d.get("ImageLaterality", "") or "")
                photometric_interpretation = str(d.get("PhotometricInterpretation", "") or "")
                rows = int(d.get("Rows", 0) or 0)
                columns = int(d.get("Columns", 0) or 0)
                bits_stored = int(d.get("BitsStored", 0) or 0)
                bits_allocated = int(d.get("BitsAllocated", 0) or 0)
                pixel_spacing = str(d.get("PixelSpacing", "") or "")
                number_of_frames = int(d.get("NumberOfFrames", 1) or 1)
                number_of_energy_windows = int(d.get("NumberOfEnergyWindows", 0) or 0)
                number_of_detectors = int(d.get("NumberOfDetectors", 0) or 0)
                number_of_phases = int(d.get("NumberOfPhases", 0) or 0)
                number_of_rotations = int(d.get("NumberOfRotations", 0) or 0)
                number_of_slices = int(d.get("NumberOfSlices", 0) or 0)
                counts_accumulated = str(d.get("CountsAccumulated", "") or "")
                count_rate = str(d.get("CountRate", "") or "")
                manufacturer = str(d.get("Manufacturer", "") or "")
                institution_name = str(d.get("InstitutionName", "") or "")
                institution_address = str(d.get("InstitutionAddress", "") or "")
                station_name = str(d.get("StationName", "") or "")
                model_name = str(d.get("ManufacturerModelName", "") or "")

                cursor.execute("SELECT patient_id FROM Patients WHERE patient_uid = ?", (patient_uid,))
                patient_result = cursor.fetchone()
                if not patient_result:
                    cursor.execute(
                        """
                                   INSERT INTO Patients (patient_uid, patient_name, patient_birth_date, patient_sex,
                                                         issuer_of_patient_id, type_of_patient_id, patient_birth_time,
                                                         other_patient_name,
                                                         other_id_sequence, patient_comments)
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                   """,
                        (
                            patient_uid,
                            patient_name,
                            birth_date,
                            sex,
                            issuer_of_patient_id,
                            type_of_patient_id,
                            patient_birth_time,
                            other_patient_name,
                            other_id_sequence,
                            patient_comments,
                        ),
                    )
                    cursor.execute("SELECT patient_id FROM Patients WHERE patient_uid = ?", (patient_uid,))
                    patient_result = cursor.fetchone()
                patient_id = patient_result[0]

                cursor.execute("SELECT study_id FROM Studies WHERE study_instance_uid = ?", (study_instance_uid,))
                study_result = cursor.fetchone()
                if not study_result:
                    cursor.execute(
                        """
                                   INSERT INTO Studies (study_instance_uid, patient_id, study_date, study_time,
                                                        study_description,
                                                        referring_physician, study_id_local,
                                                        admitting_diagnoses_description,
                                                        admitting_diagnoses_code_sequence, patient_age, patient_size,
                                                        patient_weight, patient_state)
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                   """,
                        (
                            study_instance_uid,
                            patient_id,
                            study_date,
                            study_time,
                            study_description,
                            referring_physician,
                            study_id_local,
                            admitting_diagnoses_description,
                            admitting_diagnoses_code_sequence,
                            age,
                            patient_size,
                            patient_weight,
                            patient_state,
                        ),
                    )
                    cursor.execute("SELECT study_id FROM Studies WHERE study_instance_uid = ?", (study_instance_uid,))
                    study_result = cursor.fetchone()
                study_id = study_result[0]

                cursor.execute("SELECT folder_id FROM StudyFolders WHERE study_id = ? AND folder_path = ?", (study_id, path))
                folder_result = cursor.fetchone()
                if not folder_result:
                    cursor.execute("INSERT INTO StudyFolders (study_id, folder_path) VALUES (?, ?)", (study_id, path))
                    cursor.execute("SELECT folder_id FROM StudyFolders WHERE study_id = ? AND folder_path = ?", (study_id, path))
                    folder_result = cursor.fetchone()
                folder_id = folder_result[0]

                cursor.execute("SELECT series_id FROM Series WHERE series_instance_uid = ?", (series_instance_uid,))
                series_result = cursor.fetchone()
                if not series_result:
                    cursor.execute(
                        """
                                   INSERT INTO Series (series_instance_uid, study_id, modality, series_number,
                                                       series_description,
                                                       body_part_examined, series_date, series_time,
                                                       performing_physician_name,
                                                       series_description_code_sequence, operators_name,
                                                       anatomical_orientation_type)
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                   """,
                        (
                            series_instance_uid,
                            study_id,
                            modality,
                            series_number,
                            series_description,
                            body_part_examined,
                            series_date,
                            series_time,
                            performing_physician_name,
                            series_description_code_sequence,
                            operators_name,
                            anatomical_orientation_type,
                        ),
                    )
                    cursor.execute("SELECT series_id FROM Series WHERE series_instance_uid = ?", (series_instance_uid,))
                    series_result = cursor.fetchone()
                series_id = series_result[0]

                cursor.execute("SELECT instance_id FROM Instances WHERE sop_instance_uid = ?", (sop_instance_uid,))
                if not cursor.fetchone():
                    cursor.execute(
                        """
                                   INSERT INTO Instances (sop_instance_uid, series_id, folder_id, file_name, image_type,
                                                          patient_orientation,
                                                          image_laterality, photometric_interpretation, rows, columns,
                                                          bits_stored, bits_allocated, pixel_spacing,
                                                          number_of_frames, number_of_energy_windows,
                                                          number_of_detectors, number_of_phases, number_of_rotations,
                                                          number_of_slices, counts_accumulated, count_rate,
                                                          manufacturer, institution_name, institution_address,
                                                          station_name, model_name)
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                   """,
                        (
                            sop_instance_uid,
                            series_id,
                            folder_id,
                            filename,
                            image_type,
                            patient_orientation,
                            image_laterality,
                            photometric_interpretation,
                            rows,
                            columns,
                            bits_stored,
                            bits_allocated,
                            pixel_spacing,
                            number_of_frames,
                            number_of_energy_windows,
                            number_of_detectors,
                            number_of_phases,
                            number_of_rotations,
                            number_of_slices,
                            counts_accumulated,
                            count_rate,
                            manufacturer,
                            institution_name,
                            institution_address,
                            station_name,
                            model_name,
                        ),
                    )

            except Exception as e:
                print(f"Error in file {filename} in path {filepath}: {e}")

    end = time.time()
    print(f"Import finished in {end - start} seconds")

    cursor.execute("SELECT 1 FROM ImportedDirectories WHERE DirectoryPath = ?", (folder_path,))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO ImportedDirectories (DirectoryPath) VALUES (?)", (folder_path,))

    conn.close()
    print("Folder imported successfully")


def get_all_patients():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Patients")
    data = cursor.fetchall()
    conn.close()
    return data


def get_studies_by_patientID(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Studies WHERE patient_id = ?", (patient_id,))
    data = cursor.fetchall()
    conn.close()
    return data


def get_series_by_studyID(study_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Series WHERE study_id = ?", (study_id,))
    data = cursor.fetchall()
    conn.close()
    return data


def get_instances_by_seriesID(series_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Instances WHERE series_id = ?", (series_id,))
    data = cursor.fetchall()
    conn.close()
    return data


def get_patients_for_gui():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT patient_id, patient_name, patient_uid, patient_birth_date, patient_sex FROM Patients")
    data = cursor.fetchall()
    conn.close()
    return data


def get_studies_by_patientID_for_gui(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT study_instance_uid, study_date, study_time, study_description, patient_age, patient_weight FROM Studies WHERE patient_id = ?",
        (patient_id,),
    )
    data = cursor.fetchall()
    conn.close()
    return data


def get_series_by_studyUID_for_gui(study_instance_uid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT series_instance_uid,modality,series_number,series_description,series_date,series_time,body_part_examined FROM Series WHERE study_id = (SELECT study_id FROM Studies WHERE study_instance_uid = ?) ORDER BY series_number",
        (study_instance_uid,),
    )
    data = cursor.fetchall()
    conn.close()
    return data


def get_filepath_by_sopInstanceUID(sop_instance_uid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT sf.folder_path, inst.file_name
        FROM Instances inst
        LEFT JOIN StudyFolders sf ON inst.folder_id = sf.folder_id
        WHERE inst.sop_instance_uid = ?
        """,
        (sop_instance_uid,),
    )
    data = cursor.fetchone()
    conn.close()

    folder, filename = data[0], data[1]
    return os.path.join(folder, filename)


def get_instances_by_seriesUID_for_gui(series_instance_uid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT sop_instance_uid, file_name, rows, columns, number_of_frames, photometric_interpretation FROM Instances WHERE series_id = (SELECT series_id FROM Series WHERE series_instance_uid = ?)",
        (series_instance_uid,),
    )
    data = cursor.fetchall()
    conn.close()
    return data


def get_imported_directories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ImportedDirectories")
    data = cursor.fetchall()
    conn.close()
    return data
