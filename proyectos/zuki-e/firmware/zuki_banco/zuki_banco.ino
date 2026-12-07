// ZUKI-E: sketch histórico de prueba; consultá el README antes de conectar un mecanismo.
#include <Servo.h>

Servo servoPaleta;

// =========================
// PINES
// =========================

const int SERVO_PIN = 3;

const int LIMITE_ABAJO = 2;
const int LIMITE_ARRIBA = 6;

const int IN1 = 8;
const int IN2 = 9;
const int IN3 = 10;
const int IN4 = 11;

// =========================
// SECUENCIA STEPPER
// =========================

int secuencia[8][4] = {
  {1,0,0,0},
  {1,1,0,0},
  {0,1,0,0},
  {0,1,1,0},
  {0,0,1,0},
  {0,0,1,1},
  {0,0,0,1},
  {1,0,0,1}
};

int pasoActual = 0;

// =========================
// FUNCIONES
// =========================

void moverUnPaso() {

  digitalWrite(IN1, secuencia[pasoActual][0]);
  digitalWrite(IN2, secuencia[pasoActual][1]);
  digitalWrite(IN3, secuencia[pasoActual][2]);
  digitalWrite(IN4, secuencia[pasoActual][3]);

  pasoActual++;

  if (pasoActual >= 8) {
    pasoActual = 0;
  }

  delay(2);
}

void apagarMotor() {

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

// =========================
// SETUP
// =========================

void setup() {

  Serial.begin(9600);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  pinMode(LIMITE_ABAJO, INPUT_PULLUP);
  pinMode(LIMITE_ARRIBA, INPUT_PULLUP);

  servoPaleta.attach(SERVO_PIN);

  servoPaleta.write(90);

  delay(1000);

  Serial.println("Sistema iniciado");
}

// =========================
// LOOP
// =========================

void loop() {

  bool abajo = digitalRead(LIMITE_ABAJO);
  bool arriba = digitalRead(LIMITE_ARRIBA);

  // Si toca cualquiera de los dos límites
  if (abajo == LOW || arriba == LOW) {

    apagarMotor();

    if (abajo == LOW) {
      Serial.println("LIMITE INFERIOR ACTIVADO");
    }

    if (arriba == LOW) {
      Serial.println("LIMITE SUPERIOR ACTIVADO");
    }

    delay(100);

    return;
  }

  // Motor gira SOLO hacia un lado
  moverUnPaso();

  // Servo de prueba
  static unsigned long tiempoAnterior = 0;
  static bool posicion = false;

  if (millis() - tiempoAnterior >= 3000) {

    tiempoAnterior = millis();

    if (posicion == false) {
      servoPaleta.write(20);
      posicion = true;
    }
    else {
      servoPaleta.write(160);
      posicion = false;
    }
  }
}
