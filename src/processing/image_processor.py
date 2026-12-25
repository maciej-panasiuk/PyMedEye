import numpy as np

from src.processing.palettes_loading import load_palettes


class ImageProcessor:
    def __init__(self):
        self.pixel_data = None
        self.colored_slice_data = {}
        self.color_palettes = load_palettes("matplotlib")
        self.window_min = None
        self.window_max = None
        self.scaling_mode = "global"

    def load_pixel_data(self, pixel_data):
        self.pixel_data = np.array(pixel_data)
        self.colored_slice_data.clear()
        self.window_min = np.min(self.pixel_data)
        self.window_max = np.max(self.pixel_data)

    def set_window_values(self, window_min, window_max):
        self.window_min = window_min
        self.window_max = window_max
        self.colored_slice_data.clear()

    def get_pixel_data(self):
        return self.pixel_data

    def get_slice(self, index):
        if len(self.pixel_data.shape) == 3:
            return self.pixel_data[index, :, :]
        else:
            return self.pixel_data

    def color_slice_2d(self, slice_data, color_palette):
        if self.scaling_mode == "global":
            window_min = self.window_min
            window_max = self.window_max
        elif self.scaling_mode == "slice":
            window_min = np.min(slice_data)
            window_max = np.max(slice_data)

        normalized_slice_data01 = np.interp(slice_data, (window_min, window_max), (0, 1))
        normalized_slice_data0255 = np.round(normalized_slice_data01 * 255).astype(np.uint8)

        palette = self.color_palettes[color_palette]
        return palette[normalized_slice_data0255]

    def get_colored_slice(self, index, color_palette):
        cache_key = (index, color_palette, self.scaling_mode)
        if cache_key in self.colored_slice_data:
            return self.colored_slice_data[cache_key]

        slice_data = self.get_slice(index)
        colored_slice = self.color_slice_2d(slice_data, color_palette)
        self.colored_slice_data[cache_key] = colored_slice

        return colored_slice

    def get_colorscale_values(self, color_palette):
        image_min = np.min(self.pixel_data)
        image_max = np.max(self.pixel_data)

        scale = np.linspace(image_max, image_min, 256)

        scale_interpolated = np.interp(scale, [self.window_min, self.window_max], [0, 255]).astype(np.uint8)

        palette = self.color_palettes[color_palette]
        colored_scale = palette[scale_interpolated]
        return colored_scale

    def set_scaling_mode(self, scaling_mode):
        self.scaling_mode = scaling_mode
        self.colored_slice_data.clear()

    def get_scaling_mode(self):
        return self.scaling_mode
