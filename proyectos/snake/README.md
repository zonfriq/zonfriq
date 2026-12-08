![Snake: cuadrícula, serpiente y comida](banner.webp)

# Snake

[Documentación técnica (PDF)](documentacion.pdf)

Versión de escritorio en **Python y Pygame**. Tablero verde, serpiente azul con movimiento interpolado, sonido, puntaje y récord. Este es el código del juego de escritorio, no una versión web.

## Ejecutar en Windows

[Descargá el paquete de código para Windows](Snake-Escritorio.zip), descomprimilo y abrí una terminal en esa carpeta. Con Python instalado:

```powershell
py -m pip install -r requirements.txt
py snake_google.py
```

Flechas o WASD para dirigir la serpiente. Espacio pausa o reanuda la partida. El récord local se guarda en `record.txt`.

## Código

- [snake_google.py](snake_google.py): el juego, incluyendo el dibujo, sonido, movimiento y registro de partidas.
- [crear_bd_snake.sql](crear_bd_snake.sql): esquema vacío del historial de partidas.

## MySQL opcional

Podés jugar sin MySQL. Si querés guardar partidas en una base de datos, instalá `mysql-connector-python`, prepará el esquema y configurá `SNAKE_DB_USER`, `SNAKE_DB_PASSWORD`, `SNAKE_DB_HOST` y `SNAKE_DB_PORT` en tu entorno local. El puerto por defecto es 3307, como en el proyecto original. El usuario de esa base debe tener permiso para leer y guardar en `snake_google.resultados`; el juego también intenta inicializarla si no existe.

Esta copia no incluye el ejecutable empaquetado, las dependencias de Windows ni credenciales. La interfaz y las reglas se conservan del juego de escritorio.
