/*
  Experiment: Embedded Test Automation using PySerial
  Board: ESP32 DevKit / ESP32-WROOM

  Serial commands (115200 baud):
    PING      -> PONG
    LED ON    -> LED:ON
    LED OFF   -> LED:OFF
    READ ADC  -> ADC:<integer>
*/

const int LED_PIN = 2;       // Verify built-in LED pin for your ESP32 board
const int ADC_PIN = 34;      // Optional analog input; GPIO34 is input-only
String commandBuffer = "";

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  analogReadResolution(12);  // ESP32 ADC result: normally 0–4095

  Serial.begin(115200);
  delay(1000);
  Serial.println("READY");
}

void processCommand(String command) {
  command.trim();
  command.toUpperCase();

  if (command == "PING") {
    Serial.println("PONG");
  } else if (command == "LED ON") {
    digitalWrite(LED_PIN, HIGH);
    Serial.println("LED:ON");
  } else if (command == "LED OFF") {
    digitalWrite(LED_PIN, LOW);
    Serial.println("LED:OFF");
  } else if (command == "READ ADC") {
    int value = analogRead(ADC_PIN);
    Serial.print("ADC:");
    Serial.println(value);
  } else {
    Serial.println("ERROR:UNKNOWN_COMMAND");
  }
}

void loop() {
  while (Serial.available() > 0) {
    char incoming = (char)Serial.read();

    if (incoming == '\n') {
      processCommand(commandBuffer);
      commandBuffer = "";
    } else if (incoming != '\r') {
      commandBuffer += incoming;
      if (commandBuffer.length() > 80) {
        commandBuffer = "";
        Serial.println("ERROR:COMMAND_TOO_LONG");
      }
    }
  }
}
