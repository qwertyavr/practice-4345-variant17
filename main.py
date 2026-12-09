import sys
import sqlite3
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QSlider,
                             QTextEdit, QProgressBar, QGroupBox)
from PyQt6.QtCore import Qt, QTimer
from serial_worker import ArduinoConnection


class WaterSystemApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Система контроля уровня воды (Вариант 17)")
        self.resize(500, 650)

        self.conn = sqlite3.connect('water_system.db')
        self.cursor = self.conn.cursor()

        self.pump_state = False
        self.current_volume = 0
        self.max_volume = 1000
        self.is_auto = True  # По умолчанию авторежим включен

        self.arduino = ArduinoConnection(port='COM4')
        self.is_connected = self.arduino.connect()

        self.init_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.process_water)
        self.timer.start(500)

        self.update_ui()
        self.log_event(f"Подключение: {'УСПЕШНО' if self.is_connected else 'ОШИБКА'}")

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        group_status = QGroupBox("Состояние системы")
        status_layout = QVBoxLayout()
        self.label_current = QLabel("Сейчас в бассейне: 0 л")
        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.label_pump = QLabel("Насос: ВЫКЛЮЧЕН")
        status_layout.addWidget(self.label_current)
        status_layout.addWidget(self.progress)
        status_layout.addWidget(self.label_pump)
        group_status.setLayout(status_layout)

        group_control = QGroupBox("Настройки")
        control_layout = QHBoxLayout()
        lbl_max = QLabel("Максимальный объем (л):")
        self.slider_max = QSlider(Qt.Orientation.Horizontal)
        self.slider_max.setRange(100, 5000)
        self.slider_max.setValue(self.max_volume)
        self.slider_max.valueChanged.connect(self.change_max_volume)
        self.label_max_val = QLabel(f"{self.max_volume} л")
        control_layout.addWidget(lbl_max)
        control_layout.addWidget(self.slider_max)
        control_layout.addWidget(self.label_max_val)
        group_control.setLayout(control_layout)

        buttons_layout = QHBoxLayout()
        self.btn_on = QPushButton("Включить насос")
        self.btn_on.setObjectName("btnOn")
        self.btn_on.clicked.connect(self.manual_pump_on)
        self.btn_off = QPushButton("Выключить насос")
        self.btn_off.setObjectName("btnOff")
        self.btn_off.clicked.connect(self.manual_pump_off)
        buttons_layout.addWidget(self.btn_on)
        buttons_layout.addWidget(self.btn_off)

        group_log = QGroupBox("Журнал событий")
        log_layout = QVBoxLayout()
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        group_log.setLayout(log_layout)

        main_layout.addWidget(group_status)
        main_layout.addWidget(group_control)
        main_layout.addLayout(buttons_layout)
        main_layout.addWidget(group_log)

        self.setStyleSheet("""
            QMainWindow { background-color: #f4f6f9; }
            QLabel { font-family: Arial; font-size: 14px; color: #2c3e50; }
            QGroupBox { border: 1px solid #ccc; border-radius: 6px; margin-top: 20px; padding-top: 10px; background-color: #ffffff; font-weight: bold; }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 5px; left: 10px; color: #2c3e50; }
            QPushButton { border-radius: 8px; font-size: 14px; font-weight: bold; padding: 10px; color: white; }
            #btnOn { background-color: #2ecc71; border: 2px solid #27ae60; }
            #btnOff { background-color: #e74c3c; border: 2px solid #c0392b; }
            QProgressBar { border: 2px solid #bdc3c7; border-radius: 5px; text-align: center; background-color: white; height: 25px; }
            QProgressBar::chunk { background-color: #3498db; border-radius: 3px; }
            QTextEdit { background-color: #fcfcfc; border: 1px solid #ddd; border-radius: 4px; }
        """)

    def process_water(self):
        if not self.is_connected:
            return

        # Получаем сырое значение (от 0 до 100) от serial_worker.py
        percent = self.arduino.read_data()

        if percent is not None:
            # Наш датчик: сухой = 0%, мокрый = 100%
            # Наливаем литры (100% датчика = max_volume литров)
            self.current_volume = (percent / 100.0) * self.max_volume

            # Логика автоматики (работает только если is_auto == True)
            if self.is_auto:
                # Если сухо (меньше 30%), включаем насос
                if percent < 30 and not self.pump_state:
                    self.set_pump(True, "АВТО: Уровень низкий. Насос ВКЛЮЧЕН.")
                # Если мокро (больше 80%), выключаем насос
                elif percent > 80 and self.pump_state:
                    self.set_pump(False, "АВТО: Бак полон. Насос ВЫКЛЮЧЕН.")

            self.update_ui()

    def change_max_volume(self, value):
        self.max_volume = value
        self.label_max_val.setText(f"{value} л")
        self.update_ui()

    def update_ui(self):
        # Обновляем полоску и текст в зависимости от текущего объема
        percent = int((self.current_volume / self.max_volume) * 100) if self.max_volume > 0 else 0
        self.progress.setValue(percent)
        self.label_current.setText(f"Сейчас в бассейне: {int(self.current_volume)} л из {self.max_volume} л")

    def manual_pump_on(self):
        self.is_auto = False # Отключаем автоматику
        self.set_pump(True, "РУЧНОЙ РЕЖИМ: Насос ВКЛЮЧЕН.")

    def manual_pump_off(self):
        self.is_auto = False # Отключаем автоматику
        self.set_pump(False, "РУЧНОЙ РЕЖИМ: Насос ВЫКЛЮЧЕН.")

    def set_pump(self, state, message):
        self.pump_state = state
        if state:
            self.label_pump.setText("Насос: ВКЛЮЧЕН")
            self.label_pump.setStyleSheet("color: #2ecc71; font-size: 18px; font-weight: bold;")
            if self.is_connected: self.arduino.send_command("PUMP_ON")
        else:
            self.label_pump.setText("Насос: ВЫКЛЮЧЕН")
            self.label_pump.setStyleSheet("color: #e74c3c; font-size: 18px; font-weight: bold;")
            if self.is_connected: self.arduino.send_command("PUMP_OFF")

        self.log_event(message)

    def log_event(self, text):
        self.log_text.append(text)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = WaterSystemApp()
    window.show()
    sys.exit(app.exec())