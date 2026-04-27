# WhatsApp Bulk Sender

Desktop app to send bulk WhatsApp messages automatically via WhatsApp Web, built with Python + Selenium + Brave Browser.

## Features

- Simple GUI (tkinter)
- Load phone numbers from `.txt` or `.csv` files (one number per line)
- Multi-line custom message support
- Configurable delay between sends (to avoid bans)
- Automatic Argentine phone number formatting:
  - Prepends country code (`54` by default)
  - Inserts `9` for mobile numbers (e.g. `54 9 11 XXXX-XXXX`)
  - Strips leading `0` from local numbers
- Configurable time limit (Argentina timezone, UTC-3)
- Auto-notification to a configured number when the time limit is reached
- Exports attempted numbers to `.txt` when stopped by time limit
- Real-time log with success/failure indicators
- Progress bar

## Requirements

- Python 3.10+
- [Brave Browser](https://brave.com/) installed
- ChromeDriver (auto-downloaded by Selenium Manager)

## Installation

```bash
git clone https://github.com/your-username/whatsapp-bulk-sender.git
cd whatsapp-bulk-sender
pip install -r requirements.txt
```

## Usage

```bash
python app.py
```

1. Select the `brave.exe` path (auto-detected if installed in the default location)
2. Load a `.txt` or `.csv` file with phone numbers (one per line)
3. Write the message to send
4. Set the delay between messages and number formatting options
5. Click **Iniciar envío** (Start sending)
6. Scan the QR code in WhatsApp Web if it's your first time

> The app uses a separate Brave profile (`WAppBot`) so it doesn't interfere with your main browser session.

## Phone Number File Format

```
1112345678
9 11 2345-6789
+5491112345678
```

Numbers with or without country code are accepted. Spaces, dashes, and parentheses are stripped automatically. Supports CSV and semicolon-delimited TXT — only the first field per line is used.

## Configuration

| Field | Description | Default |
|---|---|---|
| Brave.exe | Path to the Brave executable | Auto-detected |
| Country prefix | Country code without `+` | `54` (Argentina) |
| Delay between sends | Seconds to wait between messages | `30` |
| Strip leading zero | Removes leading `0` from local numbers | Enabled |
| Add 9 for mobiles | Inserts `9` between country code and area code | Enabled |
| Max send time AR | Format `HH:MM` — stops sending after this hour | Empty (no limit) |

## Dependencies

```
selenium>=4.15.0
```

## Notes

- WhatsApp may limit or ban numbers that send bulk messages. Use reasonable delays (30+ seconds recommended).
- This tool is intended for personal/legitimate use. Please respect [WhatsApp's Terms of Service](https://www.whatsapp.com/legal/terms-of-service).

---

## Español

> Para la versión en español de este README, ver [README.es.md](README.es.md).
