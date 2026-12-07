// BRUCE: sketch histórico de prueba; consultá el README antes de conectar un mecanismo.
#include <Servo.h>

Servo servoSensor;

// =========================
// PINES
// =========================

// SERVO
const int SERVO_PIN = 3;

// L298N
const int ENA = 5;
const int ENB = 6;

const int IN1 = 7;
const int IN2 = 8;

const int IN3 = 11;
const int IN4 = 12;

// HC-SR04
const int TRIG = 9;
const int ECHO = 10;

// =========================
// CONFIGURACIÓN
// =========================

const int VELOCIDAD_NORMAL = 190;
const int VELOCIDAD_GIRO = 210;
const int VELOCIDAD_LENTA = 90;

const int DISTANCIA_OBSTACULO = 25;

// Ángulos del sensor
const int CENTRO = 90;
const int IZQUIERDA = 155;
const int DERECHA = 25;


// =========================
// SETUP
// =========================

void setup() {

  Serial.begin(9600);

  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);

  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);

  servoSensor.attach(SERVO_PIN);

  servoSensor.write(CENTRO);

  detener();

  delay(1500);

  Serial.println("Robot listo");
}


// =========================
// LOOP PRINCIPAL
// =========================

void loop() {

  servoSensor.write(CENTRO);

  int distancia = medirDistancia();

  Serial.print("Distancia: ");
  Serial.print(distancia);
  Serial.println(" cm");


  // CAMINO LIBRE
  if (distancia > DISTANCIA_OBSTACULO) {

    avanzar();
  }

  // HAY OBSTÁCULO
  else {

    detener();
    delay(300);

    // Retrocede un poco
    retroceder();
    delay(700);

    detener();
    delay(300);


    // =========================
    // MIRAR IZQUIERDA
    // =========================

    servoSensor.write(IZQUIERDA);

    delay(600);

    int distanciaIzquierda = medirDistancia();

    Serial.print("Izquierda: ");
    Serial.print(distanciaIzquierda);
    Serial.println(" cm");


    // =========================
    // MIRAR DERECHA
    // =========================

    servoSensor.write(DERECHA);

    delay(600);

    int distanciaDerecha = medirDistancia();

    Serial.print("Derecha: ");
    Serial.print(distanciaDerecha);
    Serial.println(" cm");


    // Volver al centro
    servoSensor.write(CENTRO);

    delay(400);


    // =========================
    // DECIDIR HACIA DÓNDE GIRAR
    // =========================

    if (distanciaIzquierda > distanciaDerecha) {

      Serial.println("Girando a la IZQUIERDA");

      girarIzquierda();

      delay(1000);
    }

    else {

      Serial.println("Girando a la DERECHA");

      girarDerecha();

      delay(1000);
    }


    detener();

    delay(250);

    avanzar();
  }


  delay(50);
}


// ===================================================
// MEDIR DISTANCIA HC-SR04
// ===================================================

int medirDistancia() {

  long duracion;
  int distancia;

  digitalWrite(TRIG, LOW);

  delayMicroseconds(2);

  digitalWrite(TRIG, HIGH);

  delayMicroseconds(10);

  digitalWrite(TRIG, LOW);


  duracion = pulseIn(ECHO, HIGH, 30000);


  // Si el sensor no recibe eco
  if (duracion == 0) {

    return 400;
  }


  distancia = duracion * 0.0343 / 2;


  // Evita valores extraños
  if (distancia <= 0 || distancia > 400) {

    distancia = 400;
  }


  return distancia;
}


// ===================================================
// AVANZAR
// ===================================================

void avanzar() {

  analogWrite(ENA, VELOCIDAD_NORMAL);
  analogWrite(ENB, VELOCIDAD_NORMAL);


  // MOTOR IZQUIERDO
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);


  // MOTOR DERECHO
  // Está invertido porque está montado al lado contrario
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}


// ===================================================
// RETROCEDER
// ===================================================

void retroceder() {

  analogWrite(ENA, VELOCIDAD_NORMAL);
  analogWrite(ENB, VELOCIDAD_NORMAL);


  // MOTOR IZQUIERDO
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);


  // MOTOR DERECHO
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}


// ===================================================
// GIRAR IZQUIERDA
// ===================================================

void girarIzquierda() {

  // Izquierdo lento
  analogWrite(ENA, VELOCIDAD_LENTA);

  // Derecho rápido
  analogWrite(ENB, VELOCIDAD_GIRO);


  // IZQUIERDO AVANZA LENTO
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);


  // DERECHO AVANZA RÁPIDO
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}


// ===================================================
// GIRAR DERECHA
// ===================================================

void girarDerecha() {

  // Izquierdo rápido
  analogWrite(ENA, VELOCIDAD_GIRO);

  // Derecho lento
  analogWrite(ENB, VELOCIDAD_LENTA);


  // IZQUIERDO AVANZA RÁPIDO
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);


  // DERECHO AVANZA LENTO
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}


// ===================================================
// DETENER
// ===================================================

void detener() {

  analogWrite(ENA, 0);
  analogWrite(ENB, 0);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}
