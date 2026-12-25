# LAB-PD1 · Cuota de inventario adjudicada y dirección posterior de TLT

Protocolo único para MENTE-02. Antes de los rendimientos se consultaron
esquemas, horarios y recuentos del Tesoro. No se calcularon cuotas ni se
cruzaron con precios. La [Fed de Nueva York](https://www.newyorkfed.org/markets/pridealers_policies.html)
espera participación de los intermediarios primarios. Se obligan a liquidar
lo adjudicado. La cobertura de duración es una hipótesis, sin obligación de
negociar TLT. LAB-50 miró días cercanos a subastas. Aquí se mide la información
del reparto competitivo después del resultado.

```propuesta
{
 "id":"LAB-PD1",
 "mecanismo":"Una adjudicación anormalmente alta a intermediarios deja inventario que podrían cubrir vendiendo duración tras la publicación.",
 "referencia":"https://treasurydirect.gov/instit/annceresult/press/preanre/2024/R_20240207_2.pdf",
 "informacion":"Cuota adjudicada a intermediarios primarios en la adjudicación competitiva del Tesoro",
 "frecuencia":"eventos",
 "variantes":1,
 "n_esperado":60,
 "sigma":0.01,
 "efecto_esperado":0.0
}
```

## Adenda C7

«el efecto esperado tras costos debe ser positivo». No tengo una estimación
publicada de la ventaja neta para esta ventana. Cero representa ausencia
de evidencia. El encargo pide ejecutar igualmente la mejor fuente. Se limita
a una prueba de falsación, sin adopción. Para la diferencia de aciertos
por evento la desviación típica máxima es 1 (100 puntos porcentuales).
Los campos sigma y efecto del formulario son un escenario de rentabilidad
con sigma 100 pb, no una medición. No se ajustará el signo si falla.

## Datos y reloj

* Una sola regla, sin selección posterior por instrumento, hora, signo ni
  vencimiento. TreasuryDirect TA_WS, consultas Note y Bond por auctionDate
  2016–2024. Sólo nominales del calendario cotejado en flujo_anuncios_tesoro.csv
  con plazo original 10, 20 o 30 años, excluyendo las tres anomalías ya
  documentadas en flujo_fuentes_anuncios.md. Si hay más de una adjudicación
  elegible por día, excluir el día completo.
* Cierre competitivo 13:00 Nueva York. Exigir updatedTimestamp del mismo
  día entre 13:00 y 13:30 inclusive, interpretado como hora de NY. Esta
  marca de actualización no demuestra por sí sola el instante de difusión.
  Excluir ausencias y revisiones tardías. Sólo sesiones NYSE completas.
* Cuota = primaryDealerBidsAccepted dividido por la suma de adjudicaciones
  a primarios, directos e indirectos. Si los tres campos no están poblados,
  usar los tres equivalentes CompetitiveParAwarded del mismo registro.
  Importes finitos no negativos, total positivo. No mezclar bases.
* Comparar contra la mediana de las seis últimas cuotas elegibles anteriores
  del mismo plazo original. Calentar desde enero de 2016, mantener el
  historial al cambiar de tramo. Predecir bajada si supera la mediana,
  subida si queda por debajo. Abstención en empate.
* Apertura de barra SIP de TLT de las 14:00 a cierre de la de 15:45.
  Coste LAB-39 de 2,82 pb de ida y vuelta, sin noche. Sensibilidad al doble.
  Sin precios válidos no se evalúa esa fila ni se imputan ceros. Sólo
  se leen barras desde 2016 inclusive hasta antes de 2025.

## Veredicto único

Diseño 2016–21, juicio 2022–24 una vez, reportarlo incluso si falla diseño.
En cada fecha comparar acierto de signo contra siempre sube en esa misma
ventana. Si el rendimiento es plano ambos fallan. Variable primaria =
diferencia pareada de aciertos. P unilateral por inversión de signos de
sumas mensuales (FLUJOS-01, semilla 20261220, 20.000 sorteos con +1 o
enumeración hasta 16 meses). Una hipótesis, Holm de una, umbral estricto
0,05 en juicio. Requiere también exceso de acierto y media neta positivos
en ambos tramos, 90 % de cobertura de precios tras calentamiento y mínimo
30 operaciones por tramo. Informar además cobertura de publicaciones,
acierto de cortos, años, neto y doble coste. Sin decisión sobre subgrupos.
No consume niveles de la secuencia nocturna. Independencia y simetría de
los meses son supuestos. Es investigación retrospectiva y separada.
