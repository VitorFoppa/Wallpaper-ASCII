#!/usr/bin/python3

import sys
import importlib.util
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gst", "1.0")

from gi.repository import Gtk, Gst

Gst.init(None)

sys.path.insert(0, "/usr/share/cinnamon-screensaver")

arquivo = Path(
    "backups/cinnamon-screensaver/monitorView-video.py"
).resolve()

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

        imagem = Gtk.Image()
        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        self.stack.transition_to_image(imagem)

        self.connect("destroy", self.encerrar)

        self.show_all()

    def encerrar(self, *args):
        print("Encerrando teste...")
        self.stack.destroy()
        Gtk.main_quit()


janela = TesteWallpaper()
Gtk.main()
