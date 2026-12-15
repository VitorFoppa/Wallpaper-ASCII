
from pathlib import Path
from math import ceil

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

# Escala de caracteres: do mais escuro ao mais claro.
# Uma escala maior permite representar melhor as variações da imagem.
CARACTERES = " .'`^,:;Il!i><~+_-?][}{1)(|/\\tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

# Fonte menor = maior densidade de caracteres.
TAMANHO_FONTE = 7

COR_FUNDO = (0, 0, 0)


def carregar_fonte(tamanho):
    """Carrega uma fonte monoespaçada para manter o alinhamento ASCII."""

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
    """Seleciona um caractere conforme a luminosidade do pixel."""

    indice = round(
        luminosidade * (len(CARACTERES) - 1) / 255
    )

    return CARACTERES[indice]


def converter_para_ascii(imagem, tamanho_fonte=TAMANHO_FONTE):
    """Converte uma imagem para uma representação ASCII de alta densidade."""

    # Converte para escala de cinza.
    imagem_cinza = ImageOps.grayscale(imagem)

    # Ajusta o contraste sem clarear artificialmente as sombras.
    imagem_cinza = ImageOps.autocontrast(
        imagem_cinza,
        cutoff=1
    )

    imagem_cinza = ImageEnhance.Contrast(
        imagem_cinza
    ).enhance(1.25)

    fonte = carregar_fonte(tamanho_fonte)

    # Dimensões reais dos caracteres na fonte.
    largura_caractere = ceil(fonte.getlength("M"))

    caixa = fonte.getbbox("M")
    altura_caractere = caixa[3] - caixa[1]

    # Quantidade de caracteres que cabem na imagem.
    colunas = imagem.width // largura_caractere
    linhas = imagem.height // altura_caractere

    # Reduz a fotografia para a dimensão da grade ASCII.
    grade = imagem_cinza.resize(
        (colunas, linhas),
        Image.Resampling.BOX
    )

    pixels = grade.load()

    # Cria a imagem final.
    resultado = Image.new(
        "RGB",
        imagem.size,
        COR_FUNDO
    )

    desenho = ImageDraw.Draw(resultado)

    for y in range(linhas):
        for x in range(colunas):

            luminosidade = pixels[x, y]

            caractere = mapear_caractere(luminosidade)

            # Intensidade do caractere.
            # A luminosidade original controla a intensidade do caractere.
            intensidade = luminosidade

            cor = (
                intensidade,
                intensidade,
                intensidade
            )

            posicao_x = x * largura_caractere
            posicao_y = y * altura_caractere

            desenho.text(
                (posicao_x, posicao_y - caixa[1]),
                caractere,
                font=fonte,
                fill=cor
            )

    print(f"Grade ASCII: {colunas} colunas x {linhas} linhas")
    print(f"Total de caracteres: {colunas * linhas:,}")

    return resultado
