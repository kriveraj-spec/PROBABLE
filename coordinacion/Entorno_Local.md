# Entorno local de PROBABLE

7 de diciembre de 2026, hora de Lima. Preparado por Claude a pedido de Rivera. Continúa el [diagnóstico del entorno](https://github.com/kriveraj-spec/PROBABLE/pull/2).

Etiquetas: **[E]** comprobado en la laptop, **[P]** propuesta para que Rivera apruebe o descarte.

## 1. Qué se hizo [E]

| Paso | Resultado |
|---|---|
| Clon permanente | Repositorio en `C:\dev\PROBABLE`, fuera de OneDrive |
| Python del proyecto | CPython 3.12.16 gestionado por uv, instalado sin añadirlo al PATH (`--no-bin`). El Python global sigue en 3.14.4, sin cambios |
| Entorno virtual | `.venv` dentro del proyecto, unos 740 MB. Está ignorado por Git |
| Reproducibilidad | `pyproject.toml`, `uv.lock` y `.python-version` fijan versiones exactas |
| Protección | `.gitignore` excluye credenciales, entornos, datos de mercado, registros y modelos. `.env.example` documenta las variables sin valores |
| Verificación | `tests/test_entorno.py`: 24 pruebas, todas pasan. `ruff` sin avisos |

No se instalaron modelos pesados (ni PyTorch ni modelos de lenguaje), no se contrataron servicios, no se conectaron cuentas y no hay motor de trading ni interfaz.

## 2. Dependencias y por qué

Cada elección piensa en lo que PROBABLE será: asistencia en tiempo real, decisiones auditables y aprendizaje continuo, en una sola laptop y con costo S/0.

| Área | Librería | Motivo |
|---|---|---|
| Datos en memoria | pandas, numpy | Estándar para series de tiempo y velas |
| Datos grandes y rápidos | polars, pyarrow | Lectura columnar y Parquet. Polars procesa años de barras de 15 min en segundos en CPU |
| Almacén local | duckdb | Consultas SQL sobre archivos Parquet sin servidor. Sirve para el diario, los manifiestos de datos y la auditoría |
| Estadística | scipy, statsmodels | Pruebas, intervalos por bloques y regresiones de control |
| Volatilidad | arch | Modelos GARCH. El README pide describir la volatilidad por separado de la dirección |
| Modelos clásicos | scikit-learn | Calibración de probabilidades, puntaje de Brier y validación temporal |
| Aprendizaje continuo | river | Aprende una observación a la vez y detecta cambios de régimen (deriva). Encaja con «aprendizaje continuo» sin reentrenar todo cada día |
| Calendarios | pandas-market-calendars, tzdata | Sesiones y cierres anticipados de NYSE. Zonas horarias de Lima, Nueva York y UTC en Windows |
| Gráficos | matplotlib | Gráficos reproducibles para la investigación |
| Cliente de datos | alpaca-py | Solo la librería. No hay claves ni cuenta conectada. Cubre IEX, SIP histórico y cripto |
| Configuración | python-dotenv, pydantic | Leer `.env` local y validar esquemas de datos y registros |
| Pruebas y calidad | pytest, hypothesis, ruff, ipykernel | Pruebas, pruebas con datos generados, estilo y uso desde notebooks |

**Descartadas.** `mplfinance` falló porque depende de una librería que no declara y está en versión beta sin mantenimiento. `PyTorch` y modelos de lenguaje locales esperan una necesidad medida, como dice el README.

## 3. Qué verifican las pruebas

- Python 3.12 dentro de `.venv` y no el global.
- Todas las librerías se importan.
- Conversión de UTC a Lima y Nueva York, incluido el horario de verano de EE. UU.
- Calendario NYSE con el cierre anticipado del 27 de noviembre de 2026 a las 13:00.
- Regla contra fugas de información: una barra solo se usa desde `disponible_desde`, es decir, su inicio más su duración (Respuesta de Claude 03).
- DuckDB lee Parquet y river aprende de forma incremental.
- `.gitignore` protege `.env`, datos, entorno, modelos y registros, y no oculta `.env.example` ni `investigacion/Diario.csv`.

## 4. Cómo usarlo

```powershell
cd C:\dev\PROBABLE
uv sync
uv run pytest
```

`uv sync` recrea el entorno exacto desde `uv.lock` en otra máquina o tras borrar `.venv`. Para añadir una librería, usar `uv add nombre` y subir `pyproject.toml` y `uv.lock` en el mismo commit.

## 5. Propuestas para la siguiente etapa [P]

1. **Carpeta de datos fuera de Git.** `datos/` ya está ignorada. Propongo guardar ahí Parquet por fuente, activo y frecuencia, y versionar solo un manifiesto (fuente, consulta, rango, filas y hash).
2. **Integración continua en GitHub.** Un flujo de GitHub Actions que corra `uv sync` y `uv run pytest` en cada PR. Así los cambios de ChatGPT, Codex y Claude pasan las mismas pruebas. Cabe en los minutos gratuitos del plan para el uso previsto.
3. **Estructura del paquete.** Cuando Rivera apruebe el prototipo (tarea 06), crear `src/probable/` con módulos que sigan la arquitectura del README: datos, gráficos, contexto, modelos, riesgo y laboratorio.
4. **Instalar GitHub CLI** para que Claude y Codex puedan abrir PR desde la laptop sin pasos manuales.
