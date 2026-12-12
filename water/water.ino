const int pumpLedPin = 13;

void setup() {
    Serial.begin(9600);

    pinMode(pumpLedPin, OUTPUT);
    digitalWrite(pumpLedPin, LOW);
}

void loop() {
    if (Serial.available() > 0) {
        String command = Serial.readStringUntil('\n');
        command.trim();

        if (command == "PUMP_ON") {
            digitalWrite(pumpLedPin, HIGH);
            Serial.println("PUMP:ON");
        }
        else if (command == "PUMP_OFF") {
            digitalWrite(pumpLedPin, LOW);
            Serial.println("PUMP:OFF");
        }
    }
}