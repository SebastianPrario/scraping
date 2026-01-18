# Web Scraper - Miccios Cuenta Corriente

## Descripción
Script de automatización que descarga el PDF de la cuenta corriente desde Miccios, extrae los totales agrupados y guarda los datos en un archivo Excel con histórico de fechas.

## Características
- ✅ Descarga automática de PDFs autenticados
- ✅ Extrae línea "TOTALES AGRUPADOS" del PDF
- ✅ Guarda PDFs con nombre de fecha en carpeta `PDFs_Descargados`
- ✅ Almacena datos en Excel con histórico acumulativo
- ✅ Automatización con Windows Task Scheduler

## Requisitos
- Python 3.10+
- Librerías: `playwright`, `pdfplumber`, `pandas`

## Instalación
```bash
pip install playwright pdfplumber pandas python-dotenv
playwright install
```

## Configuración
1. Crear archivo `.env` con:
   ```
   LOGIN_URL=
   USERNAME=tu_usuario
   PASSWORD=tu_contraseña
   TARGET_URL=
   ```

2. Ejecutar manualmente:
   ```bash
   python scraper.py
   ```

## Automatización - Windows Task Scheduler

### Pasos para configurar:

1. **Abre Task Scheduler:**
   - Presiona `Win + R`
   - Escribe `taskschd.msc` y presiona Enter

2. **Crear nueva tarea:**
   - En el panel derecho → "Crear tarea básica"

3. **General:**
   - Nombre: `Scraper Viernes`
   - Descripción: `Ejecuta el scraper todos los viernes`
   - Marca: "Ejecutar tanto si el usuario inició sesión como si no"

4. **Trigger (Desencadenador):**
   - Click en "Nuevo..."
   - Selecciona: "Semanal"
   - Recurrencia: `1` semana
   - Día: Marca solo **"viernes"**
   - Hora: `09:00:00` (o la hora deseada)
   - Click "Aceptar"

5. **Acción:**
   - Click en "Nuevo..."
   - Acción: "Iniciar un programa"
   - Programa:
     ```
     C:\Users\sebas\AppData\Local\Programs\Python\Python314\python.exe
     ```
   - Argumentos:
     ```
     scraper.py
     ```
   - Iniciar en:
     ```
     C:\Repositorios Locales\scraping
     ```
   - Click "Aceptar"

6. **Finalizar:**
   - Click "Aceptar" en la ventana principal

## Estructura de archivos generados
```
Repositorios Locales/scraping/
├── scraper.py
├── .env
├── PDFs_Descargados/
│   └── saldos_2026-01-18.pdf
└── Reportes_Excel/
    └── reportes.xlsx (Hoja1: Fecha | Saldo Total | Saldo No Cancelado)
```

## Archivo Excel - Estructura
El archivo `reportes.xlsx` contiene:
| Fecha | Saldo Total | Saldo No Cancelado |
|-------|-------------|-------------------|
| 2026-01-18 | 5000.00 | 1000.00 |
| 2026-01-25 | 5500.00 | 1200.00 |

**Nota:** Cada ejecución agrega una nueva fila con los datos del día.

## Notas
- El script se ejecuta con navegador visible (`headless=False`)
- Espera 10 segundos antes de cerrar el navegador
- Los datos se acumulan en el Excel sin perder histórico
- Task Scheduler ejecutará el script automáticamente cada viernes a las 09:00