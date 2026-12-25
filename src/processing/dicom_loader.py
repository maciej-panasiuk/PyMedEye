import io

import numpy as np
import pydicom
import SimpleITK as sitk


class DICOMLoader:
    def __init__(self):
        self.filepath = None
        self.dataset = None
        self.pixel_data = None
        self.metadata = None
        self.pixel_spacing = None
        self.pixel_spacing_3d = None

    def get_pixel_spacing(self):
        try:
            pixel_spacing = self.dataset.PixelSpacing
            pixel_spacing_row, pixel_spacing_column = pixel_spacing[0], pixel_spacing[1]
            return (pixel_spacing_row, pixel_spacing_column)
        except Exception:
            print("No pixel spacing data in dicom, using default values (0.0,0.0)")
            return (0.0, 0.0)

    def load_dicom(self, filepath):
        self.filepath = filepath
        self.dataset = pydicom.dcmread(self.filepath)
        self.pixel_data = np.array(self.dataset.pixel_array)
        self.metadata = pydicom.dcmread(self.filepath, stop_before_pixels=True)
        self.pixel_spacing = self.get_pixel_spacing()

    def load_dicom_from_binary(self, binary_data):
        conversion_from_binary = io.BytesIO(binary_data)
        self.dataset = pydicom.dcmread(conversion_from_binary)
        self.pixel_data = np.array(self.dataset.pixel_array)

        conversion_from_binary_for_metadata = io.BytesIO(binary_data)
        self.metadata = pydicom.dcmread(conversion_from_binary_for_metadata, stop_before_pixels=True)
        self.pixel_spacing = self.get_pixel_spacing()

    def load_dcm_series(self, dirpath):
        self.filepath = dirpath

        reader = sitk.ImageSeriesReader()
        dicom_names = reader.GetGDCMSeriesFileNames(dirpath)
        reader.SetFileNames(dicom_names)
        reader.LoadPrivateTagsOn()

        image = reader.Execute()

        pixel_data = sitk.GetArrayFromImage(image)
        self.pixel_data = pixel_data

        first_file = dicom_names[0]
        self.dataset = pydicom.dcmread(first_file)
        self.metadata = pydicom.dcmread(first_file, stop_before_pixels=True)

        spacing = image.GetSpacing()
        print(spacing)

        self.pixel_spacing = (spacing[0], spacing[1])
        self.pixel_spacing_3d = spacing

        pixel_data = np.squeeze(pixel_data)
        if pixel_data.ndim == 4:
            pixel_data = pixel_data[0, :, :, :]

        return pixel_data

    def get_pixel_data(self):
        return self.pixel_data

    def get_metadata(self):
        return self.metadata
