
from PIL import Image

# Resoluções internas para cada nível de pixelização.
RESOLUCOES = {
    "baixa": (32, 18),
    "intermediaria": (85, 48),
    "alta": (342, 192),
}


def pixelizar_imagem(imagem, resolucao):
    """
    Reduz a imagem para uma resolução menor e depois
    amplia novamente para o tamanho original.

    NEAREST preserva os blocos de pixels, criando
    o efeito de pixelização sem suavização.
    """

    largura_original, altura_original = imagem.size

    # Reduz a imagem.
    imagem_reduzida = imagem.resize(
        resolucao,
        Image.Resampling.BOX
    )

    # Amplia para a resolução original sem suavizar.
    imagem_pixelizada = imagem_reduzida.resize(
        (largura_original, altura_original),
        Image.Resampling.NEAREST
    )

    return imagem_pixelizada


def gerar_niveis_pixelizacao(imagem):
    """
    Gera as três versões pixelizadas da fotografia.
    """

    resultados = {}

    for nome, resolucao in RESOLUCOES.items():

        print(
            f"Gerando nível {nome}: "
            f"{resolucao[0]}x{resolucao[1]}"
        )

        resultados[nome] = pixelizar_imagem(
            imagem,
            resolucao
        )

    return resultados
