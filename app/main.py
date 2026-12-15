
import sys
from pathlib import Path

from app.processamento.imagem import preparar_imagem
from app.processamento.ascii import converter_para_ascii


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

        # ETAPA 1: Preparação da fotografia.
        print("[1/2] Preparando fotografia...")

        imagem = preparar_imagem(caminho_imagem)

        pasta_saida = Path("output")
        pasta_saida.mkdir(exist_ok=True)

        caminho_preparada = pasta_saida / "imagem_preparada.png"

        imagem.save(caminho_preparada)

        print("Fotografia preparada com sucesso!")

        # ETAPA 2: Conversão para ASCII.
        print("\n[2/2] Convertendo para ASCII...")

        imagem_ascii = converter_para_ascii(imagem)

        caminho_ascii = pasta_saida / "imagem_ascii.png"

        imagem_ascii.save(caminho_ascii)

        print("\n=== PROCESSAMENTO CONCLUÍDO ===")

        print(f"Fotografia: {caminho_preparada}")
        print(f"ASCII: {caminho_ascii}")

    except Exception as erro:
        print(f"\nErro durante o processamento: {erro}")


if __name__ == "__main__":
    main()
