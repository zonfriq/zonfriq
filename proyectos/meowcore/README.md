![MEOWCORE: Dispensador de alimento para mascotas](banner.webp)

# MEOWCORE

[Documentación técnica (PDF)](documentacion.pdf)

Dispensador de alimento para mascotas.

**Estado:** Prototipo físico colaborativo. El sketch archivado es una prueba de 30 segundos, no de uso sin supervisión.

## Qué hicimos

Dispensador con carcasa inspirada en el horno de Minecraft. Usa un Arduino, un servomotor de rotación continua para la compuerta, pantalla OLED SH1106, reloj DS3231 y botón para servir manualmente.

## Cómo funciona

El DS3231 muestra la hora. El intervalo de la prueba se mide con millis(); al vencer, o al presionar el botón, se abre la compuerta, se espera y se cierra. Los pulsos del servo se calibraron para ese montaje. Esta versión no mide el peso ni confirma que cayó alimento.

## Conexiones del sketch

| Componente | Pin o interfaz |
| :-- | :-- |
| Servo / botón / reset OLED | D8 / D7 / D4 |
| RTC DS3231 y OLED SH1106 | I²C compartido |
| Dirección OLED del sketch | 0x3C |

## Código

[Ver el sketch de Arduino](firmware/meowcore_prueba/meowcore_prueba.ino). Para abrirlo en Arduino IDE, conservá la carpeta `meowcore_prueba` con su archivo del mismo nombre y seleccioná la placa del montaje. Dependencias: Servo, RTClib y una versión de Adafruit_SH1106 compatible con la API del sketch.

## Qué comprobar

Probá el ciclo en vacío y verificá el cierre. El botón está configurado como INPUT activo en HIGH, así que necesita el montaje que le proporcione un nivel estable. El intervalo es de demostración, no un horario de alimentación real.

<!-- Créditos del montaje: Montaje en equipo. El [dispensador de SalvaTronic12](https://github.com/SalvaTronic12/Dispensador-de-comida-automatica-) se consultó como referencia. Aquí se incluye el sketch de prueba adaptado para el servo continuo, no el archivo del tutorial. -->
