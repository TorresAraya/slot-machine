# 🎰 Tragaperras Emoji

Tragaperras de juguete con una moneda virtual inventada, los **Doblones** (🪙).
El motor del juego (símbolos, líneas de pago, jackpot progresivo) está escrito
en Python puro y probado con pytest; Flask solo lo expone como una API JSON
que consume una pequeña interfaz web. El saldo, el jackpot y el historial se
guardan en `localStorage` del navegador, así que no hace falta base de datos.

## Mecánicas

- **Grid 3x5** con 15 símbolos distintos (emojis) repartidos en 4 rarezas.
- **11 líneas de pago**, dos tipos:
  - *Flexibles* (valen en cualquier posición del grid): `HOR` (3 seguidos en
    horizontal, x3), `VERT` (3 en columna, x4), `DIAG` (3 en diagonal, una
    sola dirección, x5), `HOR-L` (4 en horizontal, x8), `HOR-XL` (fila
    completa de 5, x15).
  - *Fijas* (una forma concreta en el grid): `ZIG`/`ZAG` (pico de 5 celdas,
    x25), `ABOVE`/`BELOW` (triángulo sólido de 9 celdas apuntando arriba o
    abajo, x80), `EYE` (dona de 10 celdas, x100).
  - Los multiplicadores están calibrados según la probabilidad real de cada
    forma (ver `tests/test_engine.py`), no a ojo.
- **Apuesta variable por línea** (apuesta total = apuesta/línea x 10 líneas).
- **Jackpot progresivo**: cada tirada aporta un 2% de la apuesta total al bote;
  tres símbolos `7️⃣` seguidos en una línea `HOR`, `VERT` o `DIAG` se llevan el
  bote entero y lo reinician (no paga su multiplicador normal).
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
