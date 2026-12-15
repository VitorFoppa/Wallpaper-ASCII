
import sys
from pathlib import Path

from app.processamento.imagem import preparar_imagem
from app.processamento.ascii import converter_para_ascii
from app.processamento.pixelizacao import gerar_niveis_pixelizacao
from app.processamento.efeitos import aplicar_scanlines
from app.animacao.video import gerar_video


def main():

    if len(sys.argv) < 2:
        print("Uso:")
        print("python -m app.main caminho/da/imagem")
        return

    caminho_imagem = Path(sys.argv[1])

    if not caminho_imagem.exists():
        print("Erro: imagem não encontrada.")
        return

    try:
        print("\n=== ASCII WALLPAPER ===\n")

        pasta_saida = Path("output")
        pasta_saida.mkdir(exist_ok=True)

        # ETAPA 1: Preparação da fotografia.
        print("[1/5] Preparando fotografia...")

        imagem = preparar_imagem(caminho_imagem)

        caminho_preparada = pasta_saida / "imagem_preparada.png"
        imagem.save(caminho_preparada)

        print("Fotografia preparada com sucesso!")

        # ETAPA 2: Pixelização progressiva.
        print("\n[2/5] Gerando níveis de pixelização...")

        niveis = gerar_niveis_pixelizacao(imagem)

        for nome, imagem_pixelizada in niveis.items():

            caminho = pasta_saida / f"pixelizada_{nome}.png"

            imagem_pixelizada.save(caminho)

            print(f"Imagem salva: {caminho}")

        # ETAPA 3: Conversão dos níveis para ASCII.
        print("\n[3/5] Convertendo níveis para ASCII...")

        niveis_ascii = {}

        for nome, imagem_pixelizada in niveis.items():

            imagem_ascii = converter_para_ascii(
                imagem_pixelizada
            )

            caminho = pasta_saida / f"ascii_{nome}.png"

            imagem_ascii.save(caminho)

            niveis_ascii[nome] = imagem_ascii

            print(f"ASCII salvo: {caminho}")

        # ETAPA 4: Aplicação das scanlines.
        print("\n[4/5] Aplicando efeitos CRT...")

        niveis_com_efeitos = {}

        for nome, imagem_ascii in niveis_ascii.items():

            imagem_efeito = aplicar_scanlines(
                imagem_ascii,
                espacamento=3,
                intensidade=0.70
            )

            caminho = pasta_saida / f"ascii_scanlines_{nome}.png"

            imagem_efeito.save(caminho)

            niveis_com_efeitos[nome] = imagem_efeito

            print(f"Imagem com efeitos salva: {caminho}")

        # ETAPA 5: Geração da animação.
        print("\n[5/5] Gerando animação...")

        caminho_video = pasta_saida / "wallpaper_ascii.mp4"

        gerar_video(
            niveis_com_efeitos,
            caminho_video
        )

        print("\n=== PROCESSAMENTO CONCLUÍDO ===")
        print(f"Vídeo: {caminho_video}")

    except Exception as erro:
        print(f"\nErro durante o processamento: {erro}")


if __name__ == "__main__":
    main()
