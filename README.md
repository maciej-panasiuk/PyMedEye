# PyMedEye

Desktop application for medical image visualization, DICOM dataset inspection, archival indexing, and quantitative Region of Interest (ROI) analysis tailored for nuclear medicine workflows.

The project originated as an engineering thesis in Biomedical Engineering (Biomedical Informatics specialization), focusing on desktop GUI architecture, relational medical data indexing, and pixel data processing with PySide6 and NumPy, with planned Rust extensions for performance-critical routines.

## Screenshots

| Main View & ROI Tool          | ROI Manager & Statistics             |
| :---------------------------- | :----------------------------------- |
| ![Viewer](docs/main_view.png) | ![ROI Manager](docs/roi_manager.png) |

## Features

- **Flexible DICOM Loading:**
  - Load individual `.dcm` files via file dialog or **drag & drop**.
  - Load entire DICOM series from a dropped folder into a 3D volume stack (`SimpleITK`).
  - Retrieve and open archived DICOM datasets indexed in the SQL database via stored file paths.
- **DICOM Display Engine:**
  - Rendered via Qt's Graphics View Framework (`QGraphicsScene` / `QGraphicsView`) with automatic aspect-ratio scaling (`fitInView`).
  - Real-time **windowing** (contrast/brightness) via a vertical dual-handle range slider (`superqt`).
  - Switchable **scaling modes** (`Global` across the entire 3D volume vs. per-`Slice`).
  - Switchable **interpolation modes** (Bilinear vs. Nearest Neighbor).
  - Multiple **color palettes** (`gray`, `viridis`, `plasma`, `magma`, `inferno`, `cividis`, and easily extensible via Matplotlib colormaps).
  - Multi-view architecture (`QStackedWidget`) supporting Single Slice view and a prepared 2×2 3D MPR layout (`axial`, `coronal`, `sagittal`, `oblique`).
- **Quantitative ROI Analysis:**
  - Interactive **freehand** and **polygon** drawing directly on the image scene.
  - Dedicated **ROI Manager** window to inspect, rename, toggle visibility, or remove individual/all ROIs.
  - Automatic binary mask generation and live statistics recalculation when moving ROIs or switching slices: total count, physical area (cm², calibrated using DICOM `PixelSpacing`), pixels covered, and intensity metrics (min, max, mean).
- **DICOM Metadata Inspector:**
  - Structured tree view presenting patient, study, image, radiopharmaceutical, and technical tags according to the DICOM standard.
  - Built-in **Raw Metadata** dialog displaying the full raw header dump.
- **Relational Database Indexing & Browser:**
  - Local directory scanner extracting DICOM headers into a normalized SQL schema (`Patients -> Studies -> Series -> Instances`, plus `StudyFolders` and `ImportedDirectories`) via `pyodbc`.
  - Built-in **Database Browser** with linked, sortable tables to browse archived studies, re-scan imported directories, and open selected files straight into the viewer.
- **Built-in Runtime Debugging Tools:**
  - Embedded **Python Console** with live access to core application objects (`dicom_viewer`, `dicom_loader`, `image_processor`, `graphics_scene`, `roi_manager`, `database_browser`, `metadata_window`, `workspace_window`) and a built-in Help dialog.
  - **Workspace Inspector** window for inspecting active object attributes and method signatures in memory.

## Project Structure

```text
PyMedEye/
├── main.py                         # Application entry point
├── pyproject.toml                  # Project metadata & dependencies
├── uv.lock                         # Locked dependency tree
├── .env.example                    # Template for database credentials
└── src/
    ├── config.py                   # Application & environment configuration
    ├── processing/
    │   ├── dicom_loader.py         # Single file, binary, and 3D series DICOM loading
    │   ├── image_processor.py      # Windowing, scaling modes, and colormap mapping
    │   └── palettes_loading.py     # Colormap definitions (Matplotlib / custom JSON)
    ├── gui/
    │   ├── dicom_viewer.py         # Main window, menus, layout & signal orchestration
    │   ├── custom_q_scene.py       # Interactive QGraphicsScene & ROI drawing logic
    │   ├── custom_q_view.py        # QGraphicsView with drag & drop support
    │   ├── roi_classes.py          # ROI data models & mask/statistics computation
    │   ├── roi_manager_window.py   # ROI table, renaming, visibility & deletion controls
    │   ├── database_browser.py     # SQL archive browser GUI
    │   ├── metadata_window.py      # DICOM tag tree & raw metadata inspector
    │   ├── console_window.py       # Embedded runtime Python console
    │   ├── workspace_window.py     # In-memory object inspector
    │   └── stack/
    │       ├── single_slice_widget.py
    │       └── mpr_widget.py
    └── database/
        ├── create_db.py            # Schema creation script
        ├── drop_db.py              # Schema teardown script
        ├── fill_db.py              # Dataset ingestion script
        └── functions.py            # SQL query & archival indexing helpers
```

## Tech Stack

- **GUI:** PySide6 (Qt 6), superqt
- **Imaging & Math:** pydicom, SimpleITK, NumPy, Matplotlib
- **Database:** pyodbc (PostgreSQL compatible), python-dotenv
- **Package Manager:** uv

## Getting Started

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) installed
- (Optional) PostgreSQL database if using the database browser and archival features
- Local, anonymized DICOM files for testing and visualization

### Setup & Run

1. Clone the repository:
   ```bash
   git clone https://github.com/maciej-panasiuk/PyMedEye.git
   cd PyMedEye
   ```

2. Synchronize environment and dependencies with `uv`:
   ```bash
   uv sync
   ```

3. (Optional) Configure database credentials:
   ```bash
   cp .env.example .env
   # Edit .env with your local credentials
   ```

4. Run the application:
   ```bash
   uv run main.py
   ```

## Development Status & Roadmap

- [x] Single-slice DICOM viewer with drag & drop, windowing, scaling modes, and colormaps
- [x] Vector ROI polygon and freehand tools with real-time statistics & ROI Manager
- [x] DICOM metadata tree & raw metadata inspector (including radiopharmaceutical tags)
- [x] SQL database ingestion pipeline & browser
- [x] Embedded Python console and workspace object inspector
- [ ] Multi-Planar Reconstruction (MPR) orthogonal views
- [ ] Implementing high-performance image processing and DSP filtering routines in Rust (`PyO3` + `rayon`)

## License

Copyright (C) 2026 Maciej Panasiuk

This project is licensed under the GNU General Public License v3.0 (GPLv3) — see the [LICENSE](LICENSE) file for details.

## Disclaimer

For educational, research, and portfolio purposes only. This software is not a certified medical device and is not intended for clinical diagnosis or patient care.