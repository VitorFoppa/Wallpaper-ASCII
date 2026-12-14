
from PIL import Image, ImageFilter, ImageEnhance, ImageOps


# Resolução do papel de parede.
LARGURA = 1366
ALTURA = 768


def carregar_imagem(caminho):
    """
    Carrega uma imagem e converte para RGB.

    Args:
        caminho: Caminho da imagem original.

    Returns:
        Objeto Image do Pillow.
    """

    imagem = Image.open(caminho)
    imagem = ImageOps.exif_transpose(imagem)
    imagem = imagem.convert("RGB")

    return imagem


def criar_fundo(imagem):
    """
    Cria um fundo preenchido com uma versão
    ampliada e desfocada da própria fotografia.
    """

    fundo = ImageOps.fit(
        imagem,
        (LARGURA, ALTURA),
        method=Image.Resampling.LANCZOS
    )

    fundo = fundo.filter(
        ImageFilter.GaussianBlur(radius=25)
    )

    # Escurece o fundo para destacar a fotografia.
    fundo = ImageEnhance.Brightness(fundo).enhance(0.35)

    return fundo


def preparar_imagem(caminho):
    """
    Prepara a fotografia para a resolução do monitor.

    A fotografia original permanece inteira no centro,
    enquanto o fundo desfocado preenche a tela.
    """

    imagem = carregar_imagem(caminho)

    print(f"Imagem original: {imagem.width}x{imagem.height}")

    # Redimensiona preservando a proporção.
    fotografia = ImageOps.contain(
        imagem,
        (LARGURA, ALTURA),
        method=Image.Resampling.LANCZOS
    )

    # Cria o fundo.
    resultado = criar_fundo(imagem)

    # Centraliza a fotografia.
    posicao_x = (LARGURA - fotografia.width) // 2
    posicao_y = (ALTURA - fotografia.height) // 2

    resultado.paste(
        fotografia,
        (posicao_x, posicao_y)
    )

    print(f"Imagem preparada: {LARGURA}x{ALTURA}")

    return resultado
