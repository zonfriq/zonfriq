![BRUCE: robot que detecta obstáculos](banner.webp)

# BRUCE

[Documentación técnica (PDF)](documentacion.pdf)

Robot que detecta obstáculos.

**Estado:** Prototipo físico colaborativo; se probó el movimiento de motores, no una marcha autónoma estable.

## Qué hicimos

Tiene seis patas y forma de pollo de Minecraft. Utiliza dos motores de corriente continua, un puente H L298N, un sensor ultrasónico HC-SR04 y un servo que gira el sensor.

## Cómo funciona

El código mide al frente. Si encuentra un obstáculo, intenta retroceder, compara las distancias de izquierda y derecha y escoge el giro. El sketch es una versión de desarrollo: el sentido de los motores no resuelve por sí solo la sincronización de las bielas.

## Conexiones del sketch

| Componente | Pin o interfaz |
| :-- | :-- |
| Servo / TRIG / ECHO | D3 / D9 / D10 |
| L298N ENA / ENB | D5 / D6 |
| L298N IN1 / IN2 / IN3 / IN4 | D7 / D8 / D11 / D12 |

## Código

[Ver el sketch de Arduino](firmware/bruce_prueba/bruce_prueba.ino). Para abrirlo en Arduino IDE, conservá la carpeta `bruce_prueba` con su archivo del mismo nombre y seleccioná la placa del montaje. Dependencias: Servo.

## Qué comprobar

Probá la lectura de distancia con el robot sin contacto con el suelo. En esta versión, si no llega eco, el programa devuelve 400 cm; no usar ese valor como garantía de camino libre.

<!-- Créditos del montaje: Montaje en equipo. El firmware publicado es el que se compartió durante las pruebas, no la versión final. -->
