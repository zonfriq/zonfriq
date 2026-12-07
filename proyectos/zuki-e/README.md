![ZUKI-E: Prototipo de almacenamiento automatizado](banner.svg)

# ZUKI-E

Prototipo de almacenamiento automatizado.

**Estado:** Prototipo de equipo; se probaron componentes, no quedó validado el ciclo completo.

## Qué hicimos

Maqueta de tres niveles con una plataforma elevadora y una paleta para mover cajas. En la prueba se usó un Arduino Uno, motor paso a paso 28BYJ-48 con ULN2003, un servo y dos microinterruptores.

## Cómo funciona

El sketch de banco recorre una secuencia de ocho medios pasos, lee los dos finales de carrera y detiene las salidas cuando se activa cualquiera. También alterna dos posiciones del servo para probar la paleta. No incluye el ciclo de almacenamiento ni la integración final con OLUS Control.

## Conexiones del sketch

| Componente | Pin o interfaz |
| :-- | :-- |
| Final de carrera abajo / arriba | D2 / D6 |
| Servo de prueba | D3 |
| ULN2003 IN1–IN4 | D8–D11 |

## Código

[Ver el sketch de Arduino](firmware/zuki_banco/zuki_banco.ino). Para abrirlo en Arduino IDE, conservá la carpeta `zuki_banco` con su archivo del mismo nombre y seleccioná la placa del montaje. Dependencias: Servo.

## Qué comprobar

Abrí el monitor serie a 9600 baudios y verificá los finales de carrera sin conectar la carga. Este sketch mueve el motor en un solo sentido y no es un controlador de un elevador operativo.

## Créditos

Trabajo en equipo en OLUS Robotics. La publicación corresponde a las pruebas del montaje, no a la versión comercial.
