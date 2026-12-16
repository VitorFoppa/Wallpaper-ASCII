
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

arquivo = Path(__file__).resolve().parents[2] / "backups/cinnamon-screensaver/monitorView-video-v2.py"

spec = importlib.util.spec_from_file_location(
    "monitorView_video",
    arquivo
)

modulo = importlib.util.module_from_spec(spec)
sys.modules["monitorView_video"] = modulo
spec.loader.exec_module(modulo)


class TesteWallpaper(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste Wallpaper ASCII")

        self.set_decorated(False)
        self.fullscreen()

        self.stack = modulo.WallpaperStack()

        self.add(self.stack)

        self.contador = 0

        self.criar_imagem("Imagem inicial")

        self.connect("destroy", self.encerrar)

        self.show_all()

        GLib.timeout_add(1000, self.atualizar_imagem)
        GLib.timeout_add(1500, self.atualizar_imagem)
        GLib.timeout_add(2000, self.atualizar_imagem)
        GLib.timeout_add(2600, self.verificar_destruicao)

    def criar_imagem(self, nome):
        imagem = Gtk.Image()

        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        self.stack.transition_to_image(imagem)

        print("{} enviada.".format(nome))

    def atualizar_imagem(self):
        self.contador += 1

        print(
            "\n--- Atualização rápida {} ---".format(
                self.contador
            )
        )

        self.criar_imagem(
            "Imagem {}".format(self.contador)
        )

        print(
            "Player ativo:",
            self.stack.video_player is not None
        )

        print(
            "Vídeo visível:",
            self.stack.get_visible_child()
            is self.stack.video_widget
        )

        print(
            "Imagem atual existente:",
            self.stack.current is not None
        )

        print(
            "Imagem pendente existente:",
            self.stack.queued is not None
        )

        return False

    def verificar_destruicao(self):
        print("\n--- Destruição com temporizadores pendentes ---")

        self.player_original = self.stack.video_player

        self.destroy()

        print(
            "WallpaperStack encerrado:",
            self.stack.destroying
        )

        print(
            "Player liberado:",
            self.stack.video_player is None
        )

        print(
            "Player marcado como encerrado:",
            self.player_original.encerrado
        )

        # Mantém o loop GTK ativo para permitir que os
        # temporizadores antigos sejam executados.
        GLib.timeout_add(2500, self.finalizar_teste)

        return False

    def finalizar_teste(self):
        print("\n--- Resultado final ---")

        print(
            "WallpaperStack continua encerrado:",
            self.stack.destroying
        )

        print("Teste finalizado.")

        Gtk.main_quit()

        return False

    def encerrar(self, *args):
        print("Janela destruída.")


janela = TesteWallpaper()

Gtk.main()
