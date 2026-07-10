import pandas as pd
from PyQt5.QtCore import Qt, pyqtSlot
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from analysis import VideoAnalysisThread


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Análisis de Permanencia - UTEZ")
        self.setGeometry(100, 100, 900, 700)
        self.setStyleSheet("background-color: #f7f7f7;")
        self.csv_output_path = "reporte_final.csv"
        self.analysis_thread = None

        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignTop)

        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setVisible(False)
        main_layout.addWidget(self.logo_label)

        self.video_label = QLabel()
        self.video_label.setFixedSize(1000, 600)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.camara_icon = QPixmap("camara.png").scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.video_label.setPixmap(self.camara_icon)
        self.video_label.setStyleSheet("background-color: #f1f1f1; border-radius: 10px;")
        main_layout.addWidget(self.video_label)

        top_buttons = QHBoxLayout()

        self.load_button = QPushButton("Cargar video")
        self.load_button.clicked.connect(self.cargar_video)

        self.live_button = QPushButton("Análisis en vivo")
        self.live_button.clicked.connect(self.analisis_en_vivo)

        for btn in [self.load_button, self.live_button]:
            btn.setFixedWidth(150)
            btn.setFixedHeight(35)
            btn.setStyleSheet(
                """
                QPushButton {
                    background-color: #00b9ff;
                    color: white;
                    border-radius: 5px;
                    font-weight: bold;
                }
            """
            )
            top_buttons.addWidget(btn)

        main_layout.addLayout(top_buttons)

        bottom_buttons = QHBoxLayout()

        self.stop_button = QPushButton("Detener análisis")
        self.stop_button.clicked.connect(self.detener_analisis)
        self.stop_button.setEnabled(False)
        self.stop_button.setFixedWidth(150)
        self.stop_button.setFixedHeight(35)
        self.stop_button.setStyleSheet(
            """
    QPushButton {
        background-color: #e57373;
        color: white;
        border-radius: 5px;
        font-weight: bold;
    }
    QPushButton:disabled {
        background-color: #d3d3d3;
        color: #777;
    }
"""
        )

        bottom_buttons.addWidget(self.stop_button)
        self.download_button = QPushButton("Descargar Excel")
        self.download_button.setEnabled(False)
        self.download_button.clicked.connect(self.descargar_excel)
        self.download_button.setFixedWidth(150)
        self.download_button.setFixedHeight(35)
        self.download_button.setStyleSheet(
            """
    QPushButton {
        background-color: #81c784;
        color: white;
        border-radius: 5px;
        font-weight: bold;
    }
    QPushButton:disabled {
        background-color: #d3d3d3;
        color: #777;
    }
"""
        )

        bottom_buttons.addWidget(self.download_button)

        main_layout.addLayout(bottom_buttons)

        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setStyleSheet("color: green; font-size: 14px; margin-top: 10px;")
        main_layout.addWidget(self.message_label)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def cargar_video(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Seleccionar video", "", "Videos (*.mp4 *.avi)")
        if file_name:
            self.run_analysis(file_name)

    def analisis_en_vivo(self):
        self.run_analysis(0)

    def run_analysis(self, path):
        if self.analysis_thread and self.analysis_thread.isRunning():
            self.analysis_thread.stop()

        self.logo_label.setPixmap(QPixmap("camara.png").scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.logo_label.setVisible(True)

        self.analysis_thread = VideoAnalysisThread(video_path=path, csv_path=self.csv_output_path)
        self.analysis_thread.frame_updated.connect(self.actualizar_frame)
        self.analysis_thread.analysis_done.connect(self.terminar_analisis)
        self.analysis_thread.start()
        self.download_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.message_label.setText("Análisis en ejecución...")

    @pyqtSlot(QImage)
    def actualizar_frame(self, image):
        if self.video_label.pixmap() is not None and self.video_label.pixmap().cacheKey() == self.camara_icon.cacheKey():
            self.video_label.clear()
        self.video_label.setPixmap(QPixmap.fromImage(image))

    def detener_analisis(self):
        if self.analysis_thread:
            self.analysis_thread.stop()
            self.stop_button.setEnabled(False)
            self.download_button.setEnabled(True)
            self.message_label.setText("Análisis detenido. Puede descargar el archivo Excel.")

    def terminar_analisis(self, path):
        self.stop_button.setEnabled(False)
        self.download_button.setEnabled(True)
        self.message_label.setText("Análisis completado. Puede descargar el archivo Excel.")

    def descargar_excel(self):
        try:
            df = pd.read_csv(self.csv_output_path)
            save_path, _ = QFileDialog.getSaveFileName(
                self, "Guardar archivo", "reporte.xlsx", "Archivos Excel (*.xlsx)"
            )
            if save_path:
                df.to_excel(save_path, index=False)
                self.message_label.setText("Archivo Excel guardado correctamente.")
        except Exception as e:
            self.message_label.setText(f"Error al guardar: {str(e)}")

    def closeEvent(self, event):
        if self.analysis_thread and self.analysis_thread.isRunning():
            self.analysis_thread.stop()
        super().closeEvent(event)