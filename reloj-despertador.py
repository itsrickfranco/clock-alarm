import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox
from datetime import datetime
import threading
import random
import webbrowser
import os


# =============================================================
# CONSTANTES
# =============================================================
ARCHIVO_URLS = "urls_alarma.txt"

COLOR_FONDO     = "#0a0a0f"
COLOR_PANEL     = "#111118"
COLOR_DISPLAY   = "#0d1117"
COLOR_ACENTO    = "#00d4ff"
COLOR_ACENTO2   = "#ff6b35"
COLOR_TEXTO     = "#e0e8f0"
COLOR_TEXTO_DIM = "#5a6a7a"
COLOR_VERDE     = "#00ff88"
COLOR_ROJO      = "#ff3355"
COLOR_SEPARADOR = "#1a2030"


# =============================================================
# FUNCIÓN: leer_urls
# =============================================================
def leer_urls(ruta_archivo):
    """
    Lee el archivo de URLs y devuelve una lista con las URLs válidas.
    Ignora líneas vacías y comentarios (líneas que empiezan con #).
    """
    urls = []
    if not os.path.exists(ruta_archivo):
        return urls
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if linea and not linea.startswith("#"):
                    urls.append(linea)
    except Exception as error:
        print(f"Error al leer el archivo: {error}")
    return urls


# =============================================================
# CLASE PRINCIPAL: RelojDespertador
# =============================================================
class RelojDespertador:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Reloj Despertador - YouTube")
        self.ventana.geometry("640x700")
        self.ventana.minsize(480, 400)       # Tamaño mínimo para que no quede ilegible
        self.ventana.resizable(True, True)
        self.ventana.configure(bg=COLOR_FONDO)

        self.alarma_activa  = False
        self.hora_alarma    = None
        self.hilo_alarma    = None
        self.alarma_sonando = False

        self.var_hora    = tk.StringVar(value="07")
        self.var_minuto  = tk.StringVar(value="00")
        self.var_segundo = tk.StringVar(value="00")

        self._construir_interfaz()
        self._actualizar_reloj()


    # ----------------------------------------------------------
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ----------------------------------------------------------
    def _construir_interfaz(self):
        """
        La ventana usa el patrón Canvas + Scrollbar para ser desplazable.
        Todo el contenido va dentro de un Frame interior al Canvas.
        Cuando la ventana cambia de tamaño, el Canvas actualiza el ancho
        del Frame interior para que el contenido se estire correctamente.
        """

        # ── SCROLLBAR VERTICAL ────────────────────────────────
        # La scrollbar va directamente en la ventana, fuera del canvas
        self.scrollbar = tk.Scrollbar(self.ventana, orient="vertical")
        self.scrollbar.pack(side="right", fill="y")

        # ── CANVAS PRINCIPAL ──────────────────────────────────
        # El canvas ocupa todo el espacio restante y conecta con la scrollbar
        self.canvas = tk.Canvas(
            self.ventana,
            bg=COLOR_FONDO,
            highlightthickness=0,
            yscrollcommand=self.scrollbar.set
        )
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.config(command=self.canvas.yview)

        # ── FRAME INTERIOR ────────────────────────────────────
        # Todo el contenido de la app vive dentro de este frame
        # que está embebido en el canvas
        self.frame_interior = tk.Frame(self.canvas, bg=COLOR_FONDO)

        # create_window() coloca el frame dentro del canvas
        # anchor="nw" = esquina superior izquierda
        self.id_ventana = self.canvas.create_window(
            (0, 0),
            window=self.frame_interior,
            anchor="nw"
        )

        # Cada vez que el frame interior cambia de tamaño (porque se añade
        # contenido), actualizamos el scrollregion del canvas para que la
        # scrollbar sepa cuánto contenido hay en total
        self.frame_interior.bind("<Configure>", self._actualizar_scrollregion)

        # Cada vez que el canvas cambia de tamaño (el usuario redimensiona
        # la ventana), ajustamos el ancho del frame interior al ancho del canvas
        # Esto hace que el contenido se estire horizontalmente
        self.canvas.bind("<Configure>", self._ajustar_ancho_frame)

        # Scroll con la rueda del ratón
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        # Linux usa Button-4 y Button-5 para la rueda
        self.canvas.bind_all("<Button-4>",
            lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>",
            lambda e: self.canvas.yview_scroll(1, "units"))

        # ── CONSTRUIR CONTENIDO DENTRO DEL FRAME INTERIOR ────
        self._construir_contenido()


    def _actualizar_scrollregion(self, event=None):
        """
        Actualiza el scrollregion del canvas cuando cambia el tamaño
        del frame interior. Esto permite que la scrollbar funcione
        correctamente con todo el contenido.
        """
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))


    def _ajustar_ancho_frame(self, event):
        """
        Ajusta el ancho del frame interior al ancho actual del canvas.
        Así cuando el usuario ensancha la ventana, el contenido también
        se ensancha en lugar de quedar pegado a la izquierda.
        """
        self.canvas.itemconfig(self.id_ventana, width=event.width)


    def _construir_contenido(self):
        """
        Coloca todos los widgets dentro de self.frame_interior.
        Usamos fill="x" en todos los elementos para que se adapten
        al ancho disponible cuando la ventana cambia de tamaño.
        """
        f = self.frame_interior   # Alias corto para legibilidad

        # ── CABECERA ──────────────────────────────────────────
        frame_cab = tk.Frame(f, bg=COLOR_FONDO)
        frame_cab.pack(fill="x", padx=24, pady=(24, 0))

        tk.Label(
            frame_cab,
            text="[~]  RELOJ DESPERTADOR",
            font=tkfont.Font(family="Courier", size=14, weight="bold"),
            bg=COLOR_FONDO, fg=COLOR_ACENTO
        ).pack(side="left")

        tk.Label(
            frame_cab,
            text=">> YouTube",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM
        ).pack(side="right")

        tk.Frame(f, bg=COLOR_SEPARADOR, height=1).pack(fill="x", padx=24, pady=(10, 0))

        # ── DISPLAY DEL RELOJ ─────────────────────────────────
        # fill="x" + expand para que se estire con la ventana
        frame_display = tk.Frame(f, bg=COLOR_DISPLAY)
        frame_display.pack(fill="x", padx=24, pady=(18, 0))

        self.lbl_hora_actual = tk.Label(
            frame_display,
            text="00:00:00",
            font=tkfont.Font(family="Courier", size=52, weight="bold"),
            bg=COLOR_DISPLAY, fg=COLOR_ACENTO,
            pady=16
        )
        # expand=True centra el reloj horizontalmente al estirar la ventana
        self.lbl_hora_actual.pack(expand=True)

        self.lbl_fecha = tk.Label(
            frame_display,
            text="",
            font=tkfont.Font(family="Courier", size=11),
            bg=COLOR_DISPLAY, fg=COLOR_TEXTO_DIM
        )
        self.lbl_fecha.pack(expand=True, pady=(0, 12))

        # ── CONFIGURACIÓN DE ALARMA ───────────────────────────
        tk.Frame(f, bg=COLOR_SEPARADOR, height=1).pack(fill="x", padx=24, pady=(18, 0))

        tk.Label(
            f,
            text="--- CONFIGURAR ALARMA ---",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM
        ).pack(pady=(12, 8))

        frame_tiempo = tk.Frame(f, bg=COLOR_FONDO)
        frame_tiempo.pack()

        estilo_entry = {
            "font":             tkfont.Font(family="Courier", size=28, weight="bold"),
            "bg":               COLOR_PANEL,
            "fg":               COLOR_TEXTO,
            "insertbackground": COLOR_ACENTO,
            "relief":           "flat",
            "bd":               0,
            "width":            2,
            "justify":          "center"
        }

        tk.Label(frame_tiempo, text="HH",
                 font=tkfont.Font(family="Courier", size=9),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM).grid(row=0, column=0)
        self.entry_hora = tk.Entry(frame_tiempo, textvariable=self.var_hora, **estilo_entry)
        self.entry_hora.grid(row=1, column=0, padx=4, ipady=10)

        tk.Label(frame_tiempo, text=":",
                 font=tkfont.Font(family="Courier", size=28, weight="bold"),
                 bg=COLOR_FONDO, fg=COLOR_ACENTO).grid(row=1, column=1)

        tk.Label(frame_tiempo, text="MM",
                 font=tkfont.Font(family="Courier", size=9),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM).grid(row=0, column=2)
        self.entry_minuto = tk.Entry(frame_tiempo, textvariable=self.var_minuto, **estilo_entry)
        self.entry_minuto.grid(row=1, column=2, padx=4, ipady=10)

        tk.Label(frame_tiempo, text=":",
                 font=tkfont.Font(family="Courier", size=28, weight="bold"),
                 bg=COLOR_FONDO, fg=COLOR_ACENTO).grid(row=1, column=3)

        tk.Label(frame_tiempo, text="SS",
                 font=tkfont.Font(family="Courier", size=9),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM).grid(row=0, column=4)
        self.entry_segundo = tk.Entry(frame_tiempo, textvariable=self.var_segundo, **estilo_entry)
        self.entry_segundo.grid(row=1, column=4, padx=4, ipady=10)

        # Botones de ajuste rápido
        frame_ajuste = tk.Frame(f, bg=COLOR_FONDO)
        frame_ajuste.pack(pady=(12, 0))

        for texto, minutos in [("+5 min", 5), ("+10 min", 10), ("+30 min", 30), ("+1 hora", 60)]:
            tk.Button(
                frame_ajuste,
                text=texto,
                font=tkfont.Font(family="Courier", size=9),
                bg=COLOR_PANEL, fg=COLOR_TEXTO_DIM,
                activebackground=COLOR_SEPARADOR,
                activeforeground=COLOR_TEXTO,
                relief="flat",
                padx=8, pady=4,
                cursor="hand2",
                command=lambda m=minutos: self._ajuste_rapido(m)
            ).pack(side="left", padx=3)

        # Botón principal — fill="x" + padx para que se estire con la ventana
        self.btn_alarma = tk.Button(
            f,
            text=">>  ACTIVAR ALARMA",
            font=tkfont.Font(family="Courier", size=13, weight="bold"),
            bg=COLOR_VERDE, fg=COLOR_FONDO,
            activebackground="#00cc6a",
            activeforeground=COLOR_FONDO,
            relief="flat",
            pady=14,
            cursor="hand2",
            command=self._toggle_alarma
        )
        self.btn_alarma.pack(fill="x", padx=24, pady=(18, 0))

        self.lbl_estado_alarma = tk.Label(
            f,
            text="Sin alarma configurada",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM
        )
        self.lbl_estado_alarma.pack(pady=(10, 0))

        self.lbl_countdown = tk.Label(
            f,
            text="",
            font=tkfont.Font(family="Courier", size=12, weight="bold"),
            bg=COLOR_FONDO, fg=COLOR_ACENTO2
        )
        self.lbl_countdown.pack(pady=(4, 0))

        # ── SECCIÓN DE URLs ───────────────────────────────────
        tk.Frame(f, bg=COLOR_SEPARADOR, height=1).pack(fill="x", padx=24, pady=(20, 0))

        frame_urls_cab = tk.Frame(f, bg=COLOR_FONDO)
        frame_urls_cab.pack(fill="x", padx=24, pady=(10, 6))

        tk.Label(
            frame_urls_cab,
            text="--- URLS DE YOUTUBE ---",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM
        ).pack(side="left")

        tk.Button(
            frame_urls_cab,
            text="[Recargar]",
            font=tkfont.Font(family="Courier", size=9),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM,
            activebackground=COLOR_PANEL,
            relief="flat",
            cursor="hand2",
            command=self._recargar_urls
        ).pack(side="right")

        # Lista de URLs con su propia scrollbar interna
        frame_urls = tk.Frame(f, bg=COLOR_FONDO)
        frame_urls.pack(fill="x", padx=24)

        scroll_urls = tk.Scrollbar(frame_urls)
        scroll_urls.pack(side="right", fill="y")

        self.lista_urls = tk.Text(
            frame_urls,
            height=5,
            font=tkfont.Font(family="Courier", size=9),
            bg=COLOR_PANEL, fg=COLOR_ACENTO,
            relief="flat",
            bd=0,
            padx=10, pady=6,
            state="disabled",
            yscrollcommand=scroll_urls.set,
            wrap="none"   # Sin wrap para que las URLs largas tengan scroll horizontal
        )
        self.lista_urls.pack(fill="x")
        scroll_urls.config(command=self.lista_urls.yview)

        self.lista_urls.tag_configure("url",      foreground=COLOR_ACENTO)
        self.lista_urls.tag_configure("contador", foreground=COLOR_TEXTO_DIM)
        self.lista_urls.tag_configure("vacio",    foreground=COLOR_ROJO)

        self._recargar_urls()

        tk.Label(
            f,
            text=f"Archivo: {ARCHIVO_URLS}  |  Misma carpeta que el script",
            font=tkfont.Font(family="Courier", size=8),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM
        ).pack(pady=(8, 20))


    # ----------------------------------------------------------
    # RELOJ DIGITAL
    # ----------------------------------------------------------
    def _actualizar_reloj(self):
        """
        Actualiza el display del reloj cada segundo.
        after(1000) programa su propia re-ejecución sin bloquear la GUI.
        """
        ahora     = datetime.now()
        hora_str  = ahora.strftime("%H:%M:%S")
        fecha_str = ahora.strftime("%A, %d de %B de %Y").capitalize()

        self.lbl_hora_actual.config(text=hora_str)
        self.lbl_fecha.config(text=fecha_str)

        if self.alarma_activa and self.hora_alarma:
            self._actualizar_countdown(ahora)

        self.ventana.after(1000, self._actualizar_reloj)


    def _actualizar_countdown(self, ahora):
        """Calcula y muestra el tiempo restante hasta la alarma."""
        from datetime import timedelta
        alarma_dt = ahora.replace(
            hour=self.hora_alarma.hour,
            minute=self.hora_alarma.minute,
            second=self.hora_alarma.second,
            microsecond=0
        )
        if alarma_dt <= ahora:
            alarma_dt += timedelta(days=1)

        diferencia     = alarma_dt - ahora
        total_segundos = int(diferencia.total_seconds())
        horas          = total_segundos // 3600
        minutos        = (total_segundos % 3600) // 60
        segundos       = total_segundos % 60

        self.lbl_countdown.config(
            text=f"[T-] {horas:02d}h {minutos:02d}m {segundos:02d}s restantes"
        )


    # ----------------------------------------------------------
    # CONTROL DE LA ALARMA
    # ----------------------------------------------------------
    def _toggle_alarma(self):
        if self.alarma_activa:
            self._cancelar_alarma()
        else:
            self._activar_alarma()


    def _activar_alarma(self):
        try:
            hora    = int(self.var_hora.get())
            minuto  = int(self.var_minuto.get())
            segundo = int(self.var_segundo.get())

            if not (0 <= hora <= 23):
                raise ValueError("La hora debe estar entre 00 y 23")
            if not (0 <= minuto <= 59):
                raise ValueError("Los minutos deben estar entre 00 y 59")
            if not (0 <= segundo <= 59):
                raise ValueError("Los segundos deben estar entre 00 y 59")

        except ValueError as e_val:
            messagebox.showerror("Error", f"Hora invalida:\n{e_val}")
            return

        urls = leer_urls(ARCHIVO_URLS)
        if not urls:
            messagebox.showwarning(
                "Sin URLs",
                f"No se encontraron URLs en '{ARCHIVO_URLS}'.\n"
                "Añade al menos una URL de YouTube al archivo."
            )
            return

        from datetime import time as dtime
        self.hora_alarma   = dtime(hora, minuto, segundo)
        self.alarma_activa = True

        hora_str = f"{hora:02d}:{minuto:02d}:{segundo:02d}"
        self.lbl_estado_alarma.config(text=f"[ON] Alarma para las {hora_str}", fg=COLOR_VERDE)
        self.btn_alarma.config(text="[X]  CANCELAR ALARMA", bg=COLOR_ROJO, activebackground="#cc2244")
        self.lbl_hora_actual.config(fg=COLOR_ACENTO2)

        for entry in [self.entry_hora, self.entry_minuto, self.entry_segundo]:
            entry.config(state="disabled", fg=COLOR_TEXTO_DIM)

        # Hilo de monitoreo en segundo plano
        # daemon=True: se cierra automaticamente al cerrar la ventana
        self.hilo_alarma = threading.Thread(target=self._monitorear_alarma, daemon=True)
        self.hilo_alarma.start()


    def _cancelar_alarma(self):
        self.alarma_activa  = False
        self.hora_alarma    = None
        self.alarma_sonando = False

        self.lbl_estado_alarma.config(text="Sin alarma configurada", fg=COLOR_TEXTO_DIM)
        self.lbl_countdown.config(text="")
        self.btn_alarma.config(text=">>  ACTIVAR ALARMA", bg=COLOR_VERDE, activebackground="#00cc6a")
        self.lbl_hora_actual.config(fg=COLOR_ACENTO)

        for entry in [self.entry_hora, self.entry_minuto, self.entry_segundo]:
            entry.config(state="normal", fg=COLOR_TEXTO)


    def _monitorear_alarma(self):
        """
        Corre en hilo secundario.
        Comprueba cada segundo si la hora actual coincide con la alarma.
        after(0) asegura que _ejecutar_alarma corra en el hilo principal.
        """
        import time
        while self.alarma_activa:
            ahora = datetime.now().time().replace(microsecond=0)
            if ahora == self.hora_alarma:
                self.ventana.after(0, self._ejecutar_alarma)
                break
            time.sleep(1)


    def _ejecutar_alarma(self):
        self.alarma_sonando = True
        urls = leer_urls(ARCHIVO_URLS)

        if not urls:
            messagebox.showwarning("Sin URLs", "No se encontraron URLs en el archivo.")
            self._cancelar_alarma()
            return

        # random.choice() elige un elemento al azar de la lista
        url_elegida = random.choice(urls)

        self.lbl_estado_alarma.config(text="[!] ALARMA! Abriendo YouTube...", fg=COLOR_ACENTO2)
        self.lbl_countdown.config(text="")
        self._parpadear_reloj(6)

        # webbrowser.open() abre la URL en el navegador predeterminado
        webbrowser.open(url_elegida, new=2)

        messagebox.askokcancel(
            "ALARMA!",
            f"Es hora de despertar!\n\nAbriendo:\n{url_elegida}\n\nPulsa OK para apagar."
        )
        self._cancelar_alarma()


    def _parpadear_reloj(self, veces):
        if veces <= 0:
            self.lbl_hora_actual.config(fg=COLOR_ACENTO2)
            return
        color_actual = self.lbl_hora_actual.cget("fg")
        nuevo_color  = COLOR_FONDO if color_actual == COLOR_ACENTO2 else COLOR_ACENTO2
        self.lbl_hora_actual.config(fg=nuevo_color)
        self.ventana.after(300, self._parpadear_reloj, veces - 1)


    # ----------------------------------------------------------
    # AJUSTE RÁPIDO
    # ----------------------------------------------------------
    def _ajuste_rapido(self, minutos_extra):
        from datetime import timedelta
        ahora         = datetime.now()
        hora_objetivo = ahora + timedelta(minutes=minutos_extra)
        self.var_hora.set(f"{hora_objetivo.hour:02d}")
        self.var_minuto.set(f"{hora_objetivo.minute:02d}")
        self.var_segundo.set(f"{hora_objetivo.second:02d}")


    # ----------------------------------------------------------
    # GESTIÓN DE URLs
    # ----------------------------------------------------------
    def _recargar_urls(self):
        urls = leer_urls(ARCHIVO_URLS)

        self.lista_urls.config(state="normal")
        self.lista_urls.delete("1.0", tk.END)

        if not urls:
            self.lista_urls.insert(
                tk.END,
                f"[!] No se encontro '{ARCHIVO_URLS}'\n"
                f"    Crea el archivo en la misma carpeta\n"
                f"    y añade URLs de YouTube, una por linea.",
                "vacio"
            )
        else:
            for i, url in enumerate(urls, 1):
                self.lista_urls.insert(tk.END, f"  {i:02d}.  ", "contador")
                self.lista_urls.insert(tk.END, f"{url}\n", "url")

        self.lista_urls.config(state="disabled")


# =============================================================
# PUNTO DE ENTRADA
# =============================================================
if __name__ == "__main__":
    ventana = tk.Tk()
    app = RelojDespertador(ventana)
    ventana.mainloop()