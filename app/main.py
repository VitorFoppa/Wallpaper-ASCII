
import sys
from pathlib import Path

from app.processamento.imagem import preparar_imagem
from app.processamento.ascii import converter_para_ascii
from app.processamento.pixelizacao import gerar_niveis_pixelizacao

from app.processamento.efeitos import (
    aplicar_glow,
    aplicar_aberracao_cromatica,
    aplicar_ghosting,
    aplicar_distorcao_horizontal,
    aplicar_vinheta,
    aplicar_scanlines,
    aplicar_ruido_digital
)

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

        imagem.save(
            pasta_saida / "imagem_preparada.png"
        )

        print("Fotografia preparada com sucesso!")

        # ETAPA 2: Pixelização progressiva.
        print("\n[2/5] Gerando níveis de pixelização...")

        niveis = gerar_niveis_pixelizacao(imagem)

        for nome, imagem_pixelizada in niveis.items():

            caminho = pasta_saida / f"pixelizada_{nome}.png"

            imagem_pixelizada.save(caminho)

            print(f"Imagem salva: {caminho}")

        # ETAPA 3: Conversão para ASCII colorido.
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

        # ETAPA 4: Aplicação dos efeitos visuais.
        print("\n[4/5] Aplicando efeitos cyberpunk CRT...")

        niveis_com_efeitos = {}

        for nome, imagem_ascii in niveis_ascii.items():

            print(f"\nProcessando nível: {nome}")

            # 1. Iluminação neon.
            imagem_efeito = aplicar_glow(
                imagem_ascii,
                raio=5,
                intensidade=0.55,
                limite=150
            )

            # 2. Separação dos canais RGB.
            imagem_efeito = aplicar_aberracao_cromatica(
                imagem_efeito,
                deslocamento=1
            )

            # 3. Persistência luminosa.
            imagem_efeito = aplicar_ghosting(
                imagem_efeito,
                deslocamento=2,
                intensidade=0.18
            )

            # 4. Interferência horizontal.
            imagem_efeito = aplicar_distorcao_horizontal(
                imagem_efeito,
                deslocamento_maximo=5,
                altura_faixa=8,
                probabilidade=0.12
            )

            # 5. Escurecimento das bordas.
            imagem_efeito = aplicar_vinheta(
                imagem_efeito,
                intensidade=0.35
            )

            # 6. Linhas horizontais CRT.
            imagem_efeito = aplicar_scanlines(
                imagem_efeito,
                espacamento=3,
                intensidade=0.28
            )

            # 7. Ruído digital.
            imagem_efeito = aplicar_ruido_digital(
                imagem_efeito,
                intensidade=0.035
            )

            caminho = pasta_saida / f"ascii_crt_{nome}.png"

            imagem_efeito.save(caminho)

            niveis_com_efeitos[nome] = imagem_efeito

            print(f"Imagem CRT salva: {caminho}")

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
