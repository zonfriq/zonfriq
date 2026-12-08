![BRUCE: Robot que detecta obstáculos](../../docs/portadas/bruce.webp)

# BRUCE

Un robot con forma de pollo de Minecraft, montado sobre **tres ruedas y dos patas**. Lo diseñamos para detectar obstáculos y elegir hacia dónde girar.

## Montaje

- **Arduino Uno:** coordina el sensor y los motores.
- **HC-SR04 y servo SG90:** el sensor mide distancias y el servo lo orienta a izquierda y derecha.
- **L298N y dos motorreductores:** accionan las dos patas articuladas de la maqueta.
- **Chasis de cartón reforzado:** sostiene la electrónica. En la versión final, tres ruedas dan apoyo a la estructura.

## Cómo detecta un obstáculo

En la secuencia de prueba, el sensor mide distancia al frente. Si detecta un obstáculo, el control intenta retroceder y compara las distancias de ambos lados antes de ordenar un giro.

## Qué se probó

En banco se revisaron las lecturas del sensor, el giro de los motores y el recorrido de las dos patas. Las tres ruedas daban apoyo, pero no se validó que el montaje completo pudiera moverse y esquivar obstáculos por sí solo.

## Documentación

[Ver la ficha técnica en PDF](documentacion.pdf)

## Sketch de Arduino

[Ver `bruce.ino`](bruce.ino). Versión de prueba en banco; no es el control final de la maqueta.

<!-- Créditos del montaje: Montaje en equipo. -->
