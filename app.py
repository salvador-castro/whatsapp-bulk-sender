import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import time
import urllib.parse
import os
import re
from datetime import datetime, timezone, timedelta

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


BRAVE_DEFAULT = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
BRAVE_DEFAULT_ALT = (
    r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe"
)
NOTIFY_NUMBER = "5491132804729"
AR_TZ = timezone(timedelta(hours=-3))


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Enviar WhatsApp Masivo")
        self.root.geometry("760x680")
        self.root.resizable(True, True)

        self.driver = None
        self.numbers: list[str] = []
        self.failed: list[str] = []
        self.attempted: list[str] = []
        self.last_attempted: str = ""
        self.running = False

        self._build_ui()

    # ── UI ──────────────────────────────────────────────────────────────────

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Config
        cfg = ttk.LabelFrame(main, text="Configuración", padding=8)
        cfg.pack(fill=tk.X, pady=(0, 8))
        cfg.columnconfigure(1, weight=1)

        ttk.Label(cfg, text="Brave.exe:").grid(
            row=0, column=0, sticky=tk.W, padx=(0, 5)
        )
        brave_default = (
            BRAVE_DEFAULT if os.path.exists(BRAVE_DEFAULT) else BRAVE_DEFAULT_ALT
        )
        self.brave_var = tk.StringVar(value=brave_default)
        ttk.Entry(cfg, textvariable=self.brave_var).grid(
            row=0, column=1, sticky=tk.EW, padx=(0, 5)
        )
        ttk.Button(cfg, text="...", width=3, command=self._browse_brave).grid(
            row=0, column=2
        )

        ttk.Label(cfg, text="Prefijo país (sin +):").grid(
            row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(6, 0)
        )
        self.country_var = tk.StringVar(value="54")
        ttk.Entry(cfg, textvariable=self.country_var, width=10).grid(
            row=1, column=1, sticky=tk.W, pady=(6, 0)
        )

        ttk.Label(cfg, text="Demora entre envíos (seg):").grid(
            row=2, column=0, sticky=tk.W, padx=(0, 5), pady=(6, 0)
        )
        self.delay_var = tk.StringVar(value="30")
        ttk.Entry(cfg, textvariable=self.delay_var, width=10).grid(
            row=2, column=1, sticky=tk.W, pady=(6, 0)
        )

        self.strip_zero_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            cfg,
            text='Quitar 0 inicial del número (ej: "011..." → "11...")',
            variable=self.strip_zero_var,
        ).grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(6, 0))
        self.add_nine_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            cfg,
            text="Agregar 9 para móviles Argentina (ej: 54 + 9 + 11...)",
            variable=self.add_nine_var,
        ).grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=(2, 0))

        ttk.Label(cfg, text="Hora máx. envío AR (HH:MM):").grid(
            row=5, column=0, sticky=tk.W, padx=(0, 5), pady=(6, 0)
        )
        self.max_time_var = tk.StringVar(value="")
        ttk.Entry(cfg, textvariable=self.max_time_var, width=10).grid(
            row=5, column=1, sticky=tk.W, pady=(6, 0)
        )
        ttk.Label(cfg, text="(vacío = sin límite)").grid(
            row=5, column=2, sticky=tk.W, pady=(6, 0)
        )

        # Numbers
        nums = ttk.LabelFrame(main, text="Archivo de números", padding=8)
        nums.pack(fill=tk.X, pady=(0, 8))
        nums.columnconfigure(0, weight=1)

        row = ttk.Frame(nums)
        row.pack(fill=tk.X)
        self.file_var = tk.StringVar()
        ttk.Entry(row, textvariable=self.file_var, state="readonly").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5)
        )
        ttk.Button(row, text="Cargar archivo", command=self._load_file).pack(
            side=tk.LEFT
        )

        self.count_lbl = ttk.Label(
            nums, text="Sin cargar  (TXT o CSV, un número por línea)"
        )
        self.count_lbl.pack(anchor=tk.W, pady=(4, 0))

        # Message
        msg_frame = ttk.LabelFrame(main, text="Mensaje", padding=8)
        msg_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        self.message_txt = scrolledtext.ScrolledText(msg_frame, height=6, wrap=tk.WORD)
        self.message_txt.pack(fill=tk.BOTH, expand=True)

        # Controls
        ctrl = ttk.Frame(main)
        ctrl.pack(fill=tk.X, pady=(0, 8))
        self.start_btn = ttk.Button(ctrl, text="Iniciar envío", command=self._start)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.stop_btn = ttk.Button(
            ctrl, text="Detener", command=self._stop, state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.status_lbl = ttk.Label(ctrl, text="")
        self.status_lbl.pack(side=tk.LEFT)
        self.prog_var = tk.DoubleVar()
        ttk.Progressbar(ctrl, variable=self.prog_var, maximum=100).pack(
            side=tk.RIGHT, fill=tk.X, expand=True
        )

        # Log
        log_frame = ttk.LabelFrame(main, text="Log", padding=8)
        log_frame.pack(fill=tk.BOTH, expand=True)
        self.log = scrolledtext.ScrolledText(
            log_frame, height=9, state=tk.DISABLED, wrap=tk.WORD
        )
        self.log.pack(fill=tk.BOTH, expand=True)
        self.log.tag_configure("ok", foreground="#007700")
        self.log.tag_configure("err", foreground="#cc0000")
        self.log.tag_configure("info", foreground="#0044cc")

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _browse_brave(self):
        path = filedialog.askopenfilename(
            title="Seleccionar brave.exe",
            filetypes=[("Ejecutable", "*.exe"), ("Todos", "*.*")],
        )
        if path:
            self.brave_var.set(path)

    def _load_file(self):
        path = filedialog.askopenfilename(
            title="Cargar números",
            filetypes=[("Texto", "*.txt"), ("CSV", "*.csv"), ("Todos", "*.*")],
        )
        if not path:
            return
        numbers = []
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    raw = line.strip().split(",")[0].split(";")[0].strip()
                    cleaned = re.sub(r"[^\d+]", "", raw)
                    if cleaned:
                        numbers.append(cleaned)
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo leer el archivo:\n{exc}")
            return
        self.numbers = numbers
        self.file_var.set(path)
        self.count_lbl.config(text=f"{len(numbers)} números cargados")
        self._log(
            f"Cargados {len(numbers)} números desde {os.path.basename(path)}", "info"
        )

    def _log(self, msg: str, tag: str = ""):
        def _write():
            self.log.config(state=tk.NORMAL)
            self.log.insert(tk.END, msg + "\n", tag)
            self.log.see(tk.END)
            self.log.config(state=tk.DISABLED)

        self.root.after(0, _write)

    def _set_status(self, text: str):
        self.root.after(0, lambda: self.status_lbl.config(text=text))

    # ── Actions ─────────────────────────────────────────────────────────────

    def _start(self):
        if not self.numbers:
            messagebox.showwarning(
                "Advertencia", "Cargá un archivo con números primero."
            )
            return
        msg = self.message_txt.get("1.0", tk.END).strip()
        if not msg:
            messagebox.showwarning("Advertencia", "Escribí el mensaje a enviar.")
            return
        self.running = True
        self.failed = []
        self.attempted = []
        self.last_attempted = ""
        self.prog_var.set(0)
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        threading.Thread(target=self._run, args=(msg,), daemon=True).start()

    def _stop(self):
        self.running = False
        self._log("Deteniendo después del envío actual...", "info")

    # ── Sending logic ────────────────────────────────────────────────────────

    def _run(self, message: str):
        try:
            self._init_driver()
        except Exception as exc:
            self._log(f"Error al abrir Brave: {exc}", "err")
            self._finish()
            return

        # Navigate to WhatsApp Web and wait for it to be ready
        self._log(
            "Abriendo WhatsApp Web... Escaneá el QR si es la primera vez (máx 60 seg).",
            "info",
        )
        self.driver.get("https://web.whatsapp.com/")
        if not self._wait_for_ready():
            self._log("WhatsApp Web no cargó. Verificá la sesión.", "err")
            self._finish()
            return

        self._log("WhatsApp listo. Comenzando envíos.", "ok")

        country = re.sub(r"[^\d]", "", self.country_var.get())
        try:
            delay = float(self.delay_var.get())
        except ValueError:
            delay = 12

        total = len(self.numbers)
        stopped_by_time = False
        for i, raw_number in enumerate(self.numbers):
            if not self.running:
                break

            if not self._within_time_limit():
                self._log("Hora límite alcanzada. Envío detenido.", "info")
                stopped_by_time = True
                break

            full = self._build_number(raw_number, country)
            self.last_attempted = full
            self.attempted.append(full)
            self._set_status(f"[{i+1}/{total}] {full}")
            self._log(f"[{i+1}/{total}] Enviando a {full}...")

            try:
                sent = self._send_message(full, message)
            except Exception as exc:
                self._log(f"  ✗ Error inesperado en {full}: {exc}", "err")
                sent = False

            if sent:
                self._log(f"  ✓ Enviado a {full}", "ok")
            else:
                self._log(f"  ✗ Falló {full} (sin WhatsApp o número inválido)", "err")
                self.failed.append(full)

            self.root.after(0, lambda v=(i + 1) / total * 100: self.prog_var.set(v))

            if i < total - 1 and self.running:
                time.sleep(delay)

        if stopped_by_time:
            if self.last_attempted and self.driver:
                notify_msg = f"ultimo wpp enviado a {self.last_attempted}"
                try:
                    self._send_message(NOTIFY_NUMBER, notify_msg)
                    self._log(f"Notificación enviada a {NOTIFY_NUMBER}", "ok")
                except Exception as exc:
                    self._log(f"Error al enviar notificación: {exc}", "err")

            if self.attempted:
                self._export_attempted()

        self._finish()

    def _within_time_limit(self) -> bool:
        max_str = self.max_time_var.get().strip()
        if not max_str:
            return True
        try:
            h, m = map(int, max_str.split(":"))
        except ValueError:
            return True
        now = datetime.now(AR_TZ)
        return (now.hour, now.minute) <= (h, m)

    def _export_attempted(self):
        ts = datetime.now(AR_TZ).strftime("%Y%m%d_%H%M%S")
        base_dir = os.path.dirname(self.file_var.get()) if self.file_var.get() else "."
        path = os.path.join(base_dir, f"envios_{ts}.txt")
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(self.attempted))
            self._log(f"Exportados {len(self.attempted)} números → {path}", "ok")
        except Exception as exc:
            self._log(f"Error al exportar TXT: {exc}", "err")

    def _build_number(self, raw: str, country: str) -> str:
        digits = re.sub(r"[^\d]", "", raw)

        # Already has country code (starts with + or is very long)
        if raw.startswith("+") or (not country and len(digits) > 10):
            return digits

        # Strip leading trunk zero (e.g. "011..." → "11...")
        if self.strip_zero_var.get() and digits.startswith("0"):
            digits = digits[1:]

        # Insert 9 for Argentine mobile numbers between country code and area code
        nine = "9" if self.add_nine_var.get() else ""
        return country + nine + digits

    def _wait_for_ready(self) -> bool:
        try:
            # Wait until the left chat panel appears (means logged in and loaded)
            WebDriverWait(self.driver, 60).until(
                EC.presence_of_element_located(
                    (By.XPATH, '//*[@id="side"] | //div[@data-testid="chat-list"]')
                )
            )
            return True
        except TimeoutException:
            return False

    def _send_message(self, number: str, message: str) -> bool:
        from selenium.webdriver.common.keys import Keys

        encoded = urllib.parse.quote(message)
        url = f"https://web.whatsapp.com/send?phone={number}&text={encoded}"
        self.driver.get(url)

        wait = WebDriverWait(self.driver, 25)

        # Wait for either the message input box (valid number) or an error popup
        INPUT_XPATHS = (
            '//div[@data-testid="conversation-compose-box-input"]',
            '//div[@contenteditable="true" and @data-tab="10"]',
            '//div[@contenteditable="true" and @title="Type a message"]',
            '//div[@contenteditable="true" and @title="Escribe un mensaje"]',
        )
        POPUP_XPATH = (
            '//div[@data-animate-modal-popup="true"]'
            ' | //div[@role="dialog"]'
            ' | //div[contains(@class,"popup-contents")]'
        )

        input_box = None
        try:
            input_box = wait.until(
                EC.any_of(
                    *[
                        EC.presence_of_element_located((By.XPATH, x))
                        for x in INPUT_XPATHS
                    ]
                )
            )
        except TimeoutException:
            # Check whether an error popup appeared instead
            try:
                popup = self.driver.find_element(By.XPATH, POPUP_XPATH)
                self._dismiss_popup(popup)
            except Exception:
                pass
            return False

        # Double-check it's really the input box and not a popup
        if (
            input_box.get_attribute("data-animate-modal-popup")
            or input_box.get_attribute("role") == "dialog"
        ):
            self._dismiss_popup(input_box)
            return False

        # Small pause so WhatsApp fully populates the text from the URL param
        time.sleep(1.5)

        # Check again for a popup that may have appeared after page settled
        try:
            popup = self.driver.find_element(By.XPATH, POPUP_XPATH)
            self._dismiss_popup(popup)
            return False
        except Exception:
            pass

        # Click the box and press Enter to send
        try:
            input_box.click()
            time.sleep(0.4)
            input_box.send_keys(Keys.ENTER)
            time.sleep(2)
            return True
        except Exception:
            return False

    def _dismiss_popup(self, element):
        try:
            btn = element.find_element(By.XPATH, './/div[@role="button"] | .//button')
            btn.click()
        except Exception:
            pass

    def _init_driver(self):
        opts = Options()
        opts.binary_location = self.brave_var.get()
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        # Separate profile so it doesn't conflict with the open Brave window
        local = os.environ.get(
            "LOCALAPPDATA", os.path.expanduser("~") + "/AppData/Local"
        )
        profile = os.path.join(
            local, "BraveSoftware", "Brave-Browser", "User Data", "WAppBot"
        )
        opts.add_argument(f"--user-data-dir={profile}")
        # Selenium Manager auto-downloads the right ChromeDriver
        self.driver = webdriver.Chrome(options=opts)

    def _finish(self):
        self.running = False
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None

        def _ui():
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.status_lbl.config(text="")

            if self.failed:
                self._log("\n━━ NÚMEROS CON PROBLEMAS ━━", "err")
                for n in self.failed:
                    self._log(f"  {n}", "err")
                self._log(f"Total fallidos: {len(self.failed)}", "err")
                messagebox.showwarning(
                    "Envío finalizado con errores",
                    f"{len(self.failed)} número(s) no recibieron el mensaje:\n\n"
                    + "\n".join(self.failed),
                )
            else:
                self._log("\nTodos los mensajes enviados correctamente.", "ok")
                messagebox.showinfo("Listo", "Todos los mensajes fueron enviados.")

        self.root.after(0, _ui)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
