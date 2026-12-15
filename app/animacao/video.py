
import random
import shutil
import subprocess
import math
from pathlib import Path

from PIL import (
    Image,
    ImageChops,
    ImageDraw,
    ImageEnhance,
    ImageFont,
    ImageOps
)

# ==========================================================
# CONFIGURAÇÕES DO VÍDEO
# ==========================================================

LARGURA = 1366
ALTURA = 768
FPS = 24

DURACAO_BAIXA = 1.5
DURACAO_INTERMEDIARIA = 0.5
DURACAO_ALTA = 2.0
DURACAO_TRANSICAO = 1.2

# Intensidade visual das interferências.
DESLOCAMENTO_GLITCH = 24
DESLOCAMENTO_RGB = 5

# Quantidade de linhas de interferência.
QUANTIDADE_FAIXAS = 9

# Configurações do HUD.
HUD_ATIVO = True
HUD_MARGEM = 32

COR_CIANO = (0, 230, 255)
COR_MAGENTA = (255, 35, 180)
COR_TEXTO = (170, 225, 235)
COR_SECUNDARIA = (90, 145, 160)

DURACAO_BOOT = 1.0


# ==========================================================
# FONTE DO HUD
# ==========================================================

def carregar_fonte(tamanho):
    """Carrega uma fonte monoespaçada para o HUD."""

    caminhos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf"
    ]

    for caminho in caminhos:
        if Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)

    return ImageFont.load_default()


FONTE_PRINCIPAL = carregar_fonte(15)
FONTE_SECUNDARIA = carregar_fonte(11)


# ==========================================================
# FUNÇÕES AUXILIARES
# ==========================================================

def limitar(valor, minimo, maximo):
    """Mantém um valor dentro de um intervalo."""

    return max(minimo, min(valor, maximo))


def suavizar_transicao(valor):
    """Suaviza o início e o fim da transição."""

    return valor * valor * (3 - 2 * valor)


def deslocar_sem_repetir(imagem, deslocamento_x=0, deslocamento_y=0):
    """
    Desloca uma imagem sem repetir pixels nas bordas.
    As áreas vazias são preenchidas com preto.
    """

    largura, altura = imagem.size

    resultado = Image.new(
        "RGB",
        imagem.size,
        (0, 0, 0)
    )

    origem_x = max(0, -deslocamento_x)
    origem_y = max(0, -deslocamento_y)

    destino_x = max(0, deslocamento_x)
    destino_y = max(0, deslocamento_y)

    largura_copia = largura - abs(deslocamento_x)
    altura_copia = altura - abs(deslocamento_y)

    if largura_copia <= 0 or altura_copia <= 0:
        return resultado

    regiao = imagem.crop((
        origem_x,
        origem_y,
        origem_x + largura_copia,
        origem_y + altura_copia
    ))

    resultado.paste(
        regiao,
        (destino_x, destino_y)
    )

    return resultado


def adicionar_boot_sequence(processo, imagem):
    """
    Cria uma inicialização curta do sistema.

    A imagem começa escurecida e a barra inferior
    é preenchida progressivamente.
    """

    quantidade_frames = round(DURACAO_BOOT * FPS)

    imagem = imagem.convert("RGB")

    # Base escurecida para simular a inicialização.
    base = ImageEnhance.Brightness(
        imagem
    ).enhance(0.30)

    print("Inicializando sistema visual...")

    for frame_atual in range(quantidade_frames):

        progresso = (
            frame_atual + 1
        ) / quantidade_frames

        quadro = base.copy()
        desenho = ImageDraw.Draw(quadro)

        # Intensidade gradual do texto.
        intensidade = round(
            90 + 90 * progresso
        )

        cor_texto = (
            0,
            intensidade,
            min(255, intensidade + 35)
        )

        # Identificação discreta.
        desenho.text(
            (30, 30),
            "SYSTEM INITIALIZING",
            font=FONTE_SECUNDARIA,
            fill=cor_texto
        )

        # Pequena barra inferior.
        margem = 30
        largura_barra = LARGURA - 2 * margem
        barra_y = ALTURA - 5

        desenho.rectangle(
            (
                margem,
                barra_y,
                margem + largura_barra,
                barra_y + 1
            ),
            fill=(25, 40, 46)
        )

        largura_progresso = round(
            largura_barra * progresso
        )

        desenho.rectangle(
            (
                margem,
                barra_y,
                margem + largura_progresso,
                barra_y + 1
            ),
            fill=(0, 185, 205)
        )

        # Textura CRT discreta.
        quadro = adicionar_scanlines(
            quadro,
            intensidade=0.08,
            espacamento=4
        )

        processo.stdin.write(
            quadro.tobytes()
        )



def adicionar_scanlines(imagem, intensidade=0.12, espacamento=4):
    """Aplica linhas CRT discretas durante a animação."""

    resultado = imagem.copy()

    camada_escura = Image.new(
        "RGB",
        imagem.size,
        (0, 0, 0)
    )

    mascara = Image.new(
        "L",
        imagem.size,
        0
    )

    desenho = ImageDraw.Draw(mascara)

    for y in range(0, imagem.height, espacamento):
        desenho.line(
            (0, y, imagem.width, y),
            fill=round(intensidade * 255),
            width=1
        )

    return Image.composite(
        camada_escura,
        resultado,
        mascara
    )


def aplicar_ruido_digital(imagem, intensidade=0.02):
    """
    Adiciona ruído digital sutil e variável.

    A textura é gerada em resolução reduzida para
    diminuir o custo de processamento.

    A intensidade controla quanto o ruído interfere
    nas cores originais da imagem.
    """

    if intensidade <= 0:
        return imagem

    largura, altura = imagem.size

    # Reduz a resolução da textura para economizar memória.
    tamanho_ruido = (
        max(1, largura // 2),
        max(1, altura // 2)
    )

    ruido = Image.effect_noise(
        tamanho_ruido,
        28
    )

    # Normaliza a distribuição dos tons.
    ruido = ImageOps.autocontrast(ruido)

    # Amplia a textura até a resolução do vídeo.
    ruido = ruido.resize(
        imagem.size,
        Image.Resampling.NEAREST
    )

    ruido = ruido.convert("RGB")

    return Image.blend(
        imagem,
        ruido,
        limitar(intensidade, 0, 0.05)
    )



# ==========================================================
# HUD CYBERPUNK
# ==========================================================


def adicionar_hud(imagem, etapa, progresso=1.0, frame=0):
    """
    HUD minimalista:
    - Indicador discreto no canto superior esquerdo.
    - Barra fina de progresso próxima à borda inferior.
    """

    if not HUD_ATIVO:
        return imagem

    resultado = imagem.copy()
    desenho = ImageDraw.Draw(resultado)

    margem = 30

    # ------------------------------------------------------
    # INDICADOR DE SISTEMA
    # ------------------------------------------------------

    desenho.ellipse(
        (margem, margem, margem + 5, margem + 5),
        fill=(0, 180, 195)
    )

    desenho.text(
        (margem + 12, margem - 5),
        "SYSTEM ONLINE",
        font=FONTE_SECUNDARIA,
        fill=(105, 155, 165)
    )

    # ------------------------------------------------------
    # BARRA DE PROGRESSO
    # ------------------------------------------------------

    # Aparece somente durante as transições.
    if ">" in etapa:

        progresso = limitar(progresso, 0, 1)

        largura_barra = LARGURA - (2 * margem)

        # Posição próxima à borda inferior.
        barra_y = ALTURA - 5

        # Fundo quase imperceptível.
        desenho.rectangle(
            (
                margem,
                barra_y,
                margem + largura_barra,
                barra_y + 1
            ),
            fill=(30, 45, 52)
        )

        largura_progresso = round(
            largura_barra * progresso
        )

        if largura_progresso > 0:

            desenho.rectangle(
                (
                    margem,
                    barra_y,
                    margem + largura_progresso,
                    barra_y + 1
                ),
                fill=(0, 185, 205)
            )

    return resultado



# ==========================================================
# EFEITOS ANIMADOS
# ==========================================================

def aplicar_aberracao_animada(imagem, deslocamento):
    """
    Anima a separação dos canais RGB.

    O vermelho e o azul são deslocados em direções opostas.
    """

    if deslocamento <= 0:
        return imagem

    vermelho, verde, azul = imagem.split()

    vermelho = vermelho.transform(
        vermelho.size,
        Image.Transform.AFFINE,
        (1, 0, -deslocamento, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
        fillcolor=0
    )

    azul = azul.transform(
        azul.size,
        Image.Transform.AFFINE,
        (1, 0, deslocamento, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
        fillcolor=0
    )

    return Image.merge(
        "RGB",
        (vermelho, verde, azul)
    )


def aplicar_glitch_horizontal(imagem, gerador, intensidade=1.0):
    """Cria interferências horizontais aleatórias."""

    largura, altura = imagem.size

    resultado = imagem.copy()

    quantidade = max(
        1,
        round(QUANTIDADE_FAIXAS * intensidade)
    )

    for _ in range(quantidade):

        altura_faixa = gerador.randint(3, 22)

        y = gerador.randint(
            0,
            max(0, altura - altura_faixa)
        )

        deslocamento = gerador.randint(
            -DESLOCAMENTO_GLITCH,
            DESLOCAMENTO_GLITCH
        )

        faixa = imagem.crop((
            0,
            y,
            largura,
            y + altura_faixa
        ))

        faixa = deslocar_sem_repetir(
            faixa,
            deslocamento_x=deslocamento
        )

        resultado.paste(
            faixa,
            (0, y)
        )

    return resultado


def aplicar_fragmentacao(imagem, destino, progresso, gerador):
    """
    Alterna blocos da imagem inicial e final.

    Durante a transição, a imagem de destino aparece
    em fragmentos que aumentam progressivamente.
    """

    largura, altura = imagem.size

    resultado = imagem.copy()

    tamanho_bloco = 48

    quantidade_colunas = (
        largura + tamanho_bloco - 1
    ) // tamanho_bloco

    quantidade_linhas = (
        altura + tamanho_bloco - 1
    ) // tamanho_bloco

    for linha in range(quantidade_linhas):

        for coluna in range(quantidade_colunas):

            x = coluna * tamanho_bloco
            y = linha * tamanho_bloco

            x2 = min(x + tamanho_bloco, largura)
            y2 = min(y + tamanho_bloco, altura)

            probabilidade = limitar(
                progresso + gerador.uniform(-0.25, 0.25),
                0,
                1
            )

            if gerador.random() < probabilidade:

                bloco = destino.crop((
                    x,
                    y,
                    x2,
                    y2
                ))

                resultado.paste(
                    bloco,
                    (x, y)
                )

    return resultado


def aplicar_flash(imagem, intensidade):
    """Aplica um flash branco de interferência."""

    intensidade = limitar(
        intensidade,
        0,
        1
    )

    if intensidade <= 0:
        return imagem

    branco = Image.new(
        "RGB",
        imagem.size,
        (255, 255, 255)
    )

    return Image.blend(
        imagem,
        branco,
        intensidade
    )


def criar_frame_transicao(
    imagem_inicial,
    imagem_final,
    progresso,
    indice_frame,
    gerador
):
    """Cria um quadro individual da transição cyberpunk."""

    progresso_suave = suavizar_transicao(progresso)

    quadro = Image.blend(
        imagem_inicial,
        imagem_final,
        progresso_suave
    )

    quadro = aplicar_fragmentacao(
        quadro,
        imagem_final,
        progresso_suave,
        gerador
    )

    intensidade_glitch = 1.0 - abs(
        progresso - 0.5
    )

    quadro = aplicar_glitch_horizontal(
        quadro,
        gerador,
        intensidade=intensidade_glitch
    )

    intensidade_rgb = 1.0 - abs(
        progresso - 0.5
    )

    deslocamento = round(
        DESLOCAMENTO_RGB * intensidade_rgb
    )

    quadro = aplicar_aberracao_animada(
        quadro,
        deslocamento
    )

    if indice_frame % 7 == 0:
        quadro = aplicar_flash(
            quadro,
            intensidade=0.16
        )

    if indice_frame % 11 == 0:
        quadro = ImageEnhance.Brightness(
            quadro
        ).enhance(0.65)

    return quadro


# ==========================================================
# GERAÇÃO DOS FRAMES
# ==========================================================

def adicionar_imagem_fixa(
    processo,
    imagem,
    duracao,
    etapa
):
    """
    Mantém a imagem durante determinado período,
    com textura CRT e HUD.
    """

    quantidade_frames = round(duracao * FPS)

    imagem = imagem.convert("RGB")

    print(f"  Aplicando HUD: {etapa}")

    for frame_atual in range(quantidade_frames):

        quadro = adicionar_scanlines(
            imagem,
            intensidade=0.10,
            espacamento=4
        )

        # Ruído digital quase imperceptível.
        intensidade_ruido = (
            0.006
            + 0.004 * (
                0.5 + 0.5 * math.sin(frame_atual * 0.18)
            )
        )

        quadro = aplicar_ruido_digital(
            quadro,
            intensidade=intensidade_ruido
        )

        quadro = adicionar_hud(
            quadro,
            etapa=etapa,
            progresso=1.0,
            frame=frame_atual
        )

        processo.stdin.write(
            quadro.tobytes()
        )


def adicionar_transicao(
    processo,
    imagem_inicial,
    imagem_final,
    etapa,
    seed=42
):
    """
    Cria uma transição cyberpunk com fragmentação,
    glitch horizontal, aberração RGB, flashes e HUD.
    """

    quantidade_frames = round(
        DURACAO_TRANSICAO * FPS
    )

    imagem_inicial = imagem_inicial.convert("RGB")
    imagem_final = imagem_final.convert("RGB")

    gerador = random.Random(seed)

    print("  Gerando interferências e fragmentação...")

    for frame_atual in range(quantidade_frames):

        progresso = (
            frame_atual + 1
        ) / quantidade_frames

        imagem_frame = criar_frame_transicao(
            imagem_inicial,
            imagem_final,
            progresso,
            frame_atual,
            gerador
        )

        imagem_frame = adicionar_scanlines(
            imagem_frame,
            intensidade=0.12,
            espacamento=4
        )

        # Ruído aumenta conforme a interferência da transição.
        intensidade_ruido = (
            0.012
            + 0.018 * (
                1 - abs(2 * progresso - 1)
            )
        )

        imagem_frame = aplicar_ruido_digital(
            imagem_frame,
            intensidade=intensidade_ruido
        )

        imagem_frame = adicionar_hud(
            imagem_frame,
            etapa=etapa,
            progresso=progresso,
            frame=frame_atual
        )

        processo.stdin.write(
            imagem_frame.tobytes()
        )


# ==========================================================
# GERAÇÃO DO VÍDEO
# ==========================================================

def gerar_video(niveis, caminho_saida):
    """
    Gera o wallpaper ASCII com progressão de resolução,
    transições animadas e interface HUD cyberpunk.
    """

    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError(
            "FFmpeg não encontrado."
        )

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

    caminho_saida.parent.mkdir(
        parents=True,
        exist_ok=True
    )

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

    print("\nIniciando renderização cyberpunk...")

    processo = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    try:

        print("[1/6] Inicialização do sistema...")

        adicionar_boot_sequence(
            processo,
            imagem_baixa
        )

        print("[2/6] Imagem em baixa resolução...")

        adicionar_imagem_fixa(
            processo,
            imagem_baixa,
            DURACAO_BAIXA,
            etapa="LOW RESOLUTION"
        )

        print("[3/6] Transição com glitch...")

        adicionar_transicao(
            processo,
            imagem_baixa,
            imagem_intermediaria,
            etapa="LOW > MID",
            seed=100
        )

        print("[4/6] Imagem em resolução intermediária...")

        adicionar_imagem_fixa(
            processo,
            imagem_intermediaria,
            DURACAO_INTERMEDIARIA,
            etapa="MID RESOLUTION"
        )

        print("[5/6] Segunda transição com glitch...")

        adicionar_transicao(
            processo,
            imagem_intermediaria,
            imagem_alta,
            etapa="MID > HIGH",
            seed=200
        )

        print("[6/6] Imagem em alta resolução...")

        adicionar_imagem_fixa(
            processo,
            imagem_alta,
            DURACAO_ALTA,
            etapa="HIGH RESOLUTION"
        )

    except Exception:

        processo.kill()
        processo.wait()
        raise

    finally:

        if processo.stdin and not processo.stdin.closed:
            processo.stdin.close()

    erro = processo.stderr.read().decode(
        "utf-8",
        errors="replace"
    )

    codigo_saida = processo.wait()

    if codigo_saida != 0:
        raise RuntimeError(
            f"Erro do FFmpeg:\n{erro}"
        )

    print(f"\nVídeo gerado: {caminho_saida}")
