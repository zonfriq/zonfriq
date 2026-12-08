![Araña mecánica: Robot vibratorio de seis patas](banner.webp)

# Araña mecánica

[Documentación técnica (PDF)](documentacion.pdf)

Robot vibratorio sin microcontrolador.

**Estado:** Montaje físico construido en equipo; no usa microcontrolador ni firmware.

## Qué hicimos

El motor lleva una masa excéntrica. Al girar, desplaza el centro de masa y hace vibrar el cuerpo; la posición y flexibilidad de las patas convierten parte de esa vibración en desplazamiento. Dos LED forman los ojos. El chasis se hizo con cartón corrugado y las patas con alambre recubierto; el interruptor y la cubierta negra con telaraña blanca se incorporaron después.

## Cómo funciona

No hay programa que grabar. El interruptor abre y cierra la alimentación del motor. Las ramas de iluminación usan resistencias limitadoras según los LED del montaje.

## Esquema de funcionamiento

```text
Batería ── interruptor ── motor DC con masa excéntrica
                       └── ramas de LED con limitación de corriente
```

## Qué comprobar

Verificá que la masa esté bien sujeta antes de encender. Para probar, usá una superficie plana y compará cómo cambia el desplazamiento según la posición de las patas.

## Créditos

Montaje de equipo basado en esta [referencia de construcción](https://www.youtube.com/watch?v=dETYUOtWlhI).
