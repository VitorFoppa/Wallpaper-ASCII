#!/usr/bin/python3

"""
Integração do Wallpaper ASCII ao Cinnamon Screensaver.

Reproduz o vídeo utilizando GStreamer e GtkGstWidget,
preservando o Stage e a autenticação nativa do Cinnamon.

A imagem original do Cinnamon é mantida como fallback.
"""

from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gst", "1.0")

from gi.repository import Gtk, Gst, GLib, GObject

import status
from baseWindow import BaseWindow
from util import trackers


# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

CAMINHO_VIDEO = (
    Path.home()
    / ".local"
    / "share"
    / "wallpaper-ascii"
    / "wallpaper_ascii.mp4"
)

OPACIDADE_SOMBRA = 0.7
DURACAO_TRANSICAO = 1000
TEMPO_LIMPEZA_IMAGEM = 2000


# ==========================================================
# INICIALIZAÇÃO DO GSTREAMER
# ==========================================================

Gst.init(None)


# ==========================================================
# PLAYER DE VÍDEO
# ==========================================================

class VideoPlayer:
    """Gerencia a reprodução contínua do vídeo ASCII."""

    def __init__(self, callback_erro):
        self.player = None
        self.video_sink = None
        self.video_widget = None
        self.bus = None
        self.handler_bus = None

        self.callback_erro = callback_erro
        self.encerrado = False

        try:
            self.criar_player()

        except Exception:
            self.encerrar()
            raise

    def criar_player(self):
        """Cria e configura o pipeline GStreamer."""

        if not CAMINHO_VIDEO.is_file():
            raise FileNotFoundError(
                "Vídeo não encontrado: {}".format(CAMINHO_VIDEO)
            )

        self.player = Gst.ElementFactory.make(
            "playbin",
            "wallpaper-player"
        )

        self.video_sink = Gst.ElementFactory.make(
            "gtksink",
            "wallpaper-sink"
        )

        if self.player is None:
            raise RuntimeError(
                "Não foi possível criar o playbin."
            )

        if self.video_sink is None:
            raise RuntimeError(
                "Não foi possível criar o gtksink."
            )

        # O widget pertence ao sink. Sua obtenção deve ocorrer
        # na thread principal do GTK.
        self.video_widget = self.video_sink.get_property("widget")

        if self.video_widget is None:
            raise RuntimeError(
                "O gtksink não forneceu um widget GTK."
            )

        self.video_widget.set_hexpand(True)
        self.video_widget.set_vexpand(True)
        self.video_widget.set_halign(Gtk.Align.FILL)
        self.video_widget.set_valign(Gtk.Align.FILL)

        self.player.set_property(
            "uri",
            CAMINHO_VIDEO.resolve().as_uri()
        )

        self.player.set_property(
            "video-sink",
            self.video_sink
        )

        self.player.set_property("mute", True)

        # Monitora mensagens do pipeline.
        self.bus = self.player.get_bus()
        self.bus.add_signal_watch()

        self.handler_bus = self.bus.connect(
            "message",
            self.processar_mensagem
        )

    def iniciar(self):
        """Inicia a reprodução."""

        if self.encerrado or self.player is None:
            return False

        resultado = self.player.set_state(
            Gst.State.PLAYING
        )

        if resultado == Gst.StateChangeReturn.FAILURE:
            raise RuntimeError(
                "Falha ao iniciar a reprodução."
            )

        return True

    def processar_mensagem(self, bus, mensagem):
        """Trata os eventos do pipeline."""

        if self.encerrado:
            return

        if mensagem.type == Gst.MessageType.EOS:

            # Reinicia o vídeo ao chegar ao final.
            resultado = self.player.seek_simple(
                Gst.Format.TIME,
                Gst.SeekFlags.FLUSH | Gst.SeekFlags.KEY_UNIT,
                0
            )

            if resultado:
                # Retoma explicitamente a reprodução após o seek.
                self.player.set_state(Gst.State.PLAYING)
            else:
                # Fallback caso o seek não seja suportado.
                self.player.set_state(Gst.State.READY)
                self.player.set_state(Gst.State.PLAYING)

        elif mensagem.type == Gst.MessageType.ERROR:

            erro, detalhes = mensagem.parse_error()

            print(
                "Wallpaper ASCII - erro GStreamer: {}".format(
                    erro
                )
            )

            if detalhes:
                print(detalhes)

            if not self.encerrado:
                self.callback_erro()

    def encerrar(self):
        """Interrompe o pipeline e libera os recursos."""

        if self.encerrado:
            return

        self.encerrado = True

        # Primeiro desconecta o monitoramento do bus.
        if self.bus is not None:

            if self.handler_bus is not None:
                try:
                    self.bus.disconnect(self.handler_bus)
                except (TypeError, RuntimeError):
                    pass

                self.handler_bus = None

            self.bus.remove_signal_watch()
            self.bus = None

        # Mantém as referências ao sink e ao widget enquanto
        # o pipeline está sendo encerrado.
        if self.player is not None:

            self.player.set_state(Gst.State.NULL)

            # Aguarda a conclusão da mudança de estado.
            self.player.get_state(Gst.CLOCK_TIME_NONE)

            self.player = None

        # O GTK é responsável pela destruição do widget
        # quando a hierarquia de widgets for destruída.
        self.video_widget = None
        self.video_sink = None


# ==========================================================
# PILHA DE PLANOS DE FUNDO
# ==========================================================

class WallpaperStack(Gtk.Stack):
    """
    Mantém o vídeo como plano principal e a imagem original
    do Cinnamon como fallback.

    As atualizações de imagem continuam sendo gerenciadas
    com a transição original do Gtk.Stack.
    """

    def __init__(self):
        super(WallpaperStack, self).__init__()

        self.set_transition_type(
            Gtk.StackTransitionType.NONE
        )

        self.set_transition_duration(
            DURACAO_TRANSICAO
        )

        self.initialized = False

        self.current = None
        self.queued = None

        self.video_player = None
        self.video_widget = None

        self.video_falhou = False
        self.destroying = False

        # A limpeza também será executada quando o GTK destruir
        # esta pilha recursivamente através do MonitorView.
        self.connect(
            "destroy",
            self.on_destroy
        )

    def transition_to_image(self, image):
        """Recebe uma nova imagem do Cinnamon."""

        if self.destroying:
            image.destroy()
            return

        # Finaliza uma transição anterior ainda pendente.
        if self.queued is not None:
            self.visible_image_changed(self.queued)

        self.queued = image
        image.set_visible(True)

        trackers.con_tracker_get().connect_after(
            image,
            "draw",
            self.shade_wallpaper
        )

        self.add(image)

        if not self.initialized:

            self.current = self.queued
            self.queued = None

            self.set_visible_child(self.current)

            self.set_transition_type(
                Gtk.StackTransitionType.CROSSFADE
            )

            self.initialized = True

            # Aguarda o MonitorView entrar na hierarquia GTK
            # antes de inicializar o widget do GStreamer.
            GLib.idle_add(self.configurar_video)
            return

        # Enquanto o vídeo funciona, a imagem nova fica
        # preparada como fallback.
        if self.video_player is not None:

            self.set_visible_child(
                self.video_widget
            )

        else:

            self.set_visible_child(
                self.queued
            )

        GObject.timeout_add(
            TEMPO_LIMPEZA_IMAGEM,
            self.visible_image_changed,
            image
        )

    def visible_image_changed(self, image=None):
        """
        Finaliza a troca de imagens e remove a imagem anterior.

        O parâmetro image identifica a transição correspondente,
        evitando que callbacks antigos removam imagens recentes.
        """

        if self.destroying:
            return False

        if image is not None and image is not self.queued:
            return False

        if self.current is not None:

            anterior = self.current

            if anterior.get_parent() is self:
                self.remove(anterior)

            anterior.destroy()

        self.current = self.queued
        self.queued = None

        return False

    def configurar_video(self):
        """Cria o player e adiciona o vídeo à pilha."""

        if self.video_player is not None:
            return

        if self.video_falhou or self.destroying:
            return

        try:
            player = VideoPlayer(
                self.on_video_erro
            )

            self.video_player = player
            self.video_widget = player.video_widget

            trackers.con_tracker_get().connect_after(
                self.video_widget,
                "draw",
                self.shade_wallpaper
            )

            # O widget é inserido na hierarquia GTK.
            self.add(self.video_widget)
            self.video_widget.show()

            player.iniciar()

            self.set_visible_child(
                self.video_widget
            )

        except Exception as erro:

            print(
                "Wallpaper ASCII - falha ao iniciar vídeo: {}".format(
                    erro
                )
            )

            self.video_falhou = True
            self.encerrar_video()

            if self.queued is not None:

                self.set_visible_child(
                    self.queued
                )

            elif self.current is not None:

                self.set_visible_child(
                    self.current
                )

    def on_video_erro(self):
        """Restaura a imagem original após falha do vídeo."""

        if self.destroying or self.video_falhou:
            return

        self.video_falhou = True

        fallback = self.queued or self.current

        self.encerrar_video()

        if fallback is not None:
            self.set_visible_child(fallback)

    def shade_wallpaper(self, widget, cr):
        """Aplica o escurecimento original do Cinnamon."""

        cr.set_source_rgba(
            0.0,
            0.0,
            0.0,
            OPACIDADE_SOMBRA
        )

        cr.paint()

        return False

    def encerrar_video(self):
        """Interrompe o player sem destruir manualmente o widget."""

        player = self.video_player

        # Limpa as referências da pilha antes de encerrar.
        self.video_player = None
        self.video_widget = None

        if player is not None:
            player.encerrar()

    def on_destroy(self, widget):
        """
        Libera os recursos antes da destruição dos widgets filhos.

        Este sinal também é disparado quando o GTK destrói
        recursivamente a hierarquia do MonitorView.
        """

        if self.destroying:
            return

        self.destroying = True

        self.encerrar_video()

        # Impede que callbacks posteriores utilizem imagens
        # que estão sendo destruídas pelo GTK.
        self.current = None
        self.queued = None


# ==========================================================
# VISUALIZAÇÃO DO MONITOR
# ==========================================================

class MonitorView(BaseWindow):
    """
    Exibe o vídeo ou a imagem original em cada monitor.
    """

    def __init__(self, index):
        super(MonitorView, self).__init__()

        self.monitor_index = index

        self.update_geometry()

        self.wallpaper_stack = WallpaperStack()

        self.wallpaper_stack.set_halign(
            Gtk.Align.FILL
        )

        self.wallpaper_stack.set_valign(
            Gtk.Align.FILL
        )

        self.add(self.wallpaper_stack)

        self.wallpaper_stack.show()

        self.show_all()

    def set_next_wallpaper_image(self, image):
        """Recebe atualizações de fundo do Cinnamon."""

        self.wallpaper_stack.transition_to_image(image)
