const int levelSensorPin = A0; 
const int pumpLedPin = 13;     

const int threshold = 500;  

void setup() {
  Serial.begin(9600);          
  pinMode(pumpLedPin, OUTPUT); 
  digitalWrite(pumpLedPin, LOW);
  Serial.println("Система запущена. Автономный режим.");
}

void loop() {
  int sensorValue = analogRead(levelSensorPin);
  

  Serial.print("Значение датчика: ");
  Serial.println(sensorValue);

  if (sensorValue < threshold) {
    digitalWrite(pumpLedPin, HIGH);
    Serial.println("-> СУХО! Насос ВКЛЮЧЕН.");
  } 
  else {
    digitalWrite(pumpLedPin, LOW);
    Serial.println("-> ВОДА ЕСТЬ. Насос ВЫКЛЮЧЕН.");
  }
  
  delay(1000); 
}
