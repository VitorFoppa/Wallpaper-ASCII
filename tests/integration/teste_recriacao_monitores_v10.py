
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

arquivo = Path(__file__).resolve().parents[2] / "backups/cinnamon-screensaver/monitorView-video-v2.py"

spec = importlib.util.spec_from_file_location(
    "monitorView_video",
    arquivo
)

modulo = importlib.util.module_from_spec(spec)
sys.modules["monitorView_video"] = modulo
spec.loader.exec_module(modulo)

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

        # Atualizações rápidas no primeiro monitor.
        GLib.timeout_add(1000, self.atualizar_imagem)
        GLib.timeout_add(1500, self.atualizar_imagem)

        # Recria os monitores enquanto o vídeo está ativo.
        GLib.timeout_add_seconds(3, self.update_monitors)

        # Verifica o resultado depois da recriação.
        GLib.timeout_add_seconds(8, self.verificar)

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

    def atualizar_imagem(self):

            if not self.monitors:
                return False

            monitor = self.monitors[0]
            stack = monitor.wallpaper_stack

            imagem = Gtk.Image()

            imagem.set_from_icon_name(
                "folder",
                Gtk.IconSize.DIALOG
            )

            stack.transition_to_image(imagem)

            print("\n--- Atualização de imagem ---")
            print("Ciclo do monitor:", self.ciclo)
            print("Imagem enviada.")

            print(
                "Player ativo:",
                stack.video_player is not None
            )

            print(
                "Vídeo visível:",
                stack.video_widget is not None
                and stack.get_visible_child() is stack.video_widget
            )

            return False

    

    def update_monitors(self):

        print("\n--- update_monitors() ---")

        for monitor in self.monitors:

                stack_antiga = monitor.wallpaper_stack
                player_antigo = stack_antiga.video_player

                monitor.destroy()

                print(
                    "Stack antiga encerrada:",
                    stack_antiga.destroying
                )

                print(
                    "Player antigo liberado:",
                    stack_antiga.video_player is None
                )

                print(
                    "Player antigo encerrado:",
                    player_antigo is not None
                    and player_antigo.encerrado
                )

                del monitor

        self.monitors = []

        self.setup_monitors()

        # Mesma ordem de sink_child_widget().
        for monitor in self.monitors:
            self.overlay.reorder_overlay(monitor, 0)

        self.ciclo += 1

        print("Ciclo:", self.ciclo)
        print("Monitores:", len(self.monitors))

        # Também atualiza o segundo MonitorView depois
        # que ele for criado e seu vídeo estiver ativo.
        GLib.timeout_add(1000, self.atualizar_imagem)
        GLib.timeout_add(1500, self.atualizar_imagem)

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

        monitor_final = self.monitors[0]
        stack_final = monitor_final.wallpaper_stack
        player_final = stack_final.video_player

        self.destroy()

        print("\n--- Liberação final ---")
        print("Stack encerrada:", stack_final.destroying)
        print("Player liberado:", stack_final.video_player is None)
        print(
            "Player encerrado:",
            player_final is not None and player_final.encerrado
        )

        return False

        self.destroy()

        return False

    def encerrar(self, *args):
        Gtk.main_quit()


janela = TesteStage()
Gtk.main()

