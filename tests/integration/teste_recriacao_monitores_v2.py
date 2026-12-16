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

screen = Gdk.Screen.get_default()

if screen is None:
    raise RuntimeError("Gdk.Screen indisponível.")

modulo.status.screen = screen


class TesteRecriacao(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste de recriação dos monitores")

        self.set_default_size(800, 450)

        self.overlay = Gtk.Overlay()
        self.add(self.overlay)

        self.conteudo = Gtk.Label(label="Teste do Stage")
        self.overlay.add(self.conteudo)

        self.monitor = None
        self.player_antigo = None
        self.ciclo = 0

        self.connect("destroy", self.encerrar)

        self.criar_monitor()

        self.show_all()

        GLib.timeout_add(3000, self.recriar_monitor)
        GLib.timeout_add(6500, self.verificar_final)

    def criar_monitor(self):
        monitor = modulo.MonitorView(0)

        imagem = Gtk.Image()
        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        monitor.set_next_wallpaper_image(imagem)

        self.overlay.add_overlay(monitor)
        self.overlay.reorder_overlay(monitor, 0)

        self.monitor = monitor

        print("\nMonitor criado.")

    def recriar_monitor(self):
        print("\n--- Simulando update_monitors() ---")

        antigo = self.monitor
        stack_antiga = antigo.wallpaper_stack
        self.player_antigo = stack_antiga.video_player

        print("Player antigo existia:", self.player_antigo is not None)

        self.overlay.remove(antigo)
        antigo.destroy()

        print(
            "Stack antiga encerrada:",
            stack_antiga.destroying
        )

        print(
            "Player antigo encerrado:",
            self.player_antigo is not None
            and self.player_antigo.encerrado
        )

        self.monitor = None

        self.criar_monitor()

        self.ciclo += 1

        return False

    def verificar_final(self):
        print("\n--- Resultado final ---")

        monitores = [
            widget
            for widget in self.overlay.get_children()
            if isinstance(widget, modulo.MonitorView)
        ]

        novo = self.monitor
        stack_nova = novo.wallpaper_stack

        print("Ciclos de recriação:", self.ciclo)
        print("Quantidade de MonitorViews:", len(monitores))
        print("Monitor novo existente:", novo is not None)
        print("Stack nova existente:", stack_nova is not None)
        print("Player novo ativo:", stack_nova.video_player is not None)
        print(
            "Vídeo novo visível:",
            stack_nova.video_widget is not None
            and stack_nova.get_visible_child() is stack_nova.video_widget
        )
        print(
            "Player antigo continua encerrado:",
            self.player_antigo is not None
            and self.player_antigo.encerrado
        )

        print("\nTeste concluído.")

        self.destroy()

        return False

    def encerrar(self, *args):
        Gtk.main_quit()


janela = TesteRecriacao()
Gtk.main()
