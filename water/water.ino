const int levelSensorPin = A0; 
const int pumpLedPin = 13;     

void setup() {
  Serial.begin(9600);          
  pinMode(pumpLedPin, OUTPUT); 
  digitalWrite(pumpLedPin, LOW);
}

void loop() {
  int sensorValue = analogRead(levelSensorPin);
  
  Serial.print("RAW:");
  Serial.println(sensorValue);
  
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim(); 
    
    if (command == "PUMP_ON") {
      digitalWrite(pumpLedPin, HIGH);
    } 
    else if (command == "PUMP_OFF") {
      digitalWrite(pumpLedPin, LOW);
    }
  }
  delay(500); 
}