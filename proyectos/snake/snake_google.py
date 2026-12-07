import os
import random
import time
import math
import threading
from array import array
import pygame
try:
    import mysql.connector as mysql_connector
except ImportError:
    mysql_connector = None

# MySQL is optional. Set these environment variables to enable it.
DB_HOST = os.getenv("SNAKE_DB_HOST", "localhost")
DB_USER = os.getenv("SNAKE_DB_USER", "")
DB_PASSWORD = os.getenv("SNAKE_DB_PASSWORD", "")
DB_NAME = "snake_google"
try:
    DB_PORT = int(os.getenv("SNAKE_DB_PORT", "3307"))
except ValueError:
    DB_PORT = 3307
MYSQL_ENABLED = mysql_connector is not None and bool(DB_USER)

ANCHO = 780
ALTO = 760
COLUMNAS = 17
FILAS = 15
CELDA = 40
TABLERO_ANCHO = COLUMNAS * CELDA
TABLERO_ALTO = FILAS * CELDA
TABLERO_X = (ANCHO - TABLERO_ANCHO) // 2
TABLERO_Y = 118
FPS = 120

AZUL = (71, 100, 232)
AZUL_OSCURO = (51, 77, 194)
VERDE_1 = (170, 215, 81)
VERDE_2 = (162, 209, 73)
VERDE_SERPIENTE = (74, 102, 234)
VERDE_CABEZA = (79, 108, 239)
VERDE_SOMBRA = (48, 69, 172)
VERDE_BRILLO = (132, 150, 255)
ROJO = (231, 74, 65)
ROJO_OSCURO = (185, 48, 44)
HOJA = (65, 132, 61)
BLANCO = (255, 255, 255)
NEGRO = (33, 45, 52)
VERDE_FONDO = (55, 95, 35)
VERDE_FONDO_OSCURO = (45, 79, 29)
CELESTE_TARJETA = (79, 183, 239)

pantalla = None
reloj = None
fuente_titulo = None
fuente_grande = None
fuente_media = None
fuente_normal = None
fuente_pequena = None

serpiente = []
serpiente_anterior = []
direccion = (1, 0)
cola_direcciones = []
manzana = (0, 0)
puntos = 0
record = 0
estado = "inicio"
pausado = False
ultimo_paso = 0
intervalo = 130
inicio_partida = 0
momento_manzana = 0
momento_comida = -1000
momento_muerte = -1000
momento_inicio = 0
particulas = []
sonido_comer = None
sonido_morir = None
sonido_inicio = None
sonido_record = None
sonido_activo = True


def ruta(nombre):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre)


def conectar_servidor():
    return mysql_connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT,
        connection_timeout=2,
    )


def conectar_bd():
    return mysql_connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT,
        connection_timeout=2,
    )


def preparar_bd():
    global record
    if not MYSQL_ENABLED:
        return
    try:
        conexion = conectar_servidor()
        cursor = conexion.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.close()
        conexion.close()
        conexion = conectar_bd()
        cursor = conexion.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS resultados (
                id INT AUTO_INCREMENT PRIMARY KEY,
                puntuacion INT NOT NULL,
                longitud INT NOT NULL,
                duracion_segundos INT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute("SELECT COALESCE(MAX(puntuacion), 0) FROM resultados")
        fila = cursor.fetchone()
        if fila:
            record = max(record, int(fila[0]))
        conexion.commit()
        cursor.close()
        conexion.close()
    except mysql_connector.Error:
        pass


def guardar_resultado_mysql(puntuacion, longitud, duracion):
    if not MYSQL_ENABLED:
        return
    try:
        conexion = conectar_bd()
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO resultados (puntuacion, longitud, duracion_segundos) VALUES (%s, %s, %s)",
            (puntuacion, longitud, duracion),
        )
        conexion.commit()
        cursor.close()
        conexion.close()
    except mysql_connector.Error:
        pass


def cargar_record_local():
    try:
        with open(ruta("record.txt"), "r", encoding="utf-8") as archivo:
            return int(archivo.read().strip())
    except Exception:
        return 0


def guardar_record_local():
    try:
        with open(ruta("record.txt"), "w", encoding="utf-8") as archivo:
            archivo.write(str(record))
    except Exception:
        pass


def sonido(frecuencias, duracion, volumen=0.22):
    if not pygame.mixer.get_init():
        return None
    frecuencia_muestreo = 44100
    muestras = int(frecuencia_muestreo * duracion)
    datos = array("h")
    for i in range(muestras):
        progreso = i / max(1, muestras - 1)
        posicion = progreso * (len(frecuencias) - 1)
        indice = min(len(frecuencias) - 1, int(posicion))
        siguiente = min(len(frecuencias) - 1, indice + 1)
        mezcla = posicion - indice
        frecuencia = frecuencias[indice] * (1 - mezcla) + frecuencias[siguiente] * mezcla
        envolvente = min(1.0, progreso * 18) * max(0.0, 1.0 - progreso) ** 1.7
        valor = int(32767 * volumen * envolvente * math.sin(2 * math.pi * frecuencia * i / frecuencia_muestreo))
        datos.append(valor)
        datos.append(valor)
    return pygame.mixer.Sound(buffer=datos.tobytes())


def iniciar_audio():
    global sonido_comer, sonido_morir, sonido_inicio, sonido_record
    try:
        sonido_comer = sonido([480, 760, 980], 0.11, 0.18)
        sonido_morir = sonido([260, 170, 95], 0.42, 0.20)
        sonido_inicio = sonido([330, 490, 660], 0.20, 0.16)
        sonido_record = sonido([660, 880, 1040, 1320], 0.36, 0.16)
    except Exception:
        sonido_comer = None
        sonido_morir = None
        sonido_inicio = None
        sonido_record = None
sonido_activo = True


def reproducir(sonido_objeto):
    try:
        if sonido_objeto and sonido_activo:
            sonido_objeto.play()
    except Exception:
        pass


def iniciar_pygame():
    global pantalla, reloj, fuente_titulo, fuente_grande, fuente_media, fuente_normal, fuente_pequena
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    pygame.display.set_caption("Snake")
    try:
        pygame.display.set_icon(pygame.image.load(ruta("snake.ico")))
    except Exception:
        pass
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    reloj = pygame.time.Clock()
    fuente_titulo = pygame.font.SysFont("segoeui", 56, bold=True)
    fuente_grande = pygame.font.SysFont("segoeui", 38, bold=True)
    fuente_media = pygame.font.SysFont("segoeui", 27, bold=True)
    fuente_normal = pygame.font.SysFont("segoeui", 21, bold=True)
    fuente_pequena = pygame.font.SysFont("segoeui", 17)
    iniciar_audio()


def texto_centrado(texto, fuente, color, y, sombra=True, alpha=255):
    imagen = fuente.render(texto, True, color)
    imagen.set_alpha(alpha)
    x = ANCHO // 2 - imagen.get_width() // 2
    if sombra:
        sombra_img = fuente.render(texto, True, (38, 75, 123))
        sombra_img.set_alpha(int(alpha * 0.42))
        pantalla.blit(sombra_img, (x + 3, y + 4))
    pantalla.blit(imagen, (x, y))


def suavizar(valor):
    valor = max(0.0, min(1.0, valor))
    return valor * valor * (3.0 - 2.0 * valor)


def mezclar(a, b, t):
    return a + (b - a) * t


def centro_celda(posicion):
    return (
        TABLERO_X + posicion[0] * CELDA + CELDA / 2,
        TABLERO_Y + posicion[1] * CELDA + CELDA / 2,
    )


def crear_partida():
    global serpiente, serpiente_anterior, direccion, cola_direcciones, puntos, estado
    global pausado, ultimo_paso, intervalo, inicio_partida, momento_inicio, particulas
    centro_x = COLUMNAS // 2
    centro_y = FILAS // 2
    serpiente = [(centro_x, centro_y), (centro_x - 1, centro_y), (centro_x - 2, centro_y), (centro_x - 3, centro_y), (centro_x - 4, centro_y)]
    serpiente_anterior = serpiente[:]
    direccion = (1, 0)
    cola_direcciones = []
    puntos = 0
    estado = "jugando"
    pausado = False
    intervalo = 130
    ultimo_paso = pygame.time.get_ticks()
    inicio_partida = time.time()
    momento_inicio = pygame.time.get_ticks()
    particulas = []
    colocar_manzana()
    reproducir(sonido_inicio)


def colocar_manzana():
    global manzana, momento_manzana
    libres = [(x, y) for x in range(COLUMNAS) for y in range(FILAS) if (x, y) not in serpiente]
    manzana = random.choice(libres) if libres else (-1, -1)
    momento_manzana = pygame.time.get_ticks()


def agregar_direccion(nueva):
    if estado == "inicio":
        crear_partida()
    if estado != "jugando" or pausado:
        return
    referencia = cola_direcciones[-1] if cola_direcciones else direccion
    if nueva == (-referencia[0], -referencia[1]) or nueva == referencia:
        return
    if len(cola_direcciones) < 2:
        cola_direcciones.append(nueva)


def manejar_tecla(tecla):
    global pausado, ultimo_paso, estado
    mapa = {
        pygame.K_UP: (0, -1),
        pygame.K_w: (0, -1),
        pygame.K_DOWN: (0, 1),
        pygame.K_s: (0, 1),
        pygame.K_LEFT: (-1, 0),
        pygame.K_a: (-1, 0),
        pygame.K_RIGHT: (1, 0),
        pygame.K_d: (1, 0),
    }
    if tecla in mapa:
        agregar_direccion(mapa[tecla])
    elif tecla in (pygame.K_SPACE, pygame.K_RETURN):
        if estado in ("inicio", "game_over"):
            crear_partida()
        elif estado == "jugando":
            pausado = not pausado
            ultimo_paso = pygame.time.get_ticks()
    elif tecla == pygame.K_ESCAPE:
        if estado == "jugando":
            pausado = not pausado
            ultimo_paso = pygame.time.get_ticks()
        elif estado == "game_over":
            estado = "inicio"


def paso_juego():
    global serpiente, serpiente_anterior, direccion, cola_direcciones, puntos
    global intervalo, estado, momento_comida, momento_muerte, record
    serpiente_anterior = serpiente[:]
    if cola_direcciones:
        direccion = cola_direcciones.pop(0)
    cabeza = serpiente[0]
    nueva_cabeza = (cabeza[0] + direccion[0], cabeza[1] + direccion[1])
    golpe_pared = nueva_cabeza[0] < 0 or nueva_cabeza[0] >= COLUMNAS or nueva_cabeza[1] < 0 or nueva_cabeza[1] >= FILAS
    golpe_cuerpo = nueva_cabeza in serpiente[:-1]
    if golpe_pared or golpe_cuerpo:
        estado = "game_over"
        momento_muerte = pygame.time.get_ticks()
        nuevo_record = puntos > record
        record = max(record, puntos)
        guardar_record_local()
        duracion = max(0, int(time.time() - inicio_partida))
        if MYSQL_ENABLED:
            threading.Thread(target=guardar_resultado_mysql, args=(puntos, len(serpiente), duracion), daemon=True).start()
        reproducir(sonido_record if nuevo_record and puntos > 0 else sonido_morir)
        return
    serpiente.insert(0, nueva_cabeza)
    if nueva_cabeza == manzana:
        puntos += 1
        intervalo = max(68, 130 - puntos * 3)
        momento_comida = pygame.time.get_ticks()
        crear_particulas(manzana)
        colocar_manzana()
        reproducir(sonido_comer)
    else:
        serpiente.pop()


def crear_particulas(posicion):
    x, y = centro_celda(posicion)
    for _ in range(18):
        angulo = random.uniform(0, math.tau)
        velocidad = random.uniform(75, 210)
        particulas.append({
            "x": x,
            "y": y,
            "vx": math.cos(angulo) * velocidad,
            "vy": math.sin(angulo) * velocidad,
            "vida": random.uniform(0.28, 0.55),
            "max": 0,
            "radio": random.uniform(2.5, 5.5),
            "color": random.choice([ROJO, ROJO_OSCURO, (255, 180, 90), BLANCO]),
        })
        particulas[-1]["max"] = particulas[-1]["vida"]


def actualizar_particulas(dt):
    for particula in particulas[:]:
        particula["x"] += particula["vx"] * dt
        particula["y"] += particula["vy"] * dt
        particula["vy"] += 280 * dt
        particula["vx"] *= 0.985
        particula["vida"] -= dt
        if particula["vida"] <= 0:
            particulas.remove(particula)


def dibujar_fondo():
    pantalla.fill(VERDE_FONDO)
    pygame.draw.rect(pantalla, VERDE_FONDO_OSCURO, (0, 0, ANCHO, 104))
    pygame.draw.line(pantalla, (72, 112, 45), (0, 103), (ANCHO, 103), 3)

def dibujar_tablero():
    pygame.draw.rect(pantalla, VERDE_FONDO_OSCURO, (TABLERO_X - 10, TABLERO_Y - 10, TABLERO_ANCHO + 20, TABLERO_ALTO + 20), border_radius=5)
    tablero = pygame.Surface((TABLERO_ANCHO, TABLERO_ALTO))
    for y in range(FILAS):
        for x in range(COLUMNAS):
            color = VERDE_1 if (x + y) % 2 == 0 else VERDE_2
            pygame.draw.rect(tablero, color, (x * CELDA, y * CELDA, CELDA, CELDA))
    pantalla.blit(tablero, (TABLERO_X, TABLERO_Y))

def dibujar_manzana(ahora):
    if manzana == (-1, -1):
        return
    x, y = centro_celda(manzana)
    edad = min(1.0, (ahora - momento_manzana) / 230)
    entrada = 1.0 - (1.0 - edad) ** 3
    balanceo = math.sin(ahora * 0.006) * 1.8
    escala = entrada * (1.0 + math.sin(edad * math.pi) * 0.12)
    radio = max(1, int(CELDA * 0.31 * escala))
    y += balanceo
    sombra_ancho = int(radio * 1.7)
    pygame.draw.ellipse(pantalla, (54, 112, 52, 80), (int(x - sombra_ancho / 2), int(y + radio * 0.78), sombra_ancho, max(2, int(radio * 0.38))))
    pygame.draw.circle(pantalla, ROJO_OSCURO, (int(x + 2), int(y + 2)), radio)
    pygame.draw.circle(pantalla, ROJO, (int(x - 1), int(y - 1)), max(1, radio - 2))
    pygame.draw.circle(pantalla, (255, 139, 126), (int(x - radio * 0.35), int(y - radio * 0.35)), max(1, radio // 5))
    tallo = max(2, int(radio * 0.18))
    pygame.draw.line(pantalla, (91, 77, 46), (int(x), int(y - radio * 0.88)), (int(x + tallo), int(y - radio * 1.25)), max(2, radio // 5))
    hoja = [(int(x + tallo), int(y - radio * 1.18)), (int(x + radio * 0.88), int(y - radio * 1.04)), (int(x + radio * 0.45), int(y - radio * 0.55))]
    pygame.draw.polygon(pantalla, HOJA, hoja)


def posiciones_interpoladas(ahora):
    if estado == "inicio":
        onda = math.sin(ahora * 0.004) * 2.0
        salida = []
        for i, posicion in enumerate(serpiente):
            x, y = centro_celda(posicion)
            salida.append((x, y + math.sin(ahora * 0.006 - i * 0.7) * 1.7 + onda * 0.15))
        return salida
    if estado == "game_over":
        progreso = 1.0
    elif pausado:
        progreso = 1.0
    else:
        progreso = suavizar((ahora - ultimo_paso) / max(1, intervalo))
    salida = []
    for i, fin in enumerate(serpiente):
        if i < len(serpiente_anterior):
            inicio = serpiente_anterior[i]
        else:
            inicio = serpiente_anterior[-1]
        ix, iy = centro_celda(inicio)
        fx, fy = centro_celda(fin)
        salida.append((mezclar(ix, fx, progreso), mezclar(iy, fy, progreso)))
    return salida


def dibujar_serpiente(ahora):
    if not serpiente:
        return
    posiciones = posiciones_interpoladas(ahora)
    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    muerte = suavizar((ahora - momento_muerte) / 520) if estado == "game_over" else 0
    alpha = int(255 - muerte * 58)
    grosor = int(CELDA * 0.70 * (1.0 - muerte * 0.08))
    radio = grosor // 2
    desplazamiento = 3
    for i in range(len(posiciones) - 1, 0, -1):
        a = posiciones[i]
        b = posiciones[i - 1]
        pygame.draw.line(capa, (*VERDE_SOMBRA, int(alpha * 0.55)), (int(a[0] + desplazamiento), int(a[1] + desplazamiento)), (int(b[0] + desplazamiento), int(b[1] + desplazamiento)), grosor)
        pygame.draw.circle(capa, (*VERDE_SOMBRA, int(alpha * 0.55)), (int(a[0] + desplazamiento), int(a[1] + desplazamiento)), radio)
    for i in range(len(posiciones) - 1, 0, -1):
        a = posiciones[i]
        b = posiciones[i - 1]
        pygame.draw.line(capa, (*VERDE_SERPIENTE, alpha), (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), grosor)
        pygame.draw.circle(capa, (*VERDE_SERPIENTE, alpha), (int(a[0]), int(a[1])), radio)
    cabeza_x, cabeza_y = posiciones[0]
    pulso = max(0.0, 1.0 - (ahora - momento_comida) / 210)
    escala = 1.0 + math.sin(pulso * math.pi) * 0.13
    radio_cabeza = int(CELDA * 0.39 * escala)
    pygame.draw.circle(capa, (*VERDE_SOMBRA, int(alpha * 0.62)), (int(cabeza_x + 3), int(cabeza_y + 4)), radio_cabeza + 1)
    pygame.draw.circle(capa, (*VERDE_CABEZA, alpha), (int(cabeza_x), int(cabeza_y)), radio_cabeza)
    pygame.draw.circle(capa, (170, 220, 124, int(alpha * 0.38)), (int(cabeza_x - radio_cabeza * 0.28), int(cabeza_y - radio_cabeza * 0.30)), max(2, int(radio_cabeza * 0.40)))
    dibujar_rostro(capa, cabeza_x, cabeza_y, radio_cabeza, ahora, alpha)
    pantalla.blit(capa, (0, 0))


def dibujar_rostro(capa, x, y, radio, ahora, alpha):
    dx, dy = direccion
    px, py = -dy, dx
    frente = radio * 0.34
    separacion = radio * 0.43
    parpadeo = ahora % 3900 > 3760
    for lado in (-1, 1):
        ex = x + dx * frente + px * separacion * lado
        ey = y + dy * frente + py * separacion * lado
        if parpadeo:
            pygame.draw.line(capa, (38, 76, 45, alpha), (int(ex - px * 3), int(ey - py * 3)), (int(ex + px * 3), int(ey + py * 3)), 2)
        else:
            pygame.draw.circle(capa, (255, 255, 255, alpha), (int(ex), int(ey)), max(3, int(radio * 0.25)))
            pupila_x = ex + dx * radio * 0.09
            pupila_y = ey + dy * radio * 0.09
            pygame.draw.circle(capa, (32, 53, 38, alpha), (int(pupila_x), int(pupila_y)), max(2, int(radio * 0.11)))
    ciclo = ahora % 2800
    if ciclo < 190 and estado == "jugando" and not pausado:
        largo = radio * 0.75 * math.sin(ciclo / 190 * math.pi)
        inicio_x = x + dx * radio * 0.92
        inicio_y = y + dy * radio * 0.92
        fin_x = inicio_x + dx * largo
        fin_y = inicio_y + dy * largo
        pygame.draw.line(capa, (218, 67, 85, alpha), (int(inicio_x), int(inicio_y)), (int(fin_x), int(fin_y)), 3)
        pygame.draw.line(capa, (218, 67, 85, alpha), (int(fin_x), int(fin_y)), (int(fin_x + dx * 4 + px * 3), int(fin_y + dy * 4 + py * 3)), 2)
        pygame.draw.line(capa, (218, 67, 85, alpha), (int(fin_x), int(fin_y)), (int(fin_x + dx * 4 - px * 3), int(fin_y + dy * 4 - py * 3)), 2)


def dibujar_particulas():
    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    for particula in particulas:
        proporcion = max(0.0, particula["vida"] / particula["max"])
        color = (*particula["color"], int(255 * proporcion))
        radio = max(1, int(particula["radio"] * proporcion))
        pygame.draw.circle(capa, color, (int(particula["x"]), int(particula["y"])), radio)
    pantalla.blit(capa, (0, 0))


def dibujar_icono_manzana(x, y, escala=1.0):
    r = int(11 * escala)
    pygame.draw.circle(pantalla, ROJO_OSCURO, (x + 1, y + 2), r)
    pygame.draw.circle(pantalla, ROJO, (x, y), r - 1)
    pygame.draw.circle(pantalla, (255, 150, 135), (x - 4, y - 4), max(2, r // 4))
    pygame.draw.line(pantalla, (94, 75, 44), (x, y - r + 1), (x + 3, y - r - 5), 3)
    pygame.draw.polygon(pantalla, HOJA, [(x + 3, y - r - 4), (x + 12, y - r - 3), (x + 7, y - r + 4)])


def dibujar_trofeo(x, y):
    color = (255, 218, 91)
    pygame.draw.rect(pantalla, color, (x - 8, y - 11, 16, 17), border_radius=4)
    pygame.draw.arc(pantalla, color, (x - 16, y - 10, 12, 13), math.pi / 2, math.pi * 1.5, 3)
    pygame.draw.arc(pantalla, color, (x + 4, y - 10, 12, 13), -math.pi / 2, math.pi / 2, 3)
    pygame.draw.rect(pantalla, color, (x - 2, y + 5, 4, 7), border_radius=2)
    pygame.draw.rect(pantalla, color, (x - 9, y + 11, 18, 4), border_radius=2)




def dibujar_altavoz(x, y, activo=True):
    color = BLANCO
    pygame.draw.polygon(pantalla, color, [(x - 14, y - 6), (x - 7, y - 6), (x + 1, y - 13), (x + 1, y + 13), (x - 7, y + 6), (x - 14, y + 6)])
    if activo:
        pygame.draw.arc(pantalla, color, (x - 3, y - 12, 20, 24), -1.0, 1.0, 3)
        pygame.draw.arc(pantalla, color, (x - 5, y - 17, 29, 34), -1.0, 1.0, 3)
    else:
        pygame.draw.line(pantalla, color, (x + 6, y - 9), (x + 20, y + 9), 3)
        pygame.draw.line(pantalla, color, (x + 20, y - 9), (x + 6, y + 9), 3)
def dibujar_hud():
    y = 52
    dibujar_icono_manzana(55, y, 1.05)
    puntos_img = fuente_media.render(str(puntos), True, BLANCO)
    pantalla.blit(puntos_img, (77, y - puntos_img.get_height() // 2))
    dibujar_trofeo(147, y)
    record_img = fuente_media.render(str(record), True, BLANCO)
    pantalla.blit(record_img, (170, y - record_img.get_height() // 2))
    dibujar_altavoz(ANCHO - 55, y, sonido_activo)

def dibujar_replay(x, y, radio, alpha=255):
    capa = pygame.Surface((radio * 2 + 12, radio * 2 + 12), pygame.SRCALPHA)
    centro = radio + 6
    pygame.draw.circle(capa, (255, 255, 255, alpha), (centro, centro), radio)
    pygame.draw.arc(capa, (69, 137, 67, alpha), (centro - 12, centro - 12, 24, 24), -0.25, math.pi * 1.55, 4)
    pygame.draw.polygon(capa, (69, 137, 67, alpha), [(centro + 9, centro - 12), (centro + 16, centro - 10), (centro + 11, centro - 4)])
    pantalla.blit(capa, (x - centro, y - centro))


def dibujar_inicio(ahora):
    dibujar_tarjeta_resultado(False, ahora)



def dibujar_serpiente_tarjeta(x, y, ancho, ahora, final=False):
    cuerpo_y = y + 185
    inicio_x = x + 45
    fin_x = x + ancho - 70
    grosor = 28
    onda = math.sin(ahora * 0.004) * 2 if not final else 0
    pygame.draw.line(pantalla, AZUL, (inicio_x, int(cuerpo_y + onda)), (fin_x, int(cuerpo_y + onda)), grosor)
    pygame.draw.circle(pantalla, AZUL, (inicio_x, int(cuerpo_y + onda)), grosor // 2)
    pygame.draw.circle(pantalla, AZUL, (fin_x, int(cuerpo_y + onda)), grosor // 2 + 2)
    for lado in (-1, 1):
        ex = fin_x + 7
        ey = cuerpo_y + onda + lado * 8
        pygame.draw.circle(pantalla, BLANCO, (int(ex), int(ey)), 7)
        pygame.draw.circle(pantalla, (35, 50, 96), (int(ex + 2), int(ey)), 3)
    pygame.draw.arc(pantalla, (45, 65, 135), (fin_x - 2, int(cuerpo_y + onda + 3), 16, 10), 0.1, 2.4, 2)


def dibujar_tarjeta_resultado(final, ahora, progreso=1.0):
    ancho = 360
    alto = 310
    x = ANCHO // 2 - ancho // 2
    y = 174
    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    capa.fill((18, 35, 13, 128 if final else 72))
    pantalla.blit(capa, (0, 0))
    desplazamiento = int((1.0 - progreso) * 22)
    y += desplazamiento
    pygame.draw.rect(pantalla, (31, 57, 22), (x + 5, y + 8, ancho, alto), border_radius=9)
    pygame.draw.rect(pantalla, CELESTE_TARJETA, (x, y, ancho, alto), border_radius=9)
    franja_y = y + 228
    pygame.draw.rect(pantalla, VERDE_1, (x, franja_y, ancho, alto - 228), border_bottom_left_radius=9, border_bottom_right_radius=9)
    tam = 36
    for fila in range(3):
        for columna in range(10):
            color = VERDE_1 if (fila + columna) % 2 == 0 else VERDE_2
            rect = pygame.Rect(x + columna * tam, franja_y + fila * tam, tam, tam)
            rect = rect.clip(pygame.Rect(x, franja_y, ancho, alto - 228))
            pygame.draw.rect(pantalla, color, rect)
    score_tarjeta = puntos if final else 0
    record_tarjeta = record
    dibujar_icono_manzana(x + 105, y + 68, 1.35)
    dibujar_trofeo(x + 255, y + 68)
    score_img = fuente_media.render(str(score_tarjeta), True, BLANCO)
    record_img = fuente_media.render(str(record_tarjeta), True, BLANCO)
    pantalla.blit(score_img, (x + 105 - score_img.get_width() // 2, y + 94))
    pantalla.blit(record_img, (x + 255 - record_img.get_width() // 2, y + 94))
    dibujar_serpiente_tarjeta(x, y, ancho, ahora, final)
    boton_y = y + alto + 18
    boton_ancho = 230 if final else 190
    boton_x = ANCHO // 2 - boton_ancho // 2
    pygame.draw.rect(pantalla, (31, 72, 160), (boton_x + 3, boton_y + 5, boton_ancho, 58), border_radius=7)
    pygame.draw.rect(pantalla, (34, 94, 214), (boton_x, boton_y, boton_ancho, 58), border_radius=7)
    if final:
        pygame.draw.arc(pantalla, BLANCO, (boton_x + 20, boton_y + 16, 27, 27), -0.2, 4.8, 3)
        pygame.draw.polygon(pantalla, BLANCO, [(boton_x + 43, boton_y + 13), (boton_x + 50, boton_y + 20), (boton_x + 40, boton_y + 22)])
        etiqueta = "Volver a jugar"
        texto_x = boton_x + 61
    else:
        pygame.draw.polygon(pantalla, BLANCO, [(boton_x + 26, boton_y + 17), (boton_x + 26, boton_y + 41), (boton_x + 47, boton_y + 29)])
        etiqueta = "Jugar"
        texto_x = boton_x + 66
    etiqueta_img = fuente_normal.render(etiqueta, True, BLANCO)
    pantalla.blit(etiqueta_img, (texto_x, boton_y + 16))
def dibujar_pausa():
    capa = pygame.Surface((TABLERO_ANCHO, TABLERO_ALTO), pygame.SRCALPHA)
    capa.fill((45, 88, 55, 92))
    pantalla.blit(capa, (TABLERO_X, TABLERO_Y))
    texto_centrado("PAUSA", fuente_grande, BLANCO, TABLERO_Y + TABLERO_ALTO // 2 - 52)
    texto_centrado("Presiona ESPACIO para continuar", fuente_normal, BLANCO, TABLERO_Y + TABLERO_ALTO // 2 + 8)


def dibujar_game_over(ahora):
    progreso = suavizar((ahora - momento_muerte - 120) / 360)
    if progreso <= 0:
        return
    sombra = pygame.Surface((TABLERO_ANCHO, TABLERO_ALTO), pygame.SRCALPHA)
    sombra.fill((20, 38, 15, int(150 * progreso)))
    pantalla.blit(sombra, (TABLERO_X, TABLERO_Y))
    dibujar_tarjeta_resultado(True, ahora, progreso)

def preparar_inicio():
    global serpiente, serpiente_anterior, direccion, estado, puntos, manzana, momento_manzana
    centro_x = COLUMNAS // 2 + 1
    centro_y = FILAS // 2 + 2
    serpiente = [(centro_x, centro_y), (centro_x - 1, centro_y), (centro_x - 2, centro_y), (centro_x - 3, centro_y), (centro_x - 4, centro_y)]
    serpiente_anterior = serpiente[:]
    direccion = (1, 0)
    puntos = 0
    estado = "inicio"
    manzana = (centro_x + 4, centro_y)
    momento_manzana = pygame.time.get_ticks()


def actualizar_juego(ahora):
    global ultimo_paso
    if estado == "jugando" and not pausado:
        while ahora - ultimo_paso >= intervalo:
            ultimo_paso += intervalo
            paso_juego()
            if estado != "jugando":
                break


def dibujar(ahora):
    dibujar_fondo()
    dibujar_hud()
    dibujar_tablero()
    if estado != "inicio":
        dibujar_manzana(ahora)
        dibujar_serpiente(ahora)
        dibujar_particulas()
    if estado == "inicio":
        dibujar_inicio(ahora)
    elif pausado:
        dibujar_pausa()
    elif estado == "game_over":
        dibujar_game_over(ahora)
    pygame.display.flip()


def main():
    global record, sonido_activo
    iniciar_pygame()
    record = cargar_record_local()
    if MYSQL_ENABLED:
        threading.Thread(target=preparar_bd, daemon=True).start()
    preparar_inicio()
    ejecutando = True
    while ejecutando:
        dt = min(0.035, reloj.tick(FPS) / 1000.0)
        ahora = pygame.time.get_ticks()
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                manejar_tecla(evento.key)
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if evento.pos[0] > ANCHO - 95 and evento.pos[1] < 95:
                    sonido_activo = not sonido_activo
                elif estado in ("inicio", "game_over"):
                    crear_partida()
                elif estado == "jugando":
                    manejar_tecla(pygame.K_SPACE)
        actualizar_juego(ahora)
        actualizar_particulas(dt)
        dibujar(ahora)
    pygame.quit()


if __name__ == "__main__":
    main()
