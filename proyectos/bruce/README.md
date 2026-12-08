![BRUCE: Robot que detecta obstáculos](../../docs/portadas/bruce.webp)

# BRUCE

Un prototipo de seis patas con forma de pollo de Minecraft. La idea era que pudiera medir lo que tiene enfrente y decidir hacia qué lado girar.

## Montaje

- **Arduino Uno:** coordina el sensor y los motores.
- **HC-SR04 y servo SG90:** el sensor mide distancias y el servo lo orienta a izquierda y derecha.
- **L298N y dos motorreductores:** mueven las articulaciones de las patas.
- **Chasis de cartón reforzado:** sostiene la electrónica. La versión final de la maqueta añadió ruedas de apoyo.

## Cómo detecta un obstáculo

El sensor mide al frente. Si encuentra algo cerca, el robot intenta retroceder, mide a ambos lados y elige el lado con más espacio.

## Qué se probó

Se revisaron el giro de los motores, las lecturas del sensor y el espacio libre para las patas. El mayor problema fue mecánico: las patas se movían, pero no daban una marcha autónoma estable. Las ruedas ayudaron a sostener la maqueta.

## Documentación

[Ver la ficha técnica en PDF](documentacion.pdf)

<!-- Créditos del montaje: Montaje en equipo. -->
