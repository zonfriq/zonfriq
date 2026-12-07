// Colorímetro: sketch de la práctica.
   #include <Wire.h>
   #include <LiquidCrystal_I2C.h>
   LiquidCrystal_I2C lcd(0x27, 16, 2);
   #define S0 4
   #define S1 5
   #define S2 6
   #define S3 7
   #define sensorOut 8
   int frecuencia = 0;
   int R = 0, G = 0, B = 0;
   String color = "";
   void setup() {
     pinMode(S0, OUTPUT); pinMode(S1, OUTPUT);
     pinMode(S2, OUTPUT); pinMode(S3, OUTPUT);
     pinMode(sensorOut, INPUT);
     digitalWrite(S0, HIGH);
     digitalWrite(S1, LOW);
     Serial.begin(9600);
     lcd.init(); lcd.backlight();
     lcd.setCursor(0, 0); lcd.print("Sensor TCS3200");
     lcd.setCursor(0, 1); lcd.print("Iniciando...");
     delay(1500);
     lcd.clear();
   }
   void loop() {
     // ROJO
     digitalWrite(S2, LOW); digitalWrite(S3, LOW);
     frecuencia = pulseIn(sensorOut, LOW);
     R = map(frecuencia, 25, 72, 255, 0);
     R = constrain(R, 0, 255);
     delay(100);
     // VERDE
     digitalWrite(S2, HIGH); digitalWrite(S3, HIGH);
     frecuencia = pulseIn(sensorOut, LOW);
     G = map(frecuencia, 30, 90, 255, 0);
     G = constrain(G, 0, 255);
     delay(100);
     // AZUL
     digitalWrite(S2, LOW); digitalWrite(S3, HIGH);
     frecuencia = pulseIn(sensorOut, LOW);
     B = map(frecuencia, 25, 70, 255, 0);
     B = constrain(B, 0, 255);
     delay(100);
       // DETECTAR COLOR
       if (R > 180 && G > 180 && B > 180) {
         color = "BLANCO";
       } else if (R < 50 && G < 50 && B < 50) {
         color = "NEGRO";
       } else if (R > B * 1.5 && G > B * 1.5 &&
                  abs(R - G) < 100) {
         color = "AMARILLO";
       } else if (R > G * 1.25 && R > B * 1.25) {
         color = "ROJO";
       } else if (G > R * 1.20 && G > B * 1.20) {
         color = "VERDE";
       } else if (B > R * 1.20 && B > G * 1.20) {
         color = "AZUL";
       } else {
         color = "NO IDENTIFICADO";
       }
       Serial.print("R = "); Serial.print(R);
       Serial.print(" G = "); Serial.print(G);
       Serial.print(" B = "); Serial.print(B);
       Serial.print(" COLOR = "); Serial.println(color);
       lcd.setCursor(0, 0);
       lcd.print("R"); lcd.print(R);
       lcd.print(" G"); lcd.print(G);
       lcd.print(" B"); lcd.print(B); lcd.print("   ");
       lcd.setCursor(0, 1); lcd.print("COLOR:          ");
       lcd.setCursor(6, 1); lcd.print(color);
       delay(500);
   }
