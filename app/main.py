
import sys
from pathlib import Path

from app.processamento.imagem import preparar_imagem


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

        imagem = preparar_imagem(caminho_imagem)

        pasta_saida = Path("output")
        pasta_saida.mkdir(exist_ok=True)

        caminho_saida = pasta_saida / "imagem_preparada.png"

        imagem.save(caminho_saida)

        print("\nProcessamento concluído!")
        print(f"Arquivo gerado: {caminho_saida}")

    except Exception as erro:
        print(f"Erro durante o processamento: {erro}")


if __name__ == "__main__":
    main()
