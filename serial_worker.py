import serial
import time


class ArduinoConnection:
    def __init__(self, port='COM3', baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.ser = None

    def connect(self):
        try:
            self.ser = serial.Serial(
                self.port,
                self.baudrate,
                timeout=1
            )
            time.sleep(2)
            return True

        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False

    def send_command(self, command):
        if self.ser and self.ser.is_open:
            self.ser.write((command + '\n').encode('utf-8'))
            self.ser.flush()
            print(f"Отправлена команда Arduino: {command}")
        else:
            print("Ошибка: Arduino не подключена!")

    def read_data(self):
        if self.ser and self.ser.is_open and self.ser.in_waiting > 0:
            try:
                line = self.ser.readline().decode(
                    'utf-8',
                    errors='ignore'
                ).strip()

                if line.startswith("RAW:"):
                    raw_value = int(line.split(":")[1])
                    print(f"Пришло с Arduino: {raw_value}")

                    min_val = 0
                    max_val = 700

                    percent = int(
                        ((raw_value - min_val) /
                         (max_val - min_val)) * 100
                    )

                    percent = max(0, min(100, percent))

                    print(f"Уровень воды: {percent}%")
                    return percent

            except (ValueError, IndexError) as e:
                print(f"Ошибка обработки данных: {e}")

        return None

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()