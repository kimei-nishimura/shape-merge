from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QGridLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QWidget,
)

from .core import combine


class FileField(QLineEdit):
    file_dropped = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumHeight(60)
        self.setStyleSheet("""
            QLineEdit {
                border: 2px dashed #888;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #3d8bfd;
            }
        """)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            if url.isLocalFile():
                self.setText(url.toLocalFile())
                self.file_dropped.emit(url.toLocalFile())
                break
        event.acceptProposedAction()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Shape Merge")
        self.setMinimumWidth(700)

        self.head_field = FileField()
        self.body_field = FileField()
        self.output_field = FileField()

        self.head_field.setPlaceholderText(
            "Drop the head shape XML here, or type its path"
        )
        self.body_field.setPlaceholderText(
            "Drop the body shape XML here, or type its path"
        )
        self.output_field.setPlaceholderText(
            "Type or choose the destination XML path"
        )

        layout = QGridLayout()
        layout.setVerticalSpacing(12)

        layout.addWidget(QLabel("Head shape:"), 0, 0)
        layout.addWidget(self.head_field, 0, 1)
        layout.addWidget(self._browse_button(self.head_field, save=False), 0, 2)

        layout.addWidget(QLabel("Body shape:"), 1, 0)
        layout.addWidget(self.body_field, 1, 1)
        layout.addWidget(self._browse_button(self.body_field, save=False), 1, 2)

        layout.addWidget(QLabel("Destination:"), 2, 0)
        layout.addWidget(self.output_field, 2, 1)
        layout.addWidget(self._browse_button(self.output_field, save=True), 2, 2)

        self.combine_button = QPushButton("Combine shapes")
        self.combine_button.clicked.connect(self.combine_shapes)
        layout.addWidget(self.combine_button, 3, 1)

        self.status = QLabel("Select a head shape and body shape.")
        layout.addWidget(self.status, 4, 0, 1, 3)

        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.body_field.textChanged.connect(self.suggest_output)

    def _browse_button(self, field, save):
        button = QPushButton("Browse…")
        button.clicked.connect(lambda: self.browse(field, save))
        return button

    def browse(self, field, save):
        if save:
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Choose destination",
                field.text() or "Combined.xml",
                "XML files (*.xml);;All files (*)",
            )
        else:
            filename, _ = QFileDialog.getOpenFileName(
                self,
                "Choose shape XML",
                "",
                "XML files (*.xml);;All files (*)",
            )

        if filename:
            field.setText(filename)

    def suggest_output(self, body_path):
        if body_path and not self.output_field.text():
            path = Path(body_path)
            self.output_field.setText(
                str(path.with_name(f"{path.stem}-combined.xml"))
            )

    def combine_shapes(self):
        head_text = self.head_field.text().strip()
        body_text = self.body_field.text().strip()
        output_text = self.output_field.text().strip()

        if not head_text:
            self.show_error("Choose a head shape file.")
            return

        if not body_text:
            self.show_error("Choose a body shape file.")
            return

        if not output_text:
            self.show_error("Choose or enter a destination file.")
            return

        head = Path(head_text).expanduser()
        body = Path(body_text).expanduser()
        output = Path(output_text).expanduser()

        if not head.is_file():
            self.show_error(f"The head shape file does not exist:\n{head}")
            return

        if not body.is_file():
            self.show_error(f"The body shape file does not exist:\n{body}")
            return

        if head.resolve() == body.resolve():
            self.show_error("The head and body files must be different files.")
            return

        if output.exists() and not output.is_file():
            self.show_error(
                f"The destination exists but is not a regular file:\n{output}"
            )
            return

        if output.resolve() in (head.resolve(), body.resolve()):
            self.show_error(
                "The destination must be different from both source files."
            )
            return

        if output.exists():
            answer = QMessageBox.question(
                self,
                "Replace existing file?",
                f"{output} already exists. Replace it?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

        try:
            combine(head, body, output)
        except ValueError as error:
            self.show_error(str(error))
            return
        except OSError as error:
            self.show_error(f"Could not write the output file:\n{error}")
            return

        self.status.setText(f"Created: {output}")
        QMessageBox.information(self, "Completed", f"Created:\n{output}")

    def show_error(self, message):
        self.status.setText("Error: " + message)
        QMessageBox.critical(self, "Error", message)


def main():
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()