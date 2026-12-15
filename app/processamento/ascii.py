
from pathlib import Path
from math import ceil

from PIL import (
    Image,
    ImageDraw,
    ImageFont,
    ImageOps,
    ImageEnhance
)


# Caracteres organizados da menor para a maior densidade visual.
CARACTERES = " .'`^,:;Il!i><~+_-?][}{1)(|/\\tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

TAMANHO_FONTE = 7

COR_FUNDO = (0, 0, 0)


def carregar_fonte(tamanho):
    """
    Carrega uma fonte monoespaçada para desenhar
    os caracteres ASCII.
    """

    caminhos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
    ]

    for caminho in caminhos:

        if Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)

    raise FileNotFoundError(
        "Nenhuma fonte monoespaçada compatível foi encontrada."
    )


def mapear_caractere(luminosidade):
    """
    Converte a luminosidade de um pixel em um caractere ASCII.

    Pixels escuros recebem caracteres menos densos.
    Pixels claros recebem caracteres mais densos.
    """

    indice = round(
        luminosidade * (len(CARACTERES) - 1) / 255
    )

    return CARACTERES[indice]


def converter_para_ascii(
    imagem,
    tamanho_fonte=TAMANHO_FONTE
):
    """
    Converte uma imagem em arte ASCII colorida.

    A luminosidade determina o caractere utilizado.
    A cor original da região determina a cor do caractere.

    Dessa forma, preservamos as cores da fotografia
    sem perder a estrutura visual da conversão ASCII.
    """

    # Mantém a imagem original em RGB.
    imagem_colorida = imagem.convert("RGB")

    # Cria uma versão em escala de cinza para analisar
    # a luminosidade e determinar os caracteres.
    imagem_cinza = ImageOps.grayscale(imagem_colorida)

    # Melhora a distribuição de luminosidade.
    imagem_cinza = ImageOps.autocontrast(
        imagem_cinza,
        cutoff=1
    )

    imagem_cinza = ImageEnhance.Contrast(
        imagem_cinza
    ).enhance(1.25)

    # Carrega a fonte.
    fonte = carregar_fonte(tamanho_fonte)

    # Calcula as dimensões de cada caractere.
    largura_caractere = ceil(
        fonte.getlength("M")
    )

    caixa = fonte.getbbox("M")

    altura_caractere = caixa[3] - caixa[1]

    # Calcula a quantidade de caracteres.
    colunas = imagem_colorida.width // largura_caractere
    linhas = imagem_colorida.height // altura_caractere

    # Reduz a imagem em escala de cinza para determinar
    # quais caracteres serão utilizados.
    grade_luminosidade = imagem_cinza.resize(
        (colunas, linhas),
        Image.Resampling.BOX
    )

    # Reduz a imagem colorida para obter a cor média
    # correspondente a cada caractere.
    grade_cores = imagem_colorida.resize(
        (colunas, linhas),
        Image.Resampling.BOX
    )

    pixels_luminosidade = grade_luminosidade.load()
    pixels_cores = grade_cores.load()

    # Cria a imagem final mantendo as dimensões originais.
    resultado = Image.new(
        "RGB",
        imagem_colorida.size,
        COR_FUNDO
    )

    desenho = ImageDraw.Draw(resultado)

    # Percorre a grade e desenha os caracteres.
    for y in range(linhas):

        for x in range(colunas):

            # Determina o caractere pela luminosidade.
            luminosidade = pixels_luminosidade[x, y]

            caractere = mapear_caractere(
                luminosidade
            )

            # Recupera a cor média da região original.
            cor = pixels_cores[x, y]

            # Calcula a posição do caractere.
            posicao_x = x * largura_caractere
            posicao_y = y * altura_caractere

            # Desenha o caractere utilizando a cor original.
            desenho.text(
                (
                    posicao_x,
                    posicao_y - caixa[1]
                ),
                caractere,
                font=fonte,
                fill=cor
            )

    print(
        f"Grade ASCII: {colunas} colunas x {linhas} linhas"
    )

    return resultado
