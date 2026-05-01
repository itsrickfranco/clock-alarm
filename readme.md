# =============================================================
# ALARM CLOCK WITH YOUTUBE
# =============================================================
# LIBRARIES INCLUDED WITH PYTHON (no installation required):
#   - tkinter    : For the graphical user interface (GUI)
#   - datetime   : For handling times and comparing them
#   - threading  : For the background thread that checks the alarm without freezing the GUI
#   - random     : For picking a random URL from the file
#   - webbrowser : For opening the YouTube link in the browser
#   - os         : For checking whether the URL file exists
#
# REQUIRED FILE:
#   - alarm_urls.txt in the same folder as this script
#
# =============================================================
#
# Español:
#
# =============================================================
# RELOJ DESPERTADOR CON YOUTUBE
# =============================================================
# LIBRERÍAS NECESARIAS (instalar con pip):
#   - webbrowser : NO requiere instalación, viene con Python.
#                  Abre URLs en el navegador predeterminado.
#
# LIBRERÍAS INCLUIDAS EN PYTHON (no requieren instalación):
#   - tkinter    : Para la interfaz gráfica (GUI)
#   - datetime   : Para manejar horas y comparar tiempos
#   - threading  : Para el hilo que comprueba la alarma sin congelar la GUI
#   - random     : Para elegir una URL aleatoria del archivo
#   - webbrowser : Para abrir el enlace de YouTube en el navegador
#   - os         : Para verificar si el archivo de URLs existe
#   - winsound / playsound : Para el sonido de alerta (opcional, solo Windows)
#
# ARCHIVO REQUERIDO:
#   - urls_alarma.txt : Archivo de texto con una URL de YouTube por línea.
#                       Debe estar en la misma carpeta que este script.
#                       Las líneas que empiezan con # se ignoran.
#
# CÓMO FUNCIONA:
#   1. El usuario configura una hora de alarma (HH:MM:SS)
#   2. Un hilo en segundo plano comprueba cada segundo si llegó la hora
#   3. Cuando la hora coincide, se lee el archivo de URLs
#   4. Se elige una URL al azar con random.choice()
#   5. Se abre esa URL en el navegador predeterminado con webbrowser.open()
#
