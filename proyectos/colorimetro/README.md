![COLORÍMETRO: Clasificador de color con TCS3200](banner.webp)

# COLORÍMETRO

[Documentación técnica (PDF)](documentacion.pdf)

Clasificador de color con TCS3200.

**Estado:** Montaje de electrónica probado en protoboard. Los umbrales son de calibración para ese entorno.

## Qué hicimos

Arduino Uno, sensor TCS3200/TCS230 y LCD 16×2 por I²C. Cambia el filtro del sensor, mide la duración de los pulsos y muestra los tres canales y el nombre de un color.

## Cómo funciona

El sketch selecciona rojo, verde y azul con S2/S3. Convierte los pulsos a valores de 0 a 255 y usa condiciones para reconocer blanco, negro, amarillo, rojo, verde y azul. La salida no es una medición de color calibrada para cualquier iluminación.

## Conexiones del sketch

| Componente | Pin o interfaz |
| :-- | :-- |
| TCS3200 S0–S3 | D4–D7 |
| TCS3200 OUT | D8 |
| LCD I²C en Arduino Uno | SDA A4, SCL A5; dirección 0x27 |

## Código

[Ver el sketch de Arduino](firmware/colorimetro/colorimetro.ino). Para abrirlo en Arduino IDE, conservá la carpeta `colorimetro` con su archivo del mismo nombre y seleccioná la placa del montaje. Dependencias: Wire y LiquidCrystal_I2C.

## Qué comprobar

Medí muestras bajo la misma luz y distancia. Compará los valores del monitor serie a 9600 baudios y ajustá los rangos para tu sensor. Si el bus LCD usa otra dirección, cambiala en el constructor.

<!-- Créditos del montaje: Código transcrito de la práctica de color. -->
