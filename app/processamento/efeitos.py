
import random

from PIL import (
    Image,
    ImageChops,
    ImageEnhance,
    ImageFilter,
    ImageOps
)


def _validar_intensidade(intensidade):
    """Valida valores de intensidade entre 0 e 1."""

    if not 0 <= intensidade <= 1:
        raise ValueError("A intensidade deve estar entre 0 e 1.")


def _deslocar_sem_repetir(imagem, deslocamento_x=0, deslocamento_y=0):
    """
    Desloca uma imagem sem fazer os pixels reaparecerem
    no lado oposto.

    As regiões sem conteúdo são preenchidas com preto.
    """

    imagem = imagem.convert("RGB")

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


def aplicar_glow(imagem, raio=5, intensidade=0.55, limite=150):
    """
    Realça os pontos luminosos da imagem.

    Diferentemente do glow anterior, esta versão extrai
    principalmente as regiões claras antes de aplicar
    o desfoque.

    Isso preserva melhor os detalhes dos caracteres ASCII.
    """

    if raio < 1:
        raise ValueError("O raio mínimo deve ser 1.")

    if not 0 <= limite <= 255:
        raise ValueError("O limite deve estar entre 0 e 255.")

    _validar_intensidade(intensidade)

    imagem = imagem.convert("RGB")

    if intensidade == 0:
        return imagem.copy()

    # Identifica as regiões luminosas.
    luminosidade = ImageOps.grayscale(imagem)

    mascara = luminosidade.point(
        lambda pixel: 255 if pixel >= limite else 0
    )

    # Extrai somente os pontos luminosos.
    camada_luminosa = Image.composite(
        imagem,
        Image.new("RGB", imagem.size, (0, 0, 0)),
        mascara
    )

    # Cria o espalhamento da luz.
    brilho = camada_luminosa.filter(
        ImageFilter.GaussianBlur(radius=raio)
    )

    # Combina o brilho com a imagem original.
    resultado = ImageChops.screen(
        imagem,
        brilho
    )

    return Image.blend(
        imagem,
        resultado,
        intensidade
    )


def aplicar_ghosting(imagem, deslocamento=2, intensidade=0.18):
    """
    Cria um rastro luminoso horizontal.

    O deslocamento não repete pixels nas bordas.
    """

    if deslocamento < 0:
        raise ValueError("O deslocamento não pode ser negativo.")

    _validar_intensidade(intensidade)

    imagem = imagem.convert("RGB")

    if deslocamento == 0 or intensidade == 0:
        return imagem.copy()

    rastro = _deslocar_sem_repetir(
        imagem,
        deslocamento_x=deslocamento
    )

    rastro = ImageEnhance.Brightness(
        rastro
    ).enhance(intensidade)

    return ImageChops.screen(
        imagem,
        rastro
    )


def aplicar_vinheta(imagem, intensidade=0.35):
    """
    Escurece progressivamente as bordas.

    Preserva o centro da imagem e suas cores originais.
    """

    _validar_intensidade(intensidade)

    imagem = imagem.convert("RGB")

    if intensidade == 0:
        return imagem.copy()

    largura, altura = imagem.size

    # Gradiente radial: centro claro e bordas escuras.
    gradiente = Image.radial_gradient("L").resize(
        (largura, altura),
        Image.Resampling.BICUBIC
    )

    mascara = ImageOps.invert(gradiente)

    mascara = mascara.point(
        lambda pixel: int(pixel * intensidade)
    )

    preto = Image.new(
        "RGB",
        imagem.size,
        (0, 0, 0)
    )

    return Image.composite(
        preto,
        imagem,
        mascara
    )


def aplicar_distorcao_horizontal(
    imagem,
    deslocamento_maximo=5,
    altura_faixa=8,
    probabilidade=0.12,
    seed=42
):
    """
    Simula interferências horizontais de um sinal digital.

    Algumas faixas permanecem intactas, enquanto outras
    sofrem pequenos deslocamentos.

    O seed permite reproduzir o mesmo resultado durante
    os testes.
    """

    if deslocamento_maximo < 0:
        raise ValueError("O deslocamento não pode ser negativo.")

    if altura_faixa < 1:
        raise ValueError("A altura da faixa deve ser positiva.")

    if not 0 <= probabilidade <= 1:
        raise ValueError("A probabilidade deve estar entre 0 e 1.")

    imagem = imagem.convert("RGB")

    largura, altura = imagem.size

    resultado = imagem.copy()

    gerador = random.Random(seed)

    for y in range(0, altura, altura_faixa):

        altura_atual = min(
            altura_faixa,
            altura - y
        )

        # Decide se a faixa sofrerá interferência.
        if gerador.random() > probabilidade:
            continue

        deslocamento = gerador.randint(
            -deslocamento_maximo,
            deslocamento_maximo
        )

        if deslocamento == 0:
            continue

        faixa = imagem.crop((
            0,
            y,
            largura,
            y + altura_atual
        ))

        faixa_deslocada = _deslocar_sem_repetir(
            faixa,
            deslocamento_x=deslocamento
        )

        resultado.paste(
            faixa_deslocada,
            (0, y)
        )

    return resultado


def aplicar_aberracao_cromatica(imagem, deslocamento=2):
    """
    Separa os canais RGB para criar uma aberração cromática.

    O canal vermelho é deslocado para um lado e o azul
    para o lado oposto.

    O canal verde permanece como referência.
    """

    if deslocamento < 0:
        raise ValueError("O deslocamento não pode ser negativo.")

    imagem = imagem.convert("RGB")

    if deslocamento == 0:
        return imagem.copy()

    vermelho, verde, azul = imagem.split()

    # Deslocamento do canal vermelho.
    vermelho = vermelho.transform(
        vermelho.size,
        Image.Transform.AFFINE,
        (1, 0, -deslocamento, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
        fillcolor=0
    )

    # Deslocamento do canal azul.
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


def aplicar_scanlines(imagem, espacamento=3, intensidade=0.28):
    """
    Aplica linhas horizontais escuras.

    A intensidade reduzida preserva os detalhes e as cores
    da imagem ASCII.
    """

    if espacamento < 2:
        raise ValueError("O espaçamento mínimo é 2.")

    _validar_intensidade(intensidade)

    imagem = imagem.convert("RGB")

    if intensidade == 0:
        return imagem.copy()

    # Cria a versão escurecida.
    escurecida = ImageEnhance.Brightness(
        imagem
    ).enhance(1 - intensidade)

    # Máscara para as linhas horizontais.
    mascara = Image.new(
        "L",
        imagem.size,
        0
    )

    pixels = mascara.load()

    for y in range(0, imagem.height, espacamento):

        for x in range(imagem.width):
            pixels[x, y] = 255

    return Image.composite(
        escurecida,
        imagem,
        mascara
    )


def aplicar_ruido_digital(imagem, intensidade=0.035, seed=42):
    """
    Adiciona ruído digital sutil à imagem.

    O ruído é aplicado nos canais RGB, mantendo a
    possibilidade de trabalhar com imagens coloridas.
    """

    _validar_intensidade(intensidade)

    imagem = imagem.convert("RGB")

    if intensidade == 0:
        return imagem.copy()

    # Gera ruído em escala de cinza.
    ruido = Image.effect_noise(
        imagem.size,
        45
    )

    # Torna o ruído RGB.
    ruido = Image.merge(
        "RGB",
        (ruido, ruido, ruido)
    )

    # Centraliza o ruído em torno de zero.
    ruido = ImageChops.subtract(
        ruido,
        Image.new("RGB", imagem.size, (128, 128, 128))
    )

    ruido = ImageEnhance.Brightness(
        ruido
    ).enhance(intensidade * 2)

    resultado = ImageChops.add(
        imagem,
        ruido
    )

    return resultado
