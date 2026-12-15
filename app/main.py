
import sys
from pathlib import Path

from app.processamento.imagem import preparar_imagem
from app.processamento.ascii import converter_para_ascii
from app.processamento.pixelizacao import gerar_niveis_pixelizacao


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
        print("[1/3] Preparando fotografia...")

        imagem = preparar_imagem(caminho_imagem)

        caminho_preparada = pasta_saida / "imagem_preparada.png"
        imagem.save(caminho_preparada)

        print("Fotografia preparada com sucesso!")

        # ETAPA 2: Pixelização progressiva.
        print("\n[2/3] Gerando níveis de pixelização...")

        niveis = gerar_niveis_pixelizacao(imagem)

        for nome, imagem_pixelizada in niveis.items():

            caminho = pasta_saida / f"pixelizada_{nome}.png"

            imagem_pixelizada.save(caminho)

            print(f"Imagem salva: {caminho}")

        # ETAPA 3: Conversão dos níveis para ASCII.
        print("\n[3/3] Convertendo níveis para ASCII...")

        for nome, imagem_pixelizada in niveis.items():

            imagem_ascii = converter_para_ascii(
                imagem_pixelizada
            )

            caminho = pasta_saida / f"ascii_{nome}.png"

            imagem_ascii.save(caminho)

            print(f"ASCII salvo: {caminho}")

        print("\n=== PROCESSAMENTO CONCLUÍDO ===")

    except Exception as erro:
        print(f"\nErro durante o processamento: {erro}")


if __name__ == "__main__":
    main()
