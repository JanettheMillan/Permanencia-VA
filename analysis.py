import csv
import time

import cv2
from deep_sort_realtime.deepsort_tracker import DeepSort
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QImage
from ultralytics import YOLO


class VideoAnalysisThread(QThread):
    frame_updated = pyqtSignal(QImage)
    analysis_done = pyqtSignal(str)

    def __init__(self, video_path, csv_path):
        super().__init__()
        self.video_path = video_path
        self.csv_path = csv_path
        self._is_running = True
        self.entry_times = {}
        self.last_seen = {}
        self.seen_ids = set()
        self.custom_id_map = {}
        self.custom_id_counter = 1

    def run(self):
        CONF_THRESHOLD = 0.5
        MIN_HEIGHT = 50
        CLASS_PERSON = 0
        MAX_MISSED_DURATION = 5
        MODEL_PATH = "yolov8n.pt"

        cap = cv2.VideoCapture(self.video_path)
        model = YOLO(MODEL_PATH)
        tracker = DeepSort(max_age=30, n_init=5)

        with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Hora de Entrada", "Hora de Salida", "Duración (segundos)"])

        while self._is_running:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            current_time = time.time()
            results = model(frame)[0]
            detections = []

            for box in results.boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                if cls == CLASS_PERSON and conf >= CONF_THRESHOLD:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    height = y2 - y1
                    if height >= MIN_HEIGHT:
                        detections.append(([x1, y1, x2 - x1, y2 - y1], conf, 'person'))

            tracks = tracker.update_tracks(detections, frame=frame)
            current_ids = set()

            for track in tracks:
                if not track.is_confirmed():
                    continue

                track_id = track.track_id

                if track_id not in self.custom_id_map:
                    self.custom_id_map[track_id] = self.custom_id_counter
                    self.custom_id_counter += 1
                my_id = self.custom_id_map[track_id]

                current_ids.add(track_id)
                self.seen_ids.add(track_id)

                if track_id not in self.entry_times:
                    self.entry_times[track_id] = current_time
                self.last_seen[track_id] = current_time

                l, t, r, b = map(int, track.to_ltrb())
                duracion = int(current_time - self.entry_times[track_id])
                mins, secs = divmod(duracion, 60)
                cv2.rectangle(frame, (l, t), (r, b), (0, 255, 0), 2)
                cv2.putText(frame, f"ID: {my_id}", (l, t - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                cv2.putText(frame, f"{mins:02}:{secs:02}", (l, t - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

            for track_id in list(self.entry_times.keys()):
                if track_id not in current_ids:
                    tiempo_fuera = current_time - self.last_seen.get(track_id, current_time)
                    if tiempo_fuera >= MAX_MISSED_DURATION:
                        duracion_total = int(self.last_seen[track_id] - self.entry_times[track_id])
                        my_id = self.custom_id_map.get(track_id, track_id)
                        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
                            writer = csv.writer(f)
                            writer.writerow([
                                my_id,
                                time.strftime('%H:%M:%S', time.localtime(self.entry_times[track_id])),
                                time.strftime('%H:%M:%S', time.localtime(self.last_seen[track_id])),
                                duracion_total,
                            ])
                        del self.entry_times[track_id]
                        del self.last_seen[track_id]

            rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
            scaled_img = qt_image.scaled(1000, 600, Qt.KeepAspectRatio)
            self.frame_updated.emit(scaled_img)

        cap.release()
        self.guardar_sesiones_restantes()
        self.analysis_done.emit(self.csv_path)

    def guardar_sesiones_restantes(self):
        current_time = time.time()
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            for track_id in self.entry_times:
                my_id = self.custom_id_map.get(track_id, track_id)
                tiempo_total = int(current_time - self.entry_times[track_id])
                writer.writerow([
                    my_id,
                    time.strftime('%H:%M:%S', time.localtime(self.entry_times[track_id])),
                    time.strftime('%H:%M:%S', time.localtime(current_time)),
                    tiempo_total,
                ])

    def stop(self):
        self._is_running = False
        self.wait()