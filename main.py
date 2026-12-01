import sys
import sqlite3
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow

import avroraA

class WaterSystemApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = avroraA.Ui_MainWindow()
        self.ui.setupUi(self)

        self.init_db()
        self.pump_state = False
        self.current_volume = 0

        self.ui.btnPumpOn.clicked.connect(self.manual_pump_on)
        self.ui.btnPumpOff.clicked.connect(self.manual_pump_off)

        self.ui.spinMaxLevel.valueChanged.connect(self.update_ui)

        #self.timer = QTimer()
       # self.timer.timeout.connect(self.water_flow)

        self.update_ui()

    def init_db(self):
    #    self.conn = sqlite3.connect('water_system.db')
       # self.cursor = self.conn.cursor()
      #  self.cursor.execute('''CREATE TABLE IF NOT EXISTS events
              #                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
               #                 time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          #                      event TEXT)''')
       # self.conn.commit()
        self.log_event("Система запущена. База данных подключена.")

    def log_event(self, text):
        self.ui.logText.append(text)
        #self.cursor.execute("INSERT INTO events (event) VALUES (?)", (text,))
       # self.conn.commit()

    def water_flow(self):
        if self.pump_state:
            max_vol = self.ui.spinMaxLevel.value()
            step = max_vol * 0.05
            self.current_volume += step
            if self.current_volume >= max_vol:
                self.current_volume = max_vol
                self.set_pump(False, "АВТО: Бак полон. Насос ВЫКЛЮЧЕН (защита от переполнения).")

            self.update_ui()

    def update_ui(self):
        max_vol = self.ui.spinMaxLevel.value()
        percent = int((self.current_volume / max_vol) * 100) if max_vol > 0 else 0

        self.ui.progressLevel.setValue(percent)
        self.ui.labelCurrentLevel.setText(f"Сейчас в бассейне: {int(self.current_volume)} л из {max_vol} л")

    def manual_pump_on(self):
        if not self.pump_state:
            self.set_pump(True, "РУЧНОЙ РЕЖИМ: Насос ВКЛЮЧЕН. Идет набор воды...")

    def manual_pump_off(self):
        if self.pump_state:
            self.set_pump(False, "РУЧНОЙ РЕЖИМ: Насос ВЫКЛЮЧЕН.")

    def set_pump(self, state, message):
        self.pump_state = state
        if state:
            self.ui.labelPump.setText("Насос: ВКЛЮЧЕН")
            self.ui.labelPump.setStyleSheet("color: green; font-size: 16px; font-weight: bold;")
           # self.timer.start(500)
        else:
            self.ui.labelPump.setText("Насос: ВЫКЛЮЧЕН")
            self.ui.labelPump.setStyleSheet("color: red; font-size: 16px; font-weight: bold;")
           # self.timer.stop()

        self.log_event(message)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = WaterSystemApp()
    window.show()
    sys.exit(app.exec_())