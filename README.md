# 🎰 Tragaperras Emoji

Tragaperras de juguete con una moneda virtual inventada, los **Doblones** (🪙).
El motor del juego (símbolos, líneas de pago, jackpot progresivo) está escrito
en Python puro y probado con pytest; Flask solo lo expone como una API JSON
que consume una pequeña interfaz web. El saldo, el jackpot y el historial se
guardan en `localStorage` del navegador, así que no hace falta base de datos.

## Mecánicas

- **Grid 3x3** con 15 símbolos distintos (emojis) repartidos en 4 rarezas.
- **5 líneas de pago activas**: fila superior, media, inferior y las dos diagonales.
- **Apuesta variable por línea** (apuesta total = apuesta/línea x 5 líneas).
- **Tabla de pagos** visible con el multiplicador de cada símbolo.
- **Jackpot progresivo**: cada tirada aporta un 2% de la apuesta total al bote;
  tres símbolos `7️⃣` en una línea se llevan el bote entero y lo reinician.
- **Historial y estadísticas**: últimas 50 tiradas, total apostado/ganado,
  mayor premio y una gráfica simple de la evolución del saldo.

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python app.py
```

Abre `http://127.0.0.1:5000` y tira de la palanca (o pulsa espacio).

## Tests

```bash
pytest
```

## Estructura

```
slot_engine/    Motor del juego en Python puro (símbolos, pagos, jackpot)
tests/          Tests de pytest para el motor
app.py          Flask: sirve la página y el endpoint /api/spin
templates/      HTML
static/         CSS y JS (animación de la palanca/carretes, localStorage)
```
