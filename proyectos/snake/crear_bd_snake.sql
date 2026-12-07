CREATE DATABASE IF NOT EXISTS snake_google;
USE snake_google;

CREATE TABLE IF NOT EXISTS resultados (
    id INT AUTO_INCREMENT PRIMARY KEY,
    puntuacion INT NOT NULL,
    longitud INT NOT NULL,
    duracion_segundos INT NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
