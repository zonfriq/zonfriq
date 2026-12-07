// MEOWCORE: sketch histórico de prueba; consultá el README antes de conectar un mecanismo.
#include <RTClib.h>
#include <Adafruit_SH1106.h>
#include <Servo.h>

#define OLED_RESET 4
#define SERVO_PIN 8
#define BOTON_PIN 7

Adafruit_SH1106 display(OLED_RESET);
RTC_DS3231 RTC;
Servo servo;

const unsigned long intervalo = 30000;
unsigned long ultimoServicio = 0;

const int STOP = 1500;

const int ABRIR = 1200;
const int CERRAR = 1800;

// CALIBRACIÓN
const int TIEMPO_ABRIR = 450;
const int TIEMPO_CERRAR = 458;

void detenerServo() {
  servo.writeMicroseconds(STOP);
  delay(150);
  servo.detach();
}

void abrirDispensador() {
  servo.attach(SERVO_PIN);

  servo.writeMicroseconds(ABRIR);
  delay(TIEMPO_ABRIR);

  detenerServo();
}

void cerrarDispensador() {
  servo.attach(SERVO_PIN);

  servo.writeMicroseconds(CERRAR);
  delay(TIEMPO_CERRAR);

  detenerServo();
}

void servirComida() {
  display.clearDisplay();
  display.setRotation(0);
  display.setTextColor(WHITE);
  display.setTextSize(2);

  display.setCursor(10, 10);
  display.println("SIRVIENDO");

  display.setCursor(25, 35);
  display.println("COMIDA");

  display.display();

  // ABRIR
  abrirDispensador();

  // Tiempo para que caiga la comida
  delay(1300);

  // CERRAR
  cerrarDispensador();

  delay(300);
}

void setup() {
  Serial.begin(9600);

  RTC.begin();

  display.begin(SH1106_SWITCHCAPVCC, 0x3C);

  pinMode(BOTON_PIN, INPUT);

  servo.attach(SERVO_PIN);

  servo.writeMicroseconds(STOP);
  delay(500);

  servo.detach();

  ultimoServicio = millis();
}

void loop() {
  DateTime now = RTC.now();

  if ((millis() - ultimoServicio >= intervalo) ||
      digitalRead(BOTON_PIN) == HIGH) {

    ultimoServicio = millis();

    servirComida();

    while (digitalRead(BOTON_PIN) == HIGH) {
      delay(10);
    }
  }

  else {

    display.clearDisplay();
    display.setRotation(0);
    display.setTextColor(WHITE);

    display.setCursor(25, 0);
    display.setTextSize(1);
    display.println("HORA ACTUAL:");

    display.setCursor(20, 15);
    display.setTextSize(2);

    if (now.hour() < 10) {
      display.print("0");
    }

    display.print(now.hour());
    display.print(":");

    if (now.minute() < 10) {
      display.print("0");
    }

    display.print(now.minute());
    display.print(":");

    if (now.second() < 10) {
      display.print("0");
    }

    display.print(now.second());

    display.setCursor(10, 45);
    display.setTextSize(1);
    display.println("PRUEBA: CADA 30 SEG.");

    display.display();
  }
}
