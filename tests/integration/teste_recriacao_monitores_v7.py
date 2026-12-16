
#!/usr/bin/python3

import sys
import importlib.util
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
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
# TESTE DIAGNÓSTICO: desativa somente a inicialização do vídeo.
modulo.WallpaperStack.configurar_video = lambda self: None

modulo.status.screen = Gdk.Screen.get_default()


class TesteStage(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste Stage Cinnamon V6")

        self.set_default_size(800, 450)

        self.monitors = []
        self.ciclo = 0

        self.overlay = Gtk.Overlay()

        self.overlay.connect(
            "get-child-position",
            self.position_overlay_child
        )

        self.overlay.show_all()
        self.add(self.overlay)

        self.base = Gtk.Label(label="Stage de teste")
        self.overlay.add(self.base)

        self.connect("destroy", self.encerrar)

        # Simula update_monitors() do Cinnamon.
        self.update_monitors()

        GLib.timeout_add_seconds(3, self.update_monitors)
        GLib.timeout_add_seconds(7, self.verificar)

        self.show()

    def position_overlay_child(self, overlay, child, allocation):

        if isinstance(child, modulo.MonitorView):

            child.get_preferred_size()

            allocation.x = child.rect.x
            allocation.y = child.rect.y
            allocation.width = child.rect.width
            allocation.height = child.rect.height

            return True

        return False

    def setup_monitors(self):

        self.monitors = []

        monitor = modulo.MonitorView(0)

        imagem = Gtk.Image()
        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        # Mesma ordem do Stage original.
        monitor.set_next_wallpaper_image(imagem)

        self.monitors.append(monitor)

        self.overlay.add_overlay(monitor)

        # Equivalente a add_child_widget() seguido de
        # update_monitor_views() no Cinnamon.
        monitor.show()

    def update_monitors(self):

        print("\n--- update_monitors() ---")

        # Mesma destruição do Cinnamon.
        for monitor in self.monitors:
            monitor.destroy()
            del monitor

        self.monitors = []

        self.setup_monitors()

        # Mesma ordem de sink_child_widget().
        for monitor in self.monitors:
            self.overlay.reorder_overlay(monitor, 0)

        self.ciclo += 1

        print("Ciclo:", self.ciclo)
        print("Monitores:", len(self.monitors))

        return self.ciclo < 2

    def verificar(self):

        print("\n--- Verificação final ---")

        if self.monitors:

            monitor = self.monitors[0]
            stack = monitor.wallpaper_stack

            print(
                "Pai do MonitorView:",
                type(monitor.get_parent()).__name__
                if monitor.get_parent() else None
            )

            print(
                "Pai do WallpaperStack:",
                type(stack.get_parent()).__name__
                if stack.get_parent() else None
            )

            print("Player ativo:", stack.video_player is not None)

            print(
                "Vídeo visível:",
                stack.video_widget is not None
                and stack.get_visible_child() is stack.video_widget
            )

        print("Ciclos:", self.ciclo)
        print("\nTeste concluído.")

        self.destroy()

        return False

    def encerrar(self, *args):
        Gtk.main_quit()


janela = TesteStage()
Gtk.main()

