
import random
import shutil
import subprocess
import math
from pathlib import Path

from PIL import (
    Image,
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
DURACAO_BOOT = 1.0

DURACAO_FADE_OUT = 1.5

DESLOCAMENTO_GLITCH = 24
DESLOCAMENTO_RGB = 5

QUANTIDADE_FAIXAS = 9

HUD_ATIVO = True

# Cache de texturas de ruído.
QUANTIDADE_TEXTURAS_RUIDO = 48

_CACHE_MASCARAS_SCANLINES = {}
_CACHE_CAMADAS_PRETAS = {}
_CACHE_RUIDO_DIGITAL = {}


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


FONTE_SECUNDARIA = carregar_fonte(11)


# ==========================================================
# FUNÇÕES AUXILIARES
# ==========================================================

def garantir_rgb(imagem):
    """
    Garante que a imagem esteja no modo RGB.

    Evita conversões desnecessárias quando ela já está
    no formato utilizado pelo FFmpeg.
    """

    if imagem.mode == "RGB":
        return imagem

    return imagem.convert("RGB")


def limitar(valor, minimo, maximo):
    """Mantém um valor dentro de um intervalo."""

    return max(minimo, min(valor, maximo))


def suavizar_transicao(valor):
    """Suaviza o início e o fim da transição."""

    return valor * valor * (3 - 2 * valor)


def calcular_intensidade_transicao(progresso):
    """
    Calcula a intensidade dos efeitos durante a transição.
    """

    progresso = limitar(progresso, 0, 1)

    intensidade = 1 - abs(2 * progresso - 1)

    return suavizar_transicao(intensidade)


def deslocar_sem_repetir(imagem, deslocamento_x=0, deslocamento_y=0):
    """
    Desloca uma imagem sem repetir pixels nas bordas.
    As áreas vazias são preenchidas com preto.
    """

    imagem = garantir_rgb(imagem)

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


# ==========================================================
# BOOT SEQUENCE
# ==========================================================

def adicionar_boot_sequence(processo, imagem):
    """
    Inicializa o sistema visual partindo do preto.

    A imagem aparece gradualmente enquanto a barra
    de inicialização é preenchida.
    """

    quantidade_frames = round(DURACAO_BOOT * FPS)

    imagem = garantir_rgb(imagem)

    base = ImageEnhance.Brightness(
        imagem
    ).enhance(0.30)

    tela_preta = Image.new(
        "RGB",
        imagem.size,
        (0, 0, 0)
    )

    print("Inicializando sistema visual...")

    quadro = tela_preta

    for frame_atual in range(quantidade_frames):

        progresso = (
            frame_atual + 1
        ) / quantidade_frames

        progresso_suave = suavizar_transicao(
            progresso
        )

        quadro = Image.blend(
            tela_preta,
            base,
            progresso_suave
        )

        desenho = ImageDraw.Draw(quadro)

        intensidade = round(
            90 + 90 * progresso
        )

        cor_texto = (
            0,
            intensidade,
            min(255, intensidade + 35)
        )

        desenho.text(
            (30, 30),
            "SYSTEM INITIALIZING",
            font=FONTE_SECUNDARIA,
            fill=cor_texto
        )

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

        quadro = adicionar_scanlines(
            quadro,
            intensidade=0.08,
            espacamento=4
        )

        processo.stdin.write(
            quadro.tobytes()
        )

    return quadro


# ==========================================================
# SCANLINES OTIMIZADAS
# ==========================================================

def adicionar_scanlines(imagem, intensidade=0.12, espacamento=4):
    """
    Aplica linhas CRT discretas.

    Reutiliza:
    - Máscaras de scanlines.
    - Camada preta da mesma dimensão.

    Evita reconstruir esses elementos em cada quadro.
    """

    imagem = garantir_rgb(imagem)

    chave = (
        imagem.size,
        intensidade,
        espacamento
    )

    mascara = _CACHE_MASCARAS_SCANLINES.get(chave)

    if mascara is None:

        mascara = Image.new(
            "L",
            imagem.size,
            0
        )

        desenho = ImageDraw.Draw(mascara)

        intensidade_mascara = round(
            intensidade * 255
        )

        for y in range(0, imagem.height, espacamento):

            desenho.line(
                (0, y, imagem.width, y),
                fill=intensidade_mascara,
                width=1
            )

        _CACHE_MASCARAS_SCANLINES[chave] = mascara

    # Reutiliza a camada preta.
    camada_preta = _CACHE_CAMADAS_PRETAS.get(imagem.size)

    if camada_preta is None:

        camada_preta = Image.new(
            "RGB",
            imagem.size,
            (0, 0, 0)
        )

        _CACHE_CAMADAS_PRETAS[imagem.size] = camada_preta

    return Image.composite(
        camada_preta,
        imagem,
        mascara
    )


# ==========================================================
# RUÍDO DIGITAL OTIMIZADO
# ==========================================================

def aplicar_ruido_digital(imagem, intensidade=0.02):
    """
    Aplica ruído digital utilizando texturas pré-geradas.

    As texturas são armazenadas em escala de cinza
    e redimensionadas somente durante a aplicação.

    Isso evita armazenar dezenas de imagens RGB completas
    na memória.
    """

    if intensidade <= 0:
        return imagem

    imagem = garantir_rgb(imagem)

    tamanho_ruido = (
        max(1, imagem.width // 2),
        max(1, imagem.height // 2)
    )

    chave = (
        imagem.size,
        tamanho_ruido
    )

    if chave not in _CACHE_RUIDO_DIGITAL:

        texturas = []

        for _ in range(QUANTIDADE_TEXTURAS_RUIDO):

            ruido = Image.effect_noise(
                tamanho_ruido,
                28
            )

            ruido = ImageOps.autocontrast(ruido)

            texturas.append(ruido)

        _CACHE_RUIDO_DIGITAL[chave] = texturas

    texturas = _CACHE_RUIDO_DIGITAL[chave]

    ruido = random.choice(texturas)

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
    HUD minimalista.

    Desenha diretamente na imagem recebida para evitar
    uma cópia desnecessária de toda a imagem.
    """

    if not HUD_ATIVO:
        return imagem

    imagem = garantir_rgb(imagem)

    desenho = ImageDraw.Draw(imagem)

    margem = 30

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

    if ">" in etapa:

        progresso = limitar(progresso, 0, 1)

        largura_barra = LARGURA - (2 * margem)
        barra_y = ALTURA - 5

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

    return imagem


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

    imagem = garantir_rgb(imagem)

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


def aplicar_glitch_rgb_colorido(imagem, gerador, intensidade=1.0):
    """
    Cria pequenas faixas de interferência ciano e magenta.
    """

    intensidade = limitar(intensidade, 0, 1)

    if intensidade <= 0:
        return imagem

    imagem = garantir_rgb(imagem)

    largura, altura = imagem.size
    resultado = imagem.copy()

    quantidade = max(
        1,
        round(5 * intensidade)
    )

    cores = [
        (0, 220, 255),
        (255, 35, 180)
    ]

    for indice in range(quantidade):

        altura_faixa = gerador.randint(2, 7)

        y = gerador.randint(
            0,
            max(0, altura - altura_faixa)
        )

        deslocamento_maximo = max(
            1,
            round(14 * intensidade)
        )

        deslocamento = gerador.randint(
            1,
            deslocamento_maximo
        )

        if gerador.random() < 0.5:
            deslocamento *= -1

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

        cor = cores[indice % len(cores)]

        camada_colorida = Image.new(
            "RGB",
            faixa.size,
            cor
        )

        faixa = Image.blend(
            faixa,
            camada_colorida,
            0.12 * intensidade
        )

        resultado.paste(
            faixa,
            (0, y)
        )

    return resultado


def aplicar_glitch_horizontal(imagem, gerador, intensidade=1.0):
    """Cria interferências horizontais aleatórias."""

    intensidade = limitar(intensidade, 0, 1)

    if intensidade <= 0:
        return imagem

    imagem = garantir_rgb(imagem)

    largura, altura = imagem.size
    resultado = imagem.copy()

    quantidade = round(
        QUANTIDADE_FAIXAS * intensidade
    )

    if quantidade <= 0:
        return imagem

    deslocamento_maximo = max(
        1,
        round(DESLOCAMENTO_GLITCH * intensidade)
    )

    for _ in range(quantidade):

        altura_faixa = gerador.randint(3, 22)

        y = gerador.randint(
            0,
            max(0, altura - altura_faixa)
        )

        deslocamento = gerador.randint(
            -deslocamento_maximo,
            deslocamento_maximo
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


# ==========================================================
# FRAGMENTAÇÃO ORGÂNICA
# ==========================================================

def gerar_fragmentos(largura, altura, gerador, quantidade=65):
    """
    Gera fragmentos com posições, dimensões e momentos fixos.
    """

    fragmentos = []

    for _ in range(quantidade):

        largura_fragmento = gerador.randint(
            25,
            min(115, largura)
        )

        altura_fragmento = gerador.randint(
            12,
            min(75, altura)
        )

        x = gerador.randint(
            0,
            largura - largura_fragmento
        )

        y = gerador.randint(
            0,
            altura - altura_fragmento
        )

        momento = gerador.uniform(0.05, 0.95)

        fragmentos.append((
            x,
            y,
            largura_fragmento,
            altura_fragmento,
            momento
        ))

    return fragmentos


def aplicar_fragmentacao(
    imagem_inicial,
    imagem_final,
    progresso,
    fragmentos
):
    """
    Reconstrói a imagem com fragmentos orgânicos.
    """

    progresso = limitar(progresso, 0, 1)

    if progresso <= 0:
        return imagem_inicial.copy()

    if progresso >= 1:
        return imagem_final.copy()

    resultado = imagem_inicial.copy()

    for x, y, largura, altura, momento in fragmentos:

        if progresso >= momento:

            area = (
                x,
                y,
                x + largura,
                y + altura
            )

            fragmento = imagem_final.crop(area)

            resultado.paste(
                fragmento,
                (x, y)
            )

    return resultado


def aplicar_flash(imagem, intensidade):
    """Aplica um flash branco de interferência."""

    intensidade = limitar(intensidade, 0, 1)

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


def aplicar_linhas_reconstrucao(imagem, progresso, indice_frame):
    """
    Cria linhas horizontais de reconstrução digital.
    """

    intensidade = calcular_intensidade_transicao(progresso)

    if intensidade <= 0:
        return imagem

    imagem = garantir_rgb(imagem)

    largura, altura = imagem.size

    camada = Image.new(
        "RGBA",
        imagem.size,
        (0, 0, 0, 0)
    )

    desenho = ImageDraw.Draw(camada)

    posicao_y = (indice_frame * 31) % altura

    transparencia = round(75 * intensidade)

    desenho.line(
        (0, posicao_y, largura, posicao_y),
        fill=(0, 220, 255, transparencia),
        width=1
    )

    deslocamento = (indice_frame * 13) % largura

    desenho.line(
        (
            deslocamento,
            (posicao_y + 9) % altura,
            min(largura, deslocamento + 180),
            (posicao_y + 9) % altura
        ),
        fill=(255, 35, 180, round(55 * intensidade)),
        width=1
    )

    desenho.line(
        (
            max(0, deslocamento - 220),
            (posicao_y - 12) % altura,
            deslocamento,
            (posicao_y - 12) % altura
        ),
        fill=(0, 220, 255, round(45 * intensidade)),
        width=1
    )

    base = imagem.convert("RGBA")

    resultado = Image.alpha_composite(
        base,
        camada
    )

    return resultado.convert("RGB")


# ==========================================================
# COMPOSIÇÃO DOS QUADROS DE TRANSIÇÃO
# ==========================================================

def criar_frame_transicao(
    imagem_inicial,
    imagem_final,
    progresso,
    indice_frame,
    gerador,
    fragmentos
):
    """Cria um quadro individual da transição cyberpunk."""

    progresso_suave = suavizar_transicao(progresso)

    quadro = Image.blend(
        imagem_inicial,
        imagem_final,
        progresso_suave
    )

    intensidade_glitch = calcular_intensidade_transicao(
        progresso
    )

    quadro = aplicar_fragmentacao(
        quadro,
        imagem_final,
        progresso_suave,
        fragmentos
    )

    quadro = aplicar_glitch_horizontal(
        quadro,
        gerador,
        intensidade=intensidade_glitch
    )

    quadro = aplicar_glitch_rgb_colorido(
        quadro,
        gerador,
        intensidade=intensidade_glitch
    )

    deslocamento = round(
        DESLOCAMENTO_RGB * intensidade_glitch
    )

    quadro = aplicar_aberracao_animada(
        quadro,
        deslocamento
    )

    quadro = aplicar_linhas_reconstrucao(
        quadro,
        progresso,
        indice_frame
    )

    if (
        indice_frame % 7 == 0
        and intensidade_glitch > 0.25
    ):

        intensidade_flash = (
            0.16 * intensidade_glitch
        )

        quadro = aplicar_flash(
            quadro,
            intensidade=intensidade_flash
        )

    if (
        indice_frame % 11 == 0
        and intensidade_glitch > 0.35
    ):

        intensidade_escurecimento = (
            1 - 0.35 * intensidade_glitch
        )

        quadro = ImageEnhance.Brightness(
            quadro
        ).enhance(intensidade_escurecimento)

    return quadro


# ==========================================================
# ENCERRAMENTO DO VÍDEO
# ==========================================================

def adicionar_fade_out(processo, imagem):
    """
    Finaliza o wallpaper com um escurecimento gradual.

    Utiliza uma tabela de luminosidade para evitar criar
    um objeto ImageEnhance.Brightness em cada quadro.
    """

    quantidade_frames = round(
        DURACAO_FADE_OUT * FPS
    )

    imagem = garantir_rgb(imagem)

    print("Aplicando encerramento gradual...")

    for frame_atual in range(quantidade_frames):

        progresso = (
            frame_atual + 1
        ) / quantidade_frames

        intensidade = 1 - suavizar_transicao(progresso)

        # Tabela de luminosidade para os canais RGB.
        tabela = [
            round(valor * intensidade)
            for valor in range(256)
        ]

        quadro = imagem.point(
            tabela * 3
        )

        processo.stdin.write(
            quadro.tobytes()
        )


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

    imagem = garantir_rgb(imagem)

    print(f"  Aplicando HUD: {etapa}")

    for frame_atual in range(quantidade_frames):

        quadro = adicionar_scanlines(
            imagem,
            intensidade=0.10,
            espacamento=4
        )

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

    imagem_inicial = garantir_rgb(imagem_inicial)
    imagem_final = garantir_rgb(imagem_final)

    gerador = random.Random(seed)

    fragmentos = gerar_fragmentos(
        LARGURA,
        ALTURA,
        gerador,
        quantidade=65
    )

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
            gerador,
            fragmentos
        )

        imagem_frame = adicionar_scanlines(
            imagem_frame,
            intensidade=0.12,
            espacamento=4
        )

        intensidade_glitch = calcular_intensidade_transicao(
            progresso
        )

        intensidade_ruido = (
            0.012
            + 0.018 * intensidade_glitch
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
    transições animadas, HUD e encerramento gradual.
    """

    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError(
            "FFmpeg não encontrado."
        )

    imagem_baixa = garantir_rgb(niveis["baixa"])
    imagem_intermediaria = garantir_rgb(niveis["intermediaria"])
    imagem_alta = garantir_rgb(niveis["alta"])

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

        print("[1/8] Inicialização do sistema...")

        quadro_boot = adicionar_boot_sequence(
            processo,
            imagem_baixa
        )

        print("[2/8] Transição: BOOT > LOW...")

        adicionar_transicao(
            processo,
            quadro_boot,
            imagem_baixa,
            etapa="BOOT > LOW",
            seed=50
        )

        print("[3/8] Imagem em baixa resolução...")

        adicionar_imagem_fixa(
            processo,
            imagem_baixa,
            DURACAO_BAIXA,
            etapa="LOW RESOLUTION"
        )

        print("[4/8] Transição com glitch...")

        adicionar_transicao(
            processo,
            imagem_baixa,
            imagem_intermediaria,
            etapa="LOW > MID",
            seed=100
        )

        print("[5/8] Imagem em resolução intermediária...")

        adicionar_imagem_fixa(
            processo,
            imagem_intermediaria,
            DURACAO_INTERMEDIARIA,
            etapa="MID RESOLUTION"
        )

        print("[6/8] Segunda transição com glitch...")

        adicionar_transicao(
            processo,
            imagem_intermediaria,
            imagem_alta,
            etapa="MID > HIGH",
            seed=200
        )

        print("[7/8] Imagem em alta resolução...")

        adicionar_imagem_fixa(
            processo,
            imagem_alta,
            DURACAO_ALTA,
            etapa="HIGH RESOLUTION"
        )

        print("[8/8] Encerramento gradual...")

        adicionar_fade_out(
            processo,
            imagem_alta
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
