# LAB-R12b · ataque a comprar la cripto que cae 15 % en 24 horas

Generado por `herramientas/labr12b.py`; el criterio se subió antes en `investigacion/LAB_R12b.md`. En pb por día con operaciones (100 pb = 1 %).

| prueba | operaciones | días | acierta | al azar | exceso | neto | p | cuenta partida: total | peor caída | peor operación | aguanta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| base (repite LAB-R12) | 918 | 215 | 67.1 % | 49.5 % | +294 | +319 | 0.0000 | +195 % | -18 % | -39 % |  |
| A1 entra 1 hora tarde | 916 | 215 | 64.8 % | 49.4 % | +189 | +211 | 0.0000 | +146 % | -20 % | -35 % | sí |
| A2 costo de 1 % | 918 | 215 | 67.1 % | 49.5 % | +224 | +249 | 0.0000 | +149 % | -20 % | -40 % | sí |
| A3 sin sus tres mejores meses | 751 | 191 | 66.2 % | 49.7 % | +285 | +310 | 0.0000 | +146 % | -13 % | -37 % | sí |
| A4 días en que bitcoin no cayó 10 % | 505 | 176 | 64.0 % | 49.8 % | +177 | +210 | 0.0026 | +86 % | -12 % | -39 % | sí |
| A5 dieciocho monedas nuevas | 984 | 288 | 65.1 % | 48.7 % | +272 | +311 | 0.0001 | +156 % | -23 % | -100 % | sí |
| A6 con caída de 12 % | 1666 | 400 | 63.6 % | 50.0 % | +205 | +225 | 0.0000 | +185 % | -33 % | -40 % | sí |
| A7 con caída de 18 % | 528 | 128 | 71.6 % | 49.6 % | +291 | +344 | 0.0000 | +160 % | -15 % | -39 % | sí |
| describe: entra 3 horas tarde | 906 | 216 | 65.2 % | 49.3 % | +159 | +186 | 0.0000 | +132 % | -21 % | -38 % |  |
| describe: sale a las 12 horas | 1294 | 228 | 63.0 % | 48.4 % | +199 | +201 | 0.0000 | +139 % | -22 % | -26 % |  |
| describe: sale a las 48 horas | 825 | 205 | 57.6 % | 47.7 % | +174 | +199 | 0.0004 | +101 % | -37 % | -43 % |  |
| describe: monedas nuevas, costo de 1 % | 984 | 288 | 65.1 % | 48.7 % | +202 | +241 | 0.0012 | +118 % | -26 % | -101 % |  |
| describe: solo ETH, LTC, XRP, BCH, LINK, DOGE, SOL y AVAX, costo de 1 % | 416 | 181 | 67.1 % | 48.9 % | +304 | +370 | 0.0000 | +152 % | -29 % | -45 % |  |

**AGUANTA** (7 de 7).

Monedas nuevas, exceso en pb (operaciones; peor operación en pb): AAVE: +407 (51; -2239) · ALGO: +290 (70; -3809) · ATOM: +401 (61; -2988) · AVAX: +263 (55; -3223) · BCH: +229 (37; -2073) · DASH: +358 (54; -2179) · DOGE: +361 (54; -2764) · DOT: +534 (33; -1086) · FIL: +125 (45; -2413) · FTT: -86 (43; -7140) · LINK: +415 (58; -4389) · LUNA: -45 (72; -9995) · MATIC: +247 (84; -5729) · SOL: +370 (50; -3724) · THETA: +290 (68; -4651) · UNI: +143 (46; -2060) · XTZ: +303 (52; -2641) · ZEC: +446 (51; -2012)

La cuenta partida reparte el capital por igual entre las monedas y no reinvierte. Se mide al cerrar cada operación: dentro de una operación la caída puede ser mayor.
