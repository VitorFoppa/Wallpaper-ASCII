
import shutil
import subprocess
from pathlib import Path

from PIL import Image


# Configurações do vídeo.
LARGURA = 1366
ALTURA = 768
FPS = 24

# Duração dos estágios.
DURACAO_BAIXA = 1.5
DURACAO_INTERMEDIARIA = 0.5
DURACAO_ALTA = 2.0
DURACAO_TRANSICAO = 1.2


def suavizar_transicao(valor):
    """Suaviza o início e o fim da transição."""
    return valor * valor * (3 - 2 * valor)


def adicionar_imagem_fixa(processo, imagem, duracao):
    """Mantém uma imagem durante determinado período."""

    quantidade_frames = round(duracao * FPS)
    frame = imagem.convert("RGB").tobytes()

    for _ in range(quantidade_frames):
        processo.stdin.write(frame)


def adicionar_transicao(processo, imagem_inicial, imagem_final):
    """Cria uma transição suave entre duas imagens."""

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
    """Gera o vídeo com progressão de resolução ASCII."""

    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError("FFmpeg não encontrado.")

    imagem_baixa = niveis["baixa"].convert("RGB")
    imagem_intermediaria = niveis["intermediaria"].convert("RGB")
    imagem_alta = niveis["alta"].convert("RGB")

    imagens = [
        imagem_baixa,
        imagem_intermediaria,
        imagem_alta
    ]

    for imagem in imagens:
        if imagem.size != (LARGURA, ALTURA):
            raise ValueError(
                f"Dimensão incorreta: {imagem.size}"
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

    print("\nIniciando renderização...")

    processo = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    try:
        print("[1/5] Baixa resolução...")
        adicionar_imagem_fixa(
            processo, imagem_baixa, DURACAO_BAIXA
        )

        print("[2/5] Transição intermediária...")
        adicionar_transicao(
            processo, imagem_baixa, imagem_intermediaria
        )

        print("[3/5] Intermediária...")
        adicionar_imagem_fixa(
            processo, imagem_intermediaria, DURACAO_INTERMEDIARIA
        )

        print("[4/5] Transição alta...")
        adicionar_transicao(
            processo, imagem_intermediaria, imagem_alta
        )

        print("[5/5] Alta resolução...")
        adicionar_imagem_fixa(
            processo, imagem_alta, DURACAO_ALTA
        )

    except Exception:
        processo.kill()
        processo.wait()
        raise

    finally:
        if processo.stdin and not processo.stdin.closed:
            processo.stdin.close()

    erro = processo.stderr.read().decode(
        "utf-8", errors="replace"
    )

    codigo_saida = processo.wait()

    if codigo_saida != 0:
        raise RuntimeError(f"Erro do FFmpeg:\n{erro}")

    print(f"Vídeo gerado: {caminho_saida}")
