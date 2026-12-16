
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

modulo.WallpaperStack.configurar_video = lambda self: None
screen = Gdk.Screen.get_default()
modulo.status.screen = screen


class TesteStage(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste Stage Cinnamon")

        self.set_default_size(800, 450)

        self.monitors = []
        self.player_antigo = None
        self.ciclo = 0

        self.overlay = Gtk.Overlay()

        # Reproduz o callback de posicionamento do Stage.
        self.overlay.connect(
            "get-child-position",
            self.position_overlay_child
        )

        self.add(self.overlay)

        self.base = Gtk.Label(label="Stage de teste")
        self.overlay.add(self.base)

        self.connect("destroy", self.encerrar)

        self.show_all()

        GLib.timeout_add_seconds(3, self.update_monitors)
        GLib.timeout_add_seconds(7, self.verificar)

        self.update_monitors()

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

        monitor = modulo.MonitorView(0)

        imagem = Gtk.Image()
        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        monitor.set_next_wallpaper_image(imagem)

        self.monitors.append(monitor)

        # Igual ao Stage.add_child_widget().
        self.overlay.add_overlay(monitor)

        self.overlay.queue_resize()

    def update_monitors(self):

        print("\n--- update_monitors() ---")

        # Igual ao Stage.destroy_monitor_views().
        for monitor in self.monitors:
            monitor.destroy()

        self.monitors = []

        # Igual ao Stage.setup_monitors().
        self.setup_monitors()

        # Igual ao Stage.sink_child_widget().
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

            print("Monitor existente:", monitor is not None)
            print("Stack existente:", stack is not None)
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

