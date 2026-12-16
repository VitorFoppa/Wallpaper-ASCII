
#!/usr/bin/python3

import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gst", "1.0")

from gi.repository import Gtk, Gst, Gdk


# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

CAMINHO_VIDEO = Path(__file__).resolve().parents[2] / "output" / "wallpaper_ascii.mp4"

# Inicializa o GStreamer
Gst.init(None)


# ==========================================================
# REPRODUTOR DE VÍDEO GTK
# ==========================================================

class VideoWallpaper:

    def __init__(self):

        # Verifica se o vídeo existe
        if not CAMINHO_VIDEO.exists():
            raise FileNotFoundError(
                f"Vídeo não encontrado: {CAMINHO_VIDEO}"
            )

        # Cria a janela GTK
        self.janela = Gtk.Window()
        self.janela.set_title("Wallpaper ASCII")
        self.janela.fullscreen()
        self.janela.set_decorated(False)

        self.janela.connect("destroy", self.encerrar)
        self.janela.connect("key-press-event", self.tecla_pressionada)

        # Fundo preto
        self.janela.override_background_color(
            Gtk.StateFlags.NORMAL,
            Gdk.RGBA(0, 0, 0, 1)
        )

        # Cria o reprodutor GStreamer
        self.player = Gst.ElementFactory.make("playbin", "player")

        # Cria o componente de vídeo GTK
        self.video_sink = Gst.ElementFactory.make("gtksink", "video_sink")

        if not self.player or not self.video_sink:
            raise RuntimeError(
                "Não foi possível inicializar o GStreamer."
            )

        # Obtém o widget GTK responsável pelo vídeo
        self.video_widget = self.video_sink.get_property("widget")

        # Configura o player
        self.player.set_property(
            "uri",
            CAMINHO_VIDEO.resolve().as_uri()
        )

        self.player.set_property(
            "video-sink",
            self.video_sink
        )

        # Desativa o áudio
        self.player.set_property("mute", True)

        # Adiciona o vídeo à janela
        self.janela.add(self.video_widget)

        # Configura monitoramento do GStreamer
        self.bus = self.player.get_bus()
        self.bus.add_signal_watch()
        self.bus.connect("message", self.processar_mensagem)

    # ======================================================
    # CONTROLE DO VÍDEO
    # ======================================================

    def iniciar(self):

        self.janela.show_all()

        # Inicia reprodução
        resultado = self.player.set_state(Gst.State.PLAYING)

        if resultado == Gst.StateChangeReturn.FAILURE:
            raise RuntimeError("Falha ao iniciar o vídeo.")

        print("Wallpaper ASCII iniciado.")
        print("Pressione ESC para fechar.")

    def processar_mensagem(self, bus, mensagem):

        # Reinicia o vídeo quando chegar ao final
        if mensagem.type == Gst.MessageType.EOS:

            self.player.seek_simple(
                Gst.Format.TIME,
                Gst.SeekFlags.FLUSH | Gst.SeekFlags.KEY_UNIT,
                0
            )

            self.player.set_state(Gst.State.PLAYING)

        # Trata erros de reprodução
        elif mensagem.type == Gst.MessageType.ERROR:

            erro, detalhes = mensagem.parse_error()

            print(f"Erro no GStreamer: {erro}", file=sys.stderr)
            print(detalhes, file=sys.stderr)

            self.encerrar()

    # ======================================================
    # EVENTOS DA JANELA
    # ======================================================

    def tecla_pressionada(self, janela, evento):

        if evento.keyval == Gdk.KEY_Escape:
            self.encerrar()
            return True

        return False

    def encerrar(self, *args):

        if self.player:
            self.player.set_state(Gst.State.NULL)

        Gtk.main_quit()


# ==========================================================
# EXECUÇÃO
# ==========================================================

if __name__ == "__main__":

    try:
        aplicativo = VideoWallpaper()
        aplicativo.iniciar()

        Gtk.main()

    except Exception as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)
