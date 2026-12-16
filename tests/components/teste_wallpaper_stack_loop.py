#!/usr/bin/python3

import sys
import importlib.util
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gst", "1.0")

from gi.repository import Gtk, Gst, GLib

Gst.init(None)

sys.path.insert(0, "/usr/share/cinnamon-screensaver")

arquivo = (
    Path(__file__).resolve().parents[2]
    / "backups/cinnamon-screensaver/monitorView-video-v2.py"
)

spec = importlib.util.spec_from_file_location(
    "monitorView_video",
    arquivo
)

modulo = importlib.util.module_from_spec(spec)
sys.modules["monitorView_video"] = modulo
spec.loader.exec_module(modulo)


class TesteLoop(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste WallpaperStack Loop")

        self.set_default_size(800, 450)

        self.stack = modulo.WallpaperStack()
        self.add(self.stack)

        imagem = Gtk.Image()
        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        self.stack.transition_to_image(imagem)

        self.connect("destroy", self.encerrar)

        self.show_all()

        GLib.timeout_add_seconds(12, self.verificar)
        GLib.timeout_add_seconds(24, self.verificar)
        GLib.timeout_add_seconds(27, self.finalizar)

    def verificar(self):
        player = self.stack.video_player

        print("\n=== Verificação do WallpaperStack ===")

        print("Player ativo:", player is not None)
        print("Vídeo visível:",
              self.stack.get_visible_child()
              is self.stack.video_widget)

        if player is not None and player.player is not None:
            sucesso, posicao = player.player.query_position(
                Gst.Format.TIME
            )

            if sucesso:
                print(
                    "Posição:",
                    round(posicao / Gst.SECOND, 2),
                    "segundos"
                )

            print("Player encerrado:", player.encerrado)

        print("Fallback disponível:",
              self.stack.current is not None)

        return False

    def finalizar(self):
        print("\n=== Encerrando teste ===")
        self.destroy()
        Gtk.main_quit()
        return False

    def encerrar(self, *args):
        print("Janela destruída.")


janela = TesteLoop()

print("Teste iniciado. Duração: 27 segundos.")
Gtk.main()

print("Teste finalizado.")
