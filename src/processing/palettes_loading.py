import json
import os

import matplotlib.pyplot as plt
import numpy as np

from src.config import available_cmaps


def get_cmap_vals(name: str) -> list:
    cmp = plt.get_cmap(name)
    gradient = np.linspace(0, 1, 256)
    rgb = cmp(gradient)[:, 0:3]
    scaled_rgb = (rgb * 255).round().astype(np.uint8)
    return scaled_rgb


def load_palettes(mode: str):
    if mode == "own":
        color_palettes = {}
        color_palettes_path = os.path.join(os.path.dirname(__file__), "color_palettes")

        for filename in os.listdir(color_palettes_path):
            filepath = os.path.join(color_palettes_path, filename)
            if filename.endswith(".txt"):
                with open(filepath, "r") as file:
                    data = json.load(file)
                    color_palettes[data["name"]] = np.array(data["RGB"], dtype=np.uint8)

    elif mode == "matplotlib":
        cmaps = available_cmaps
        color_palettes = {}

        for cmap in cmaps:
            color_palettes[cmap] = np.array(get_cmap_vals(cmap))

    return color_palettes
