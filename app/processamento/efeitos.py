
from PIL import Image, ImageDraw, ImageEnhance


def aplicar_scanlines(imagem, espacamento=3, intensidade=0.65):
    """
    Aplica linhas horizontais escuras para simular
    scanlines de um monitor CRT.

    Args:
        imagem: imagem original.
        espacamento: distância entre as linhas.
        intensidade: intensidade do escurecimento (0 a 1).
    """

    if espacamento < 2:
        raise ValueError("O espaçamento mínimo é 2.")

    if not 0 <= intensidade <= 1:
        raise ValueError("A intensidade deve estar entre 0 e 1.")

    imagem = imagem.convert("RGB")

    # Cria uma versão escurecida da imagem.
    imagem_escurecida = ImageEnhance.Brightness(
        imagem
    ).enhance(1 - intensidade)

    # Cria uma máscara para definir onde as linhas aparecem.
    mascara = Image.new("L", imagem.size, 0)
    desenho = ImageDraw.Draw(mascara)

    # Desenha linhas horizontais.
    for y in range(0, imagem.height, espacamento):
        desenho.line(
            (0, y, imagem.width, y),
            fill=255,
            width=1
        )

    # Aplica o escurecimento somente nas linhas.
    resultado = Image.composite(
        imagem_escurecida,
        imagem,
        mascara
    )

    return resultado
