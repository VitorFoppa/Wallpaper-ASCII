
import shutil
import subprocess
from pathlib import Path

from PIL import Image


# Configurações do vídeo.
LARGURA = 1366
ALTURA = 768
FPS = 24

# Duração de cada trecho, em segundos.
DURACAO_BAIXA = 1.5
DURACAO_INTERMEDIARIA = 0.5
DURACAO_ALTA = 2.0
DURACAO_TRANSICAO = 1.2


def suavizar_transicao(valor):
    """
    Aplica uma curva de suavização à transição.

    Evita que a mudança entre imagens aconteça
    de maneira linear e mecânica.
    """

    return valor * valor * (3 - 2 * valor)


def adicionar_imagem_fixa(processo, imagem, duracao):
    """
    Mantém uma imagem na tela durante determinado período.
    """

    quantidade_frames = round(duracao * FPS)

    frame = imagem.convert("RGB").tobytes()

    for _ in range(quantidade_frames):
        processo.stdin.write(frame)


def adicionar_transicao(processo, imagem_inicial, imagem_final):
    """
    Cria a transição gradual entre duas imagens ASCII.
    """

    quantidade_frames = round(DURACAO_TRANSICAO * FPS)

    imagem_inicial = imagem_inicial.convert("RGB")
    imagem_final = imagem_final.convert("RGB")

    for frame_atual in range(1, quantidade_frames + 1):

        progresso = frame_atual / quantidade_frames

        progresso = suavizar_transicao(progresso)

        imagem_frame = Image.blend(
            imagem_inicial,
            imagem_final,
            progresso
        )

        processo.stdin.write(imagem_frame.tobytes())


def gerar_video(niveis, caminho_saida):
    """
    Gera um vídeo com transições cíclicas entre
    as três resoluções ASCII.
    """

    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError(
            "FFmpeg não encontrado. Instale com: "
            "sudo apt install ffmpeg"
        )

    imagem_baixa = niveis["baixa"].convert("RGB")
    imagem_intermediaria = niveis["intermediaria"].convert("RGB")
    imagem_alta = niveis["alta"].convert("RGB")

    # Verifica se todas as imagens possuem o mesmo tamanho.
    imagens = [
        imagem_baixa,
        imagem_intermediaria,
        imagem_alta
    ]

    for imagem in imagens:
        if imagem.size != (LARGURA, ALTURA):
            raise ValueError(
                f"Dimensão incorreta: {imagem.size}. "
                f"Esperado: {(LARGURA, ALTURA)}"
            )

    caminho_saida = Path(caminho_saida)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    comando = [
        "ffmpeg",
        "-y",
        "-loglevel", "error",

        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{LARGURA}x{ALTURA}",
        "-r", str(FPS),
        "-i", "-",

        "-an",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",

        str(caminho_saida)
    ]

    print("\nIniciando renderização do vídeo...")

    processo = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    try:

        # 1. Mantém a imagem em baixa resolução.
        print("[1/5] Exibindo baixa resolução...")

        adicionar_imagem_fixa(
            processo,
            imagem_baixa,
            DURACAO_BAIXA
        )

        # 2. Transição da baixa para a intermediária.
        print("[2/5] Transição para intermediária...")

        adicionar_transicao(
            processo,
            imagem_baixa,
            imagem_intermediaria
        )

        # 3. Mantém a imagem intermediária.
        print("[3/5] Exibindo intermediária...")

        adicionar_imagem_fixa(
            processo,
            imagem_intermediaria,
            DURACAO_INTERMEDIARIA
        )

        # 4. Transição da intermediária para a alta.
        print("[4/5] Transição para alta...")

        adicionar_transicao(
            processo,
            imagem_intermediaria,
            imagem_alta
        )

        # 5. Mantém a imagem em alta resolução.
        print("[5/5] Exibindo alta resolução...")

        adicionar_imagem_fixa(
            processo,
            imagem_alta,
            DURACAO_ALTA
        )


        print("[8/8] Finalizando vídeo...")

    except Exception:
        processo.kill()
        processo.wait()
        raise

    finally:
        if processo.stdin and not processo.stdin.closed:
            processo.stdin.close()

    erro = processo.stderr.read().decode("utf-8", errors="replace")
    codigo_saida = processo.wait()

    if codigo_saida != 0:
        raise RuntimeError(
            f"Erro ao gerar vídeo:\n{erro}"
        )

    print(f"\nVídeo gerado: {caminho_saida}")
