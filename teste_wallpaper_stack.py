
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

        self.criar_imagem("Primeira imagem")

        # Mantém uma referência ao widget para inspecioná-lo
        # depois que o player for encerrado.
        self.widget_video_original = self.stack.video_widget

        self.connect("destroy", self.encerrar)

        self.show_all()

        GLib.timeout_add_seconds(
            5,
            self.atualizar_imagem
        )

        GLib.timeout_add_seconds(
            7,
            self.simular_falha_video
        )

        GLib.timeout_add_seconds(
            8,
            self.verificar_recuperacao
        )

        GLib.timeout_add_seconds(
            11,
            self.verificar_encerramento
        )

    def criar_imagem(self, nome):
        imagem = Gtk.Image()

        imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        self.stack.transition_to_image(imagem)

        print("{} enviada ao WallpaperStack.".format(nome))

    def atualizar_imagem(self):
        print("\n--- Atualização do papel de parede ---")

        self.criar_imagem("Segunda imagem")

        print(
            "Player ativo:",
            self.stack.video_player is not None
        )

        print(
            "Vídeo continua visível:",
            self.stack.get_visible_child()
            is self.stack.video_widget
        )

        return False

    def simular_falha_video(self):
        print("\n--- Simulação de falha GStreamer ---")

        player = self.stack.video_player

        if player is None or player.player is None:
            print("ERRO: não existe player ativo.")
            return False

        # Cria um erro GStreamer controlado.
        erro = GLib.Error.new_literal(
            GLib.quark_from_string("wallpaper-test"),
            "Erro simulado para teste de recuperação",
            1
        )

        mensagem = Gst.Message.new_error(
            player.player,
            erro,
            "Falha artificial injetada pelo teste."
        )

        # Envia a mensagem ao bus real do pipeline.
        resultado = player.bus.post(mensagem)

        print("Mensagem enviada ao bus:", resultado)

        return False

    def verificar_recuperacao(self):
        print("\n--- Verificação da recuperação ---")

        imagem_visivel = (
            self.stack.get_visible_child()
            is self.stack.current
        )

        filhos = self.stack.get_children()

        widget_na_hierarquia = (
            self.widget_video_original in filhos
        )

        parent_correto = (
            self.widget_video_original.get_parent()
            is self.stack
        )

        print(
            "Vídeo marcado como falho:",
            self.stack.video_falhou
        )

        print(
            "Player encerrado:",
            self.stack.video_player is None
        )

        print(
            "Referência da pilha liberada:",
            self.stack.video_widget is None
        )

        print(
            "Widget ainda na hierarquia GTK:",
            widget_na_hierarquia
        )

        print(
            "Widget ainda associado à pilha:",
            parent_correto
        )

        print(
            "Imagem estática visível:",
            imagem_visivel
        )

        return False

    def verificar_encerramento(self):
        print("\n--- Encerramento após recuperação ---")

        self.destroy()

        print(
            "WallpaperStack encerrado:",
            self.stack.destroying
        )

        return False

    def encerrar(self, *args):
        print("Encerrando teste...")

        if not self.stack.destroying:
            self.stack.destroy()

        Gtk.main_quit()


janela = TesteWallpaper()

Gtk.main()
