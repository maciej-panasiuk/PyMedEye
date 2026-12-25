from PySide6.QtGui import QActionGroup


def setup_menubar(window):
    menubar = window.menuBar()

    file_menu = menubar.addMenu("Load file")
    load_action = file_menu.addAction("Load DICOM file from explorer")
    load_action.triggered.connect(window.load_dicom_file_from_gui)

    window.database_browser_action = file_menu.addAction("Open Database Browser")
    window.database_browser_action.triggered.connect(lambda: window.database_browser.show())

    mode_menu = menubar.addMenu("Choose mode")
    window.slice_view = mode_menu.addAction("Single Slice")
    window.slice_view.setCheckable(True)
    window.slice_view.setChecked(True)

    window.mpr_view = mode_menu.addAction("3D MPR")
    window.mpr_view.setCheckable(True)

    mode_group = QActionGroup(window)
    mode_group.setExclusive(True)
    mode_group.setExclusionPolicy(QActionGroup.ExclusionPolicy.ExclusiveOptional)
    mode_group.addAction(window.slice_view)
    mode_group.addAction(window.mpr_view)

    window.slice_view.triggered.connect(lambda: window.set_view_mode("Single Slice"))
    window.mpr_view.triggered.connect(lambda: window.set_view_mode("3D MPR"))

    display_menu = menubar.addMenu("Display options")

    color_scale_menu = display_menu.addMenu("Color scale")
    for palette in window.image_processor.color_palettes.keys():
        add_palette_action = color_scale_menu.addAction(palette)
        # bez added_palette występuje late binding i zawsze się włącza ostatnia dodana paleta niezależnie od wybranej
        # ta _ musi być bo triggered emituje sygnał razem z boolem checked który nie jest potrzebny więc musi być na 1 argument to przyjęte żeby drugiego użyć
        # a w innych nie potrzebne bo nie są parametry dynamicznie przekazywane
        add_palette_action.triggered.connect(lambda _, added_palette=palette: window.set_colorscale(added_palette))

    scaling_menu = display_menu.addMenu("Scaling mode")
    window.global_scale_action = scaling_menu.addAction("Global")
    window.slice_scale_action = scaling_menu.addAction("Slice")
    window.global_scale_action.setCheckable(True)
    window.slice_scale_action.setCheckable(True)
    window.global_scale_action.triggered.connect(
        lambda: window.set_scaling_mode("global")
    )  # gdy się do metody daje parametry trzeba to robić jako lambde, connect oczekuje "callable" czyli definicji metody a nie jej wywołania, lambda opakowywuje wywołanie metody z parametrem dzięki czemu jest callable, można to ominąć robiac 2 oddzielne funkcje, dla dwóch różnych przypadków jak np. Start Freehand Roi drawing i Start Polygon Roi drawing
    window.slice_scale_action.triggered.connect(lambda: window.set_scaling_mode("slice"))
    window.global_scale_action.setChecked(True)

    transformation_menu = display_menu.addMenu("Transformation mode")
    window.smooth_transformation_action = transformation_menu.addAction("Bilinear Interpolation")
    window.fast_transformation_action = transformation_menu.addAction("Nearest Neighbour Interpolation")
    window.smooth_transformation_action.setCheckable(True)
    window.fast_transformation_action.setCheckable(True)

    window.smooth_transformation_action.triggered.connect(lambda: window.change_transformation_mode("smooth"))
    window.fast_transformation_action.triggered.connect(lambda: window.change_transformation_mode("fast"))
    window.smooth_transformation_action.setChecked(True)

    ROI_menu = menubar.addMenu("ROI")

    window.toggle_freehand_drawing = ROI_menu.addAction("Start freehand ROI drawing")
    window.toggle_freehand_drawing.setCheckable(True)
    window.toggle_freehand_drawing.toggled.connect(window.set_freehand_drawing_mode)

    window.toggle_polygon_drawing = ROI_menu.addAction("Start polygon ROI drawing")
    window.toggle_polygon_drawing.setCheckable(True)
    window.toggle_polygon_drawing.toggled.connect(window.set_polygon_drawing_mode)

    window.drawing_mode_action_group = QActionGroup(window)
    window.drawing_mode_action_group.setExclusive(True)
    window.drawing_mode_action_group.setExclusionPolicy(QActionGroup.ExclusionPolicy.ExclusiveOptional)
    window.drawing_mode_action_group.addAction(window.toggle_freehand_drawing)
    window.drawing_mode_action_group.addAction(window.toggle_polygon_drawing)

    show_ROI_manager_action = ROI_menu.addAction("Show ROI manager")
    show_ROI_manager_action.triggered.connect(window.ROI_manager.show)

    show_metadata = menubar.addAction("Show metadata window")
    show_metadata.triggered.connect(window.metadata_window.show)

    show_console = menubar.addAction("Show console window")
    show_console.triggered.connect(window.console_window.show)

    show_workspace = menubar.addAction("Show workspace window")
    show_workspace.triggered.connect(window.workspace_window.show)
