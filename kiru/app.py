"""Lightweight Russian-language desktop GUI for cutting video into scenes."""
import sys
import threading
from pathlib import Path
from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (QApplication, QCheckBox, QFileDialog, QFormLayout, QHBoxLayout,
                               QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
                               QProgressBar, QSpinBox, QTextEdit, QVBoxLayout, QWidget)
from .scenes import detect_scenes
from .export import export_scenes


class Worker(QObject):
    status = Signal(str)
    progress = Signal(int)
    finished = Signal(str)
    failed = Signal(str)

    def __init__(self, video: Path, folder: Path, threshold: int, nvenc: bool):
        super().__init__()
        self.video, self.folder, self.threshold, self.nvenc = video, folder, threshold, nvenc
        self.cancel_event = threading.Event()

    @Slot()
    def run(self):
        try:
            self.status.emit("Анализ монтажных переходов…")
            scenes = detect_scenes(self.video, threshold=self.threshold)
            if self.cancel_event.is_set():
                self.finished.emit("Отменено до экспорта")
                return
            if not scenes:
                self.finished.emit("Переходы не обнаружены — проверьте порог или видео")
                return
            self.status.emit(f"Обнаружено сцен: {len(scenes)}. Экспорт…")
            paths = export_scenes(self.video, scenes, self.folder, use_nvenc=self.nvenc,
                                 on_progress=lambda done, total: self.progress.emit(int(100 * done / total)),
                                 is_cancelled=self.cancel_event.is_set)
            suffix = " (экспорт остановлен)" if self.cancel_event.is_set() else ""
            self.finished.emit(f"Сохранено файлов: {len(paths)}{suffix}")
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KIRU · Anime Scene Cutter")
        self.resize(760, 510)
        self.setStyleSheet("QWidget {font-size: 13px;} QMainWindow {background: #faf8f5;} QPushButton {padding: 9px; background: #e7d8ca; border: 1px solid #bea58f; border-radius: 6px;} QLineEdit {padding: 6px;}")
        self.thread = None
        self.worker = None
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        heading = QLabel("KIRU   /   нарезка аниме по монтажным переходам")
        heading.setStyleSheet("font-weight:bold;font-size:19px;color:#a7563e")
        layout.addWidget(heading)
        self.video = QLineEdit()
        self.video.setReadOnly(True)
        self.folder = QLineEdit()
        self.folder.setReadOnly(True)
        open_video = QPushButton("Выбрать видео")
        open_video.clicked.connect(self.pick_video)
        open_folder = QPushButton("Папка экспорта")
        open_folder.clicked.connect(self.pick_folder)
        form = QFormLayout()
        form.addRow(open_video, self.video)
        form.addRow(open_folder, self.folder)
        self.threshold = QSpinBox()
        self.threshold.setRange(1, 100)
        self.threshold.setValue(27)
        form.addRow("Чувствительность (меньше = больше сцен):", self.threshold)
        self.nvenc = QCheckBox("Использовать NVIDIA NVENC (H.264)")
        form.addRow("Кодирование:", self.nvenc)
        layout.addLayout(form)
        buttons = QHBoxLayout()
        self.start = QPushButton("Начать анализ и нарезку")
        self.start.clicked.connect(self.start_job)
        self.stop = QPushButton("Остановить после текущей сцены")
        self.stop.clicked.connect(self.cancel_job)
        self.stop.setEnabled(False)
        buttons.addWidget(self.start)
        buttons.addWidget(self.stop)
        layout.addLayout(buttons)
        self.progress = QProgressBar()
        layout.addWidget(self.progress)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)
        layout.addWidget(QLabel("v0.2 alpha · детектор PySceneDetect, без семантического AI"))

    def pick_video(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть видео", "", "Видео (*.mp4 *.mkv *.avi *.mov *.webm);;Все файлы (*)")
        if path:
            self.video.setText(path)
            if not self.folder.text():
                self.folder.setText(str(Path(path).parent / "KIRU_scenes"))

    def pick_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Папка экспорта")
        if path:
            self.folder.setText(path)

    def start_job(self):
        source = Path(self.video.text())
        if not source.is_file() or not self.folder.text():
            QMessageBox.warning(self, "KIRU", "Выберите существующий видеофайл и папку экспорта")
            return
        self.start.setEnabled(False)
        self.stop.setEnabled(True)
        self.progress.setValue(0)
        self.thread = QThread(self)
        self.worker = Worker(source, Path(self.folder.text()), self.threshold.value(), self.nvenc.isChecked())
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.status.connect(self.log.append)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.finished.connect(self.job_finished)
        self.worker.failed.connect(self.job_failed)
        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.thread.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()

    def cancel_job(self):
        if self.worker:
            self.worker.cancel_event.set()
            self.log.append("Запрошена остановка…")

    def job_finished(self, message):
        self.log.append(message)
        self.start.setEnabled(True)
        self.stop.setEnabled(False)

    def job_failed(self, message):
        self.log.append("Ошибка: " + message)
        self.start.setEnabled(True)
        self.stop.setEnabled(False)

    def closeEvent(self, event):
        if self.thread is not None and self.thread.isRunning():
            QMessageBox.information(self, "KIRU", "Дождитесь завершения обработки или остановите экспорт")
            event.ignore()
        else:
            event.accept()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
