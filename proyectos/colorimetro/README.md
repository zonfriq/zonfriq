![COLORÍMETRO: Lector de color con TCS3200 y pantalla LCD](../../docs/portadas/colorimetro.webp)

# COLORÍMETRO

Un montaje en protoboard que lee muestras de color y muestra el resultado en una pantalla, sin tener que abrir el monitor serie.

## Montaje

- **Sensor TCS3200/TCS230:** toma una lectura por cada filtro de color.
- **Arduino Uno:** mide los pulsos del sensor y convierte cada canal a una escala de 0 a 255.
- **LCD 16×2 por I²C:** muestra los valores RGB en la primera línea y el nombre del color en la segunda.

## Lectura y calibración

Para comparar muestras, se mantiene la misma distancia y la misma iluminación. Las referencias claras y oscuras sirven para ajustar el rango de cada canal. Si la lectura no coincide con ninguna regla de clasificación, la pantalla muestra **NO IDENTIFICADO**.

## Qué se probó

Se comprobó la lectura del sensor y la salida en el LCD. La luz ambiente, el brillo de la muestra y la distancia cambian el resultado; por eso los rangos de esta prueba no sirven como calibración universal.

## Documentación

[Ver la ficha técnica en PDF](documentacion.pdf)

## Sketch de Arduino

[Ver `colorimetro.ino`](colorimetro.ino). Código recuperado del informe original de la práctica.

<!-- Créditos del montaje: Código transcrito de la práctica de color. -->
