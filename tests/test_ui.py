from shape_merge.ui import MainWindow


def make_window(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    return window


def capture_errors(window, monkeypatch):
    errors = []
    monkeypatch.setattr(window, "show_error", errors.append)
    return errors


def test_missing_head_file_is_rejected(qtbot, monkeypatch):
    window = make_window(qtbot)
    errors = capture_errors(window, monkeypatch)

    window.body_field.setText("/nonexistent/body.xml")
    window.output_field.setText("/tmp/output.xml")
    window.combine_shapes()

    assert errors == ["Choose a head shape file."]


def test_missing_body_file_is_rejected(qtbot, monkeypatch):
    window = make_window(qtbot)
    errors = capture_errors(window, monkeypatch)

    window.head_field.setText("/nonexistent/head.xml")
    window.output_field.setText("/tmp/output.xml")
    window.combine_shapes()

    assert errors == ["Choose a body shape file."]


def test_same_head_and_body_file_is_rejected(qtbot, monkeypatch, shape_files):
    window = make_window(qtbot)
    errors = capture_errors(window, monkeypatch)
    source = str(shape_files[0])

    window.head_field.setText(source)
    window.body_field.setText(source)
    window.output_field.setText("/tmp/output.xml")
    window.combine_shapes()

    assert errors == ["The head and body files must be different files."]


def test_output_cannot_match_source_file(qtbot, monkeypatch, shape_files):
    window = make_window(qtbot)
    errors = capture_errors(window, monkeypatch)
    head, body = shape_files

    window.head_field.setText(str(head))
    window.body_field.setText(str(body))
    window.output_field.setText(str(head))
    window.combine_shapes()

    assert errors == [
        "The destination must be different from both source files."
    ]


def test_successfully_creates_output(qtbot, monkeypatch, tmp_path, shape_files):
    window = make_window(qtbot)
    head, body = shape_files
    output = tmp_path / "combined.xml"

    monkeypatch.setattr(
        "shape_merge.ui.QMessageBox.information",
        lambda *args, **kwargs: None,
    )

    window.head_field.setText(str(head))
    window.body_field.setText(str(body))
    window.output_field.setText(str(output))
    window.combine_shapes()

    assert output.is_file()
    assert "<linden_genepool" in output.read_text(encoding="utf-8")
    assert "Created:" in window.status.text()


def test_existing_output_can_be_replaced(
    qtbot, monkeypatch, tmp_path, shape_files
):
    window = make_window(qtbot)
    head, body = shape_files
    output = tmp_path / "combined.xml"
    output.write_text("old content", encoding="utf-8")

    monkeypatch.setattr(
        "shape_merge.ui.QMessageBox.question",
        lambda *args, **kwargs: (
            __import__("PySide6").QtWidgets.QMessageBox.StandardButton.Yes
        ),
    )
    monkeypatch.setattr(
        "shape_merge.ui.QMessageBox.information",
        lambda *args, **kwargs: None,
    )

    window.head_field.setText(str(head))
    window.body_field.setText(str(body))
    window.output_field.setText(str(output))
    window.combine_shapes()

    contents = output.read_text(encoding="utf-8")
    assert contents != "old content"
    assert "<linden_genepool" in contents