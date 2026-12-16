
#!/usr/bin/python3

import sys
import importlib.util
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gst", "1.0")

from gi.repository import Gtk, Gdk, GLib, Gst

Gst.init(None)

sys.path.insert(0, "/usr/share/cinnamon-screensaver")

arquivo = Path(__file__).resolve().parents[2] / "backups/cinnamon-screensaver/monitorView-video.py"

spec = importlib.util.spec_from_file_location(
    "monitorView_video",
    arquivo
)

modulo = importlib.util.module_from_spec(spec)
sys.modules["monitorView_video"] = modulo
spec.loader.exec_module(modulo)


# Inicializa o ambiente gráfico necessário ao BaseWindow.
screen = Gdk.Screen.get_default()

if screen is None:
    raise RuntimeError("Não foi possível obter o Gdk.Screen.")

modulo.status.screen = screen


class TesteMonitorView(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste MonitorView")

        self.set_default_size(800, 450)

        self.monitor = modulo.MonitorView(0)

        self.add(self.monitor)

        self.connect("destroy", self.encerrar)

        self.monitor.set_next_wallpaper_image(
            self.criar_imagem()
        )

        self.show_all()

        GLib.timeout_add(1500, self.atualizar_imagem)
        GLib.timeout_add(3000, self.verificar)
        GLib.timeout_add(4000, self.destruir_monitor)

    def criar_imagem(self):
        imagem = Gtk.Image()

        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        return imagem

    def atualizar_imagem(self):
        print("\n--- Atualização de imagem ---")

        self.monitor.set_next_wallpaper_image(
            self.criar_imagem()
        )

        print("Nova imagem enviada.")

        return False

    def verificar(self):
        stack = self.monitor.wallpaper_stack

        print("\n--- Estado do MonitorView ---")

        print(
            "MonitorView criado:",
            self.monitor.get_parent() is self
        )

        print(
            "WallpaperStack existente:",
            stack is not None
        )

        print(
            "Player ativo:",
            stack.video_player is not None
        )

        print(
            "Vídeo visível:",
            stack.video_widget is not None
            and stack.get_visible_child() is stack.video_widget
        )

        print(
            "Imagem de fallback existente:",
            stack.current is not None
        )

        return False

    def destruir_monitor(self):
        print("\n--- Destruição do MonitorView ---")

        stack = self.monitor.wallpaper_stack
        player = stack.video_player

        self.monitor.destroy()

        print(
            "WallpaperStack encerrado:",
            stack.destroying
        )

        print(
            "Player encerrado:",
            player is not None and player.encerrado
        )

        print(
            "Referência ao player liberada:",
            stack.video_player is None
        )

        print("Teste finalizado.")

        self.destroy()

        return False

    def encerrar(self, *args):
        Gtk.main_quit()


janela = TesteMonitorView()
Gtk.main()
