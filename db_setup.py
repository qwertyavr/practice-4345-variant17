import sqlite3
import random

conn = sqlite3.connect('water_system.db')
cursor = conn.cursor()

cursor.execute('DROP TABLE IF EXISTS measurements')

cursor.execute('''CREATE TABLE measurements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    volume REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')

for _ in range(20):
    random_volume = random.uniform(0.0, 5000.0)
    cursor.execute("INSERT INTO measurements (volume) VALUES (?)", (round(random_volume, 2),))

conn.commit()
conn.close()
print("База данных создана и заполнена 20 случайными значениями!")