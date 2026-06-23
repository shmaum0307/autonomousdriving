/*
  SKKU AI autonomous driving controller firmware.

  Serial protocol at 9600 baud:
    PING
    STOP
    D <left_speed> <right_speed> <steer_target> <duration_ms>
    CAL <steer_left_adc> <steer_center_adc> <steer_right_adc>

  Speeds are -255..255. Steer target is -100..100.
  If no command arrives before COMMAND_TIMEOUT_MS, every motor stops.
*/

const long SERIAL_BAUD = 9600;

// Change these pins to match the team's final pin map.
const int LEFT_IN1 = 3;
const int LEFT_IN2 = 4;
const int RIGHT_IN1 = 5;
const int RIGHT_IN2 = 6;
const int STEER_IN1 = 9;
const int STEER_IN2 = 10;
const int STEER_POT_PIN = A5;

const bool ENABLE_STEER_POT = true;
const bool REVERSE_STEER_MOTOR = false;

const unsigned long COMMAND_TIMEOUT_MS = 350;
const int STEER_DEADBAND_ADC = 18;
const int STEER_MIN_PWM = 48;
const int STEER_MAX_PWM = 140;

int steerLeftAdc = 260;
int steerCenterAdc = 512;
int steerRightAdc = 760;

int targetLeft = 0;
int targetRight = 0;
int targetSteer = 0;
unsigned long commandUntilMs = 0;
unsigned long lastCommandMs = 0;

String inputLine = "";

int clampInt(int value, int low, int high) {
  if (value < low) return low;
  if (value > high) return high;
  return value;
}

void writeMotor(int in1, int in2, int speed) {
  speed = clampInt(speed, -255, 255);
  if (speed > 0) {
    analogWrite(in1, speed);
    analogWrite(in2, 0);
  } else if (speed < 0) {
    analogWrite(in1, 0);
    analogWrite(in2, -speed);
  } else {
    analogWrite(in1, 0);
    analogWrite(in2, 0);
  }
}

void stopAll() {
  targetLeft = 0;
  targetRight = 0;
  targetSteer = 0;
  writeMotor(LEFT_IN1, LEFT_IN2, 0);
  writeMotor(RIGHT_IN1, RIGHT_IN2, 0);
  writeMotor(STEER_IN1, STEER_IN2, 0);
}

int steerTargetToAdc(int steer) {
  steer = clampInt(steer, -100, 100);
  if (steer < 0) {
    return map(steer, -100, 0, steerLeftAdc, steerCenterAdc);
  }
  return map(steer, 0, 100, steerCenterAdc, steerRightAdc);
}

void updateSteering() {
  if (!ENABLE_STEER_POT) {
    int pwm = map(abs(targetSteer), 0, 100, 0, STEER_MAX_PWM);
    int speed = targetSteer >= 0 ? pwm : -pwm;
    if (REVERSE_STEER_MOTOR) speed = -speed;
    writeMotor(STEER_IN1, STEER_IN2, speed);
    return;
  }

  int current = analogRead(STEER_POT_PIN);
  int target = steerTargetToAdc(targetSteer);
  int error = target - current;
  if (abs(error) <= STEER_DEADBAND_ADC) {
    writeMotor(STEER_IN1, STEER_IN2, 0);
    return;
  }

  int pwm = map(clampInt(abs(error), 0, 512), 0, 512, STEER_MIN_PWM, STEER_MAX_PWM);
  int speed = error > 0 ? pwm : -pwm;
  if (REVERSE_STEER_MOTOR) speed = -speed;
  writeMotor(STEER_IN1, STEER_IN2, speed);
}

void applyTargets() {
  writeMotor(LEFT_IN1, LEFT_IN2, targetLeft);
  writeMotor(RIGHT_IN1, RIGHT_IN2, targetRight);
  updateSteering();
}

void sendStatus(const char* prefix) {
  Serial.print(prefix);
  Serial.print(" left=");
  Serial.print(targetLeft);
  Serial.print(" right=");
  Serial.print(targetRight);
  Serial.print(" steer=");
  Serial.print(targetSteer);
  Serial.print(" pot=");
  Serial.println(analogRead(STEER_POT_PIN));
}

void parseCommand(String line) {
  line.trim();
  line.replace(',', ' ');
  line.toUpperCase();

  if (line.length() == 0) return;

  if (line == "PING") {
    Serial.println("PONG");
    return;
  }

  if (line == "STOP") {
    stopAll();
    commandUntilMs = 0;
    lastCommandMs = millis();
    sendStatus("OK STOP");
    return;
  }

  if (line.startsWith("CAL ")) {
    int first = line.indexOf(' ');
    int second = line.indexOf(' ', first + 1);
    int third = line.indexOf(' ', second + 1);
    if (first > 0 && second > first && third > second) {
      steerLeftAdc = clampInt(line.substring(first + 1, second).toInt(), 0, 1023);
      steerCenterAdc = clampInt(line.substring(second + 1, third).toInt(), 0, 1023);
      steerRightAdc = clampInt(line.substring(third + 1).toInt(), 0, 1023);
      sendStatus("OK CAL");
    } else {
      Serial.println("ERR CAL");
    }
    return;
  }

  if (line.startsWith("D ")) {
    int p1 = line.indexOf(' ');
    int p2 = line.indexOf(' ', p1 + 1);
    int p3 = line.indexOf(' ', p2 + 1);
    int p4 = line.indexOf(' ', p3 + 1);
    if (p1 < 0 || p2 < 0 || p3 < 0 || p4 < 0) {
      Serial.println("ERR D");
      return;
    }

    targetLeft = clampInt(line.substring(p1 + 1, p2).toInt(), -255, 255);
    targetRight = clampInt(line.substring(p2 + 1, p3).toInt(), -255, 255);
    targetSteer = clampInt(line.substring(p3 + 1, p4).toInt(), -100, 100);
    int durationMs = clampInt(line.substring(p4 + 1).toInt(), 20, 2000);
    unsigned long now = millis();
    commandUntilMs = now + durationMs;
    lastCommandMs = now;
    applyTargets();
    sendStatus("OK D");
    return;
  }

  Serial.println("ERR UNKNOWN");
}

void setup() {
  pinMode(LEFT_IN1, OUTPUT);
  pinMode(LEFT_IN2, OUTPUT);
  pinMode(RIGHT_IN1, OUTPUT);
  pinMode(RIGHT_IN2, OUTPUT);
  pinMode(STEER_IN1, OUTPUT);
  pinMode(STEER_IN2, OUTPUT);
  pinMode(STEER_POT_PIN, INPUT);

  stopAll();
  Serial.begin(SERIAL_BAUD);
  inputLine.reserve(80);
  Serial.println("READY AUTODRIVE");
}

void loop() {
  while (Serial.available() > 0) {
    char ch = (char)Serial.read();
    if (ch == '\n' || ch == '\r') {
      if (inputLine.length() > 0) {
        parseCommand(inputLine);
        inputLine = "";
      }
    } else if (inputLine.length() < 79) {
      inputLine += ch;
    }
  }

  unsigned long now = millis();
  bool expiredDuration = commandUntilMs > 0 && now > commandUntilMs;
  bool expiredSafety = lastCommandMs > 0 && now - lastCommandMs > COMMAND_TIMEOUT_MS;
  if (expiredDuration || expiredSafety) {
    stopAll();
    commandUntilMs = 0;
  } else {
    applyTargets();
  }
}
