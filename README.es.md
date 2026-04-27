# WhatsApp Bulk Sender

Aplicación de escritorio para enviar mensajes masivos de WhatsApp Web de forma automatizada, usando Python + Selenium + Brave Browser.

## Funcionalidades

- Interfaz gráfica simple (tkinter)
- Carga de números desde archivos `.txt` o `.csv` (un número por línea)
- Mensaje personalizable con soporte de múltiples líneas
- Demora configurable entre envíos (para evitar bloqueos)
- Formateo automático de números argentinos:
  - Agrega el prefijo de país (`54` por defecto)
  - Agrega el `9` para móviles (ej: `54 9 11 XXXX-XXXX`)
  - Elimina el `0` inicial del número local
- Límite horario configurable (zona horaria Argentina, UTC-3)
- Notificación automática al número configurado cuando se alcanza el límite horario
- Exportación de los números intentados a `.txt` al detenerse por hora límite
- Log en tiempo real con indicación de éxitos y fallos
- Barra de progreso

## Requisitos

- Python 3.10+
- [Brave Browser](https://brave.com/) instalado
- ChromeDriver compatible (Selenium Manager lo descarga automáticamente)

## Instalación

```bash
git clone https://github.com/tu-usuario/whatsapp-bulk-sender.git
cd whatsapp-bulk-sender
pip install -r requirements.txt
```

## Uso

```bash
python app.py
```

1. Seleccioná la ruta del ejecutable `brave.exe` (se detecta automáticamente si está en la ubicación por defecto)
2. Cargá un archivo `.txt` o `.csv` con los números de teléfono (uno por línea)
3. Escribí el mensaje a enviar
4. Configurá la demora entre mensajes y opciones de formato
5. Hacé clic en **Iniciar envío**
6. Escaneá el código QR en WhatsApp Web si es la primera vez

> La app usa un perfil de Brave separado (`WAppBot`) para no interferir con tu sesión principal.

## Formato del archivo de números

```
1112345678
9 11 2345-6789
+5491112345678
```

Se aceptan números con o sin prefijo de país, con espacios, guiones o paréntesis. El primer campo de cada línea es tomado como número (soporta CSV y TXT delimitado por `;`).

## Configuración

| Campo | Descripción | Default |
|---|---|---|
| Brave.exe | Ruta al ejecutable de Brave | Auto-detectado |
| Prefijo país | Código de país sin `+` | `54` (Argentina) |
| Demora entre envíos | Segundos de espera entre mensajes | `30` |
| Quitar 0 inicial | Elimina el 0 de números locales | Activado |
| Agregar 9 para móviles | Inserta el 9 entre país y área code | Activado |
| Hora máx. envío AR | Formato `HH:MM`, detiene el envío a esa hora | Vacío (sin límite) |

## Dependencias

```
selenium>=4.15.0
```

## Notas

- WhatsApp puede limitar o bloquear números que envíen mensajes masivos. Usá demoras razonables (30+ segundos).
- Esta herramienta es para uso personal/legítimo. Respetá los [Términos de Servicio de WhatsApp](https://www.whatsapp.com/legal/terms-of-service).
