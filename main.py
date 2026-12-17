import os
import traceback

from kivy.app import App
from kivy.base import ExceptionHandler, ExceptionManager
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.screenmanager import FadeTransition, ScreenManager
from kivy.utils import platform

from app import auth, config, progreso
from app.pantallas.carreras import PantallaCarreras
from app.pantallas.fases import PantallaFases
from app.pantallas.inicio import PantallaInicio
from app.pantallas.login import PantallaLogin
from app.pantallas.menu import PantallaMenu
from app.pantallas.niveles import PantallaNiveles
from app.pantallas.quiz import PantallaQuiz
from app.pantallas.recuperar import PantallaRecuperar
from app.pantallas.registro import PantallaRegistro
from app.pantallas.resultado import PantallaResultado
from app.pantallas.semestres import PantallaSemestres
from app.pantallas.temas import PantallaTemas

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Solo en la PC: simula el tamaño de un celular para probar.
if platform not in ("android", "ios"):
    Window.size = (360, 720)

ARCHIVOS_KV = (
    "estilos", "inicio", "login", "registro", "recuperar", "menu",
    "fases", "carreras", "semestres", "temas", "niveles", "quiz", "resultado",
)


class ManejadorErrores(ExceptionHandler):
    """Si un botón falla, la app NO se cierra: el error se muestra en la terminal
    y se guarda en errores.log (así podemos ver qué pasó)."""
    ruta_log = None

    def handle_exception(self, inst):
        texto = "".join(traceback.format_exception(type(inst), inst, inst.__traceback__))
        print("\n===== ERROR EN LA APP =====\n" + texto)
        if ManejadorErrores.ruta_log:
            try:
                with open(ManejadorErrores.ruta_log, "a", encoding="utf-8") as archivo:
                    archivo.write(texto + "\n")
            except OSError:
                pass
        return ExceptionManager.PASS


ExceptionManager.add_handler(ManejadorErrores())


class CodeQuizApp(App):
    title = "CodeQuiz"

    def build(self):
        # 1. Carpeta privada de la app: aquí solo queda el token de sesión y los puntajes pendientes
        # La app siempre empieza sin sesión: se borra la que hubiera quedado guardada
        ruta_sesion = os.path.join(self.user_data_dir, "sesion.json")
        if os.path.exists(ruta_sesion):
            os.remove(ruta_sesion)
        auth.iniciar(self.user_data_dir)
        progreso.iniciar(self.user_data_dir)
        ManejadorErrores.ruta_log = os.path.join(self.user_data_dir, "errores.log")
        print("Firebase configurado:", config.configurado())

        # 2. Diseños
        for archivo in ARCHIVOS_KV:
            Builder.load_file(os.path.join(BASE_DIR, "kv", f"{archivo}.kv"))

        # 3. Pantallas
        gestor = ScreenManager(transition=FadeTransition(duration=0.2))
        for pantalla in (
            PantallaInicio(name="inicio"), PantallaLogin(name="login"),
            PantallaRegistro(name="registro"), PantallaRecuperar(name="recuperar"),
            PantallaMenu(name="menu"), PantallaFases(name="fases"),
            PantallaCarreras(name="carreras"), PantallaSemestres(name="semestres"), PantallaTemas(name="temas"),
            PantallaNiveles(name="niveles"), PantallaQuiz(name="quiz"),
            PantallaResultado(name="resultado"),
        ):
            gestor.add_widget(pantalla)

        return gestor


if __name__ == "__main__":
    CodeQuizApp().run()