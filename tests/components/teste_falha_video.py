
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

arquivo = Path(__file__).resolve().parents[2] / "backups/cinnamon-screensaver/monitorView-video.py"

spec = importlib.util.spec_from_file_location(
    "monitorView_video",
    arquivo
)

modulo = importlib.util.module_from_spec(spec)
sys.modules["monitorView_video"] = modulo
spec.loader.exec_module(modulo)


# Simula um vídeo que não existe.
modulo.CAMINHO_VIDEO = Path(
    "/tmp/wallpaper_ascii_inexistente.mp4"
)


class TesteFalhaVideo(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste de falha do vídeo")

        self.set_default_size(800, 450)

        self.stack = modulo.WallpaperStack()
        self.add(self.stack)

        imagem = Gtk.Image()
        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        self.imagem_original = imagem

        self.stack.transition_to_image(imagem)

        self.show_all()

        GLib.timeout_add(1000, self.verificar)
        GLib.timeout_add(2000, self.finalizar)

    def verificar(self):
        print("\n--- Verificação do fallback ---")

        print(
            "Vídeo marcado como falho:",
            self.stack.video_falhou
        )

        print(
            "Player inexistente:",
            self.stack.video_player is None
        )

        print(
            "Imagem original preservada:",
            self.stack.current is self.imagem_original
        )

        print(
            "Imagem original visível:",
            self.stack.get_visible_child()
            is self.imagem_original
        )

        print(
            "Pilha continua funcional:",
            not self.stack.destroying
        )

        return False

    def finalizar(self):
        print("\n--- Destruição da janela ---")

        self.destroy()

        print(
            "Pilha encerrada:",
            self.stack.destroying
        )

        print("Teste finalizado.")

        Gtk.main_quit()

        return False


janela = TesteFalhaVideo()
janela.connect(
    "destroy",
    lambda *args: print("Janela destruída.")
)

janela.show_all()

Gtk.main()
