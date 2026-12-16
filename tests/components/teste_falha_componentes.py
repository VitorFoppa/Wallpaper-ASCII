
#!/usr/bin/python3

import sys
import importlib.util
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gst", "1.0")

from gi.repository import Gtk, Gst, GLib

Gst.init(None)

if len(sys.argv) != 2 or sys.argv[1] not in ("playbin", "gtksink"):
    print("Uso: python3 teste_falha_componentes.py playbin")
    print("  ou: python3 teste_falha_componentes.py gtksink")
    sys.exit(1)

componente_com_falha = sys.argv[1]

sys.path.insert(0, "/usr/share/cinnamon-screensaver")

arquivo = Path(__file__).resolve().parents[2] / "backups/cinnamon-screensaver/monitorView-video.py"

spec = importlib.util.spec_from_file_location(
    "monitorView_video",
    arquivo
)

modulo = importlib.util.module_from_spec(spec)
sys.modules["monitorView_video"] = modulo
spec.loader.exec_module(modulo)


class TesteFalha(Gtk.Window):

    def __init__(self):
        super().__init__(title="Teste de falha GStreamer")

        self.set_default_size(800, 450)

        self.stack = modulo.WallpaperStack()
        self.add(self.stack)

        self.imagem = Gtk.Image()
        self.imagem.set_from_icon_name(
            "computer",
            Gtk.IconSize.DIALOG
        )

        fabrica_original = Gst.ElementFactory

        class FabricaSimulada:

            @staticmethod
            def make(nome, identificador=None):
                if nome == componente_com_falha:
                    print("Simulando falha:", nome)
                    return None

                return fabrica_original.make(
                    nome,
                    identificador
                )

        try:
            modulo.Gst.ElementFactory = FabricaSimulada

            # Usa o fluxo real de recebimento da imagem inicial.
            self.stack.transition_to_image(self.imagem)

        finally:
            modulo.Gst.ElementFactory = fabrica_original

        self.show_all()

        # Aguarda a montagem e exibição da hierarquia GTK.
        GLib.timeout_add(500, self.verificar)

    def verificar(self):
        print("\n--- Resultado da inicialização ---")

        print("Falha registrada:", self.stack.video_falhou)
        print("Player inexistente:", self.stack.video_player is None)
        print("Widget inexistente:", self.stack.video_widget is None)

        print(
            "Imagem original preservada:",
            self.stack.current is self.imagem
        )

        print(
            "Imagem original visível:",
            self.stack.get_visible_child() is self.imagem
        )

        print(
            "Imagem GTK visível:",
            self.imagem.get_visible()
        )

        print(
            "Pilha continua funcional:",
            not self.stack.destroying
        )

        print("\n--- Destruindo janela ---")

        self.destroy()

        print(
            "Pilha encerrada:",
            self.stack.destroying
        )

        print(
            "Referência ao player liberada:",
            self.stack.video_player is None
        )

        print("Teste finalizado.")

        Gtk.main_quit()
        return False


janela = TesteFalha()

Gtk.main()
