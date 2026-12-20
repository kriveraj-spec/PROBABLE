# Calendarios oficiales de la auditoría de flujos, 2016–2024

## Tesoro de EE. UU.

[flujo_anuncios_tesoro.csv](flujo_anuncios_tesoro.csv) conserva las 350 fechas únicas del calendario de LAB-50 dentro del período. Se reconstruyó con las consultas de TreasuryDirect para [Note](https://www.treasurydirect.gov/TA_WS/securities/search?format=json&startDate=2016-01-01&endDate=2024-12-31&fieldName=auctionDate&type=Note), [Bond](https://www.treasurydirect.gov/TA_WS/securities/search?format=json&startDate=2016-01-01&endDate=2024-12-31&fieldName=auctionDate&type=Bond) y [TIPS](https://www.treasurydirect.gov/TA_WS/securities/search?format=json&startDate=2016-01-01&endDate=2024-12-31&fieldName=auctionDate&type=TIPS). El intervalo se limita en origen. La extracción solo usa campos de calendario y clasificación. Para investigar casos anómalos también se comprobaron CUSIP, importe ofertado, vencimiento y plazo.

- `fecha` y `anuncio` son las fechas civiles de cierre de la puja competitiva y del anuncio formal. El archivo conserva días, sin hora de publicación.
- `plazo` reproduce el filtro por **plazo original** en años. Una reapertura puede tener un plazo residual distinto.
- `tipo` distingue 275 nominales (110 de 10 años, 57 de 20 y 108 de 30) y 75 TIPS (54 de 10 años y 21 de 30). Filtrar solo por `securityType` mezcla ambas familias.

### ¿Qué se conocía al entrar?

Se contó la distancia en sesiones del NYSE entre anuncio y subasta. Para T−5 se retroceden cinco posiciones a partir de la sesión de la subasta. Las 350 fechas de subasta y de anuncio pertenecen al calendario. Cada fila representa una subasta, aunque dos ventanas de exposición se solapen.

| Período | Anuncio anterior a T−5 | En T−5 | Posterior a T−5 | Total |
|---|---:|---:|---:|---:|
| 2016–2021 | 22 | 93 | 103 | 218 |
| 2022–2024 | 11 | 46 | 75 | 132 |
| Total | 33 | 139 | 178 | 350 |

Las distancias de 0, 2, 3, 4, 5 y 6 sesiones tienen frecuencias de 2, 14, 52, 110, 139 y 33. Al exigir anuncio previo al día de entrada quedan 33 en T−5 y ninguna en T−6. Permitir anuncio el mismo día eleva estos límites a 172 y 33, respectivamente. Esta segunda variante requiere comprobar la hora de publicación frente al momento de envío de la orden.

El [Tesoro distingue el calendario tentativo y los anuncios](https://home.treasury.gov/policy-issues/financing-the-government/treasury-marketable-and-non-marketable-securities). Algunas fechas pudieron conocerse antes por los calendarios tentativos trimestrales. Haría falta reconstruir cada versión publicada, incluidos cambios y cancelaciones, para demostrar disponibilidad en ese caso. Un anuncio formal tardío por sí solo no demuestra uso de información futura.

### Tres casos para comprobar por separado

Se mantuvieron en la réplica para aislar el efecto de excluirlos en la sensibilidad. Pueden verificarse en las consultas anteriores mediante los campos `cusip`, `originalSecurityTerm`, `securityTerm`, `maturityDate`, `offeringAmount` y `announcementDate`.

| Fecha | CUSIP | Evidencia de TreasuryDirect |
|---|---|---|
| 2019-06-21 | 9128286T2 | Nota de 10 años de USD 25 millones, anunciada ese día. |
| 2019-11-05 | 912828TY6 | El filtro original indica 10 años, pero el plazo indicado para la subasta es 3 años, con vencimiento el 2022-11-15. El [comunicado del Tesoro](https://home.treasury.gov/news/press-releases/sm810) distingue la subasta a 3 años del día 5 y la de 10 años del día 6. |
| 2021-12-02 | 912810TC2 | Bono de 20 años de USD 25 millones, anunciado ese día. |

### Verificación reproducible desde la raíz del repositorio

El siguiente bloque contrasta el CSV con el servicio público y vuelve a contar las distancias sin utilizar series de mercado. Requiere conexión y `pandas_market_calendars`. Cualquier revisión del proveedor o del calendario debe investigarse si cambia el resultado.

```python
from collections import Counter
import csv
import json
from urllib.request import Request, urlopen
import pandas_market_calendars as mcal

base = ("https://www.treasurydirect.gov/TA_WS/securities/search?format=json"
        "&startDate=2016-01-01&endDate=2024-12-31&fieldName=auctionDate&type=")
filas = []
for grupo in ("Note", "Bond", "TIPS"):
    req = Request(base + grupo, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    with urlopen(req, timeout=45) as respuesta:
        for r in json.load(respuesta):
            f = r["competitiveAuctionCloseDate"][:10]
            plazo = r["originalSecurityTerm"]
            if r["securityType"] not in ("Note", "Bond"):
                continue
            if not plazo.startswith(("10-Year", "20-Year", "30-Year")):
                continue
            a = r["announcementDate"][:10]
            assert "2016-01-01" <= a <= f <= "2024-12-31"
            tipo = "TIPS" if r["type"] == "TIPS" else "nominal"
            filas.append([f, a, plazo.split("-")[0], tipo])

with open("investigacion/flujo_anuncios_tesoro.csv", encoding="utf-8") as archivo:
    assert list(csv.reader(archivo)) == [["fecha", "anuncio", "plazo", "tipo"]] + sorted(filas)
assert len(filas) == len({r[0] for r in filas}) == 350
sesiones = mcal.get_calendar("NYSE").schedule("2016-01-01", "2024-12-31").index
distancias = Counter(sesiones.get_loc(f) - sesiones.get_loc(a) for f, a, *_ in filas)
assert distancias == {0: 2, 2: 14, 3: 52, 4: 110, 5: 139, 6: 33}
```

## Reserva Federal

[flujo_fomc.csv](flujo_fomc.csv) contiene el último día de cada reunión ordinaria celebrada y la URL de su comunicado. Se reconstruyó independientemente de las fechas del repositorio y se verificó contra **74 comunicados** de los índices anuales de la Fed. Pasan **71** tras excluir tres extraordinarios de marzo de 2020. En todas las fechas se usa el día civil de Washington.

- Para 2016 se cruzaron las ocho reuniones del [archivo histórico](https://www.federalreserve.gov/monetarypolicy/fomchistorical2016.htm) con el [índice de prensa de 2016](https://www.federalreserve.gov/newsevents/pressreleases/2016-press.htm). Es una verificación retrospectiva. El anuncio anual anterior al período queda fuera de la consulta.
- Para [2017](https://www.federalreserve.gov/newsevents/pressreleases/monetary20160628a.htm), [2018](https://www.federalreserve.gov/newsevents/pressreleases/monetary20170511b.htm), [2019](https://www.federalreserve.gov/newsevents/pressreleases/monetary20180525a.htm), [2020](https://www.federalreserve.gov/newsevents/pressreleases/monetary20190517a.htm), [2021](https://www.federalreserve.gov/newsevents/pressreleases/monetary20200702a.htm), [2022](https://www.federalreserve.gov/newsevents/pressreleases/monetary20210604a.htm), [2023](https://www.federalreserve.gov/newsevents/pressreleases/monetary20220624a.htm) y [2024](https://www.federalreserve.gov/newsevents/pressreleases/monetary20230623a.htm) se extrajeron las ocho reuniones del año de cada agenda tentativa publicada por la Fed el año anterior. Se tomó el segundo día y su mes, también en reuniones que cruzan el cambio de mes.
- El [archivo de 2020 de la Fed](https://www.federalreserve.gov/monetarypolicy/fomchistorical2020.htm) confirma que se canceló la reunión prevista para el 17–18 de marzo. Las reuniones extraordinarias del 2 y el 15 y la votación por escrito del 23 explican los comunicados del 3, 15 y 23 excluidos del CSV. El único año con siete reuniones ordinarias fue 2020.
- De las fechas de `salidas/fomc_verificadas.json` dentro del intervalo, las **66 confirmadas y 5 pendientes** coinciden exactamente con las 71 obtenidas. Los cinco comunicados pendientes se verificaron además de forma individual en la Fed el [2017-02-01](https://www.federalreserve.gov/newsevents/pressreleases/monetary20170201a.htm), [2017-11-01](https://www.federalreserve.gov/newsevents/pressreleases/monetary20171101a.htm), [2018-08-01](https://www.federalreserve.gov/newsevents/pressreleases/monetary20180801a.htm), [2023-02-01](https://www.federalreserve.gov/newsevents/pressreleases/monetary20230201a.htm) y [2023-11-01](https://www.federalreserve.gov/newsevents/pressreleases/monetary20231101a.htm). Todos caen en día 1. Usar solo las 66 confirmadas omitiría reuniones válidas.
- La fecha de cada comunicado comprueba que la decisión ocurrió. Para justificar una entrada previa hay que basarse en la programación conocida y aplicar los cambios anunciados antes de la orden. Esta comprobación por sí sola no demuestra rentabilidad.

### Comprobación contra los índices anuales de comunicados

```python
import csv
import html
import re
import urllib.request
from datetime import datetime

base = "https://www.federalreserve.gov/newsevents/pressreleases/"
fuentes = []
for y in range(2016, 2025):
    indice = str(y) + ("-press.htm" if y < 2020 else "-press-fomc.htm")
    req = urllib.request.Request(base + indice, headers={"User-Agent": "Mozilla/5.0 (PROBABLE Calendar Analysis)"})
    with urllib.request.urlopen(req, timeout=45) as r:
        pagina = r.read().decode("utf-8", errors="replace")
    enlaces = re.findall(r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', pagina, re.I | re.S)
    for url, titulo in enlaces:
        titulo = html.unescape(re.sub("<[^>]+>", "", titulo)).strip().lower()
        if "fomc statement" not in titulo or "monetary" + str(y) not in url:
            continue
        archivo = url.split("/")[-1]
        fecha = datetime.strptime(archivo, "monetary%Y%m%da.htm").date().isoformat()
        fuentes.append((fecha, base + archivo))
assert len(set(fuentes)) == 74
extra = {"2020-03-03", "2020-03-15", "2020-03-23"}
regulares = sorted(set(fila for fila in fuentes if fila[0] not in extra))
assert len(regulares) == 71
with open("investigacion/flujo_fomc.csv", encoding="utf-8") as archivo:
    assert list(csv.reader(archivo)) == [["fecha", "fuente"]] + [list(f) for f in regulares]
```
