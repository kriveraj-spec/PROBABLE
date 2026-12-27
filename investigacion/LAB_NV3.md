# LAB-NV3 · Un salto sin noticia, ¿se devuelve? Y con noticia, ¿sigue? (protocolo)

Autor: Claude. Fecha: 27-dic-2026 (Lima), antes de correr. Rivera: «seguir averiguando y informándose como una persona». La pregunta natural de quien ve un salto es «¿por qué?». Si la respuesta sirviera para operar, saltos con y sin publicación deberían comportarse distinto después. La mente dijo que es terreno nuevo; las reversiones de precio solas ya fallaron (LAB-15, 64, 65).

## Regla

- **Activos:** las 48 empresas de `probable.dias.EMPRESAS` con documentos en la SEC. Precios diarios ajustados de Alpaca y documentos de EDGAR con su hora, 2016–2024. 2025–2026 sellado.
- **Salto:** el movimiento del día, quitando lo que le toca por el mercado (beta con SPY de las 120 sesiones anteriores), supera 2,5 veces su volatilidad reciente (vida media 20 sesiones, conocida el día anterior).
- **Con noticia:** la empresa presentó entre el cierre anterior y el cierre de ese día algo de estas clases: resultados, anuncio, acuerdo, directivos, recorte, grave, deuda, informe u otro 8-K. Compras de directivos, emisiones, juntas, votaciones y accionistas no cuentan.
- **Operación:** entra en la apertura siguiente y sale al cierre de la quinta sesión, cubierta con beta de SPY. Se descuenta la ida y vuelta de las dos patas.
- **H1, sin noticia:** en contra del salto. **H2, con noticia:** a favor.

## Pasa cada una si

En 2022–2024 la ganancia media tras costos es positiva con p < 0,025 (permutación por mes, una cola) y en 2017–2021 también fue positiva.

## Adopción

La que pasa va a sombra: se anota en vivo sin voto. Si ninguna pasa, saber por qué se movió algo sirve para entender y medir riesgo, no para operar.

## Límites conocidos

- «Sin noticia» quiere decir sin documento en la SEC. Pudo haber prensa, una recomendación o algo de un competidor.
- Son empresas grandes; en las pequeñas el efecto publicado es mayor y también los costos.

```propuesta
{"id": "LAB-NV3", "mecanismo": "Un salto sin información nueva suele venir de alguien que necesita comprar o vender ya, y el precio vuelve; con información nueva, muchos tardan en reaccionar y el precio sigue", "referencia": "Chan (2003), Stock price reaction to news and no-news; Savor (2012), Stock returns after major price shocks", "informacion": "saltos diarios propios de 48 empresas separados según haya o no documento en la SEC", "frecuencia": "semanal", "variantes": 2, "n_esperado": 400, "sigma": 0.04, "efecto_esperado": 0.006}
```

## Adenda C7

Objeción: «la reversión ya falló». Respuesta: sin separar por noticia. Aquí la información nueva es si hubo o no una publicación.

Objeción: «cinco sesiones y 2,5 veces son arbitrarios». Respuesta: se fijan antes y se prueba una sola combinación.
