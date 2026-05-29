"""
gestos.py
---------
Reconhecimento de gestos da mao a partir dos 21 landmarks do MediaPipe Hands.

A logica e puramente geometrica (nao precisa treinar modelo nenhum):
para cada dedo, decidimos se ele esta "levantado" comparando a posicao
da ponta com a articulacao logo abaixo dela.

Indices dos landmarks do MediaPipe (mao):
    0  = pulso
    4  = ponta do polegar       3 = articulacao do polegar (IP)
    8  = ponta do indicador     6 = articulacao do indicador (PIP)
    12 = ponta do medio         10 = articulacao do medio (PIP)
    16 = ponta do anelar        14 = articulacao do anelar (PIP)
    20 = ponta do mindinho      18 = articulacao do mindinho (PIP)
"""

# Pontas e articulacoes de cada dedo (exceto polegar, tratado a parte)
DEDOS = {
    "indicador": (8, 6),
    "medio": (12, 10),
    "anelar": (16, 14),
    "mindinho": (20, 18),
}


def dedos_levantados(landmarks, mao="Right"):
    """
    Recebe a lista de 21 landmarks (cada um com .x e .y normalizados de 0 a 1)
    e devolve um dicionario {nome_do_dedo: True/False}.

    Em coordenadas de imagem o eixo Y cresce para BAIXO, entao um dedo esta
    levantado quando a ponta esta ACIMA (y menor) da articulacao.
    O polegar abre para o lado, entao comparamos o eixo X.
    """
    estado = {}

    # Dedos verticais: ponta acima da articulacao = levantado
    for nome, (ponta, base) in DEDOS.items():
        estado[nome] = landmarks[ponta].y < landmarks[base].y

    # Polegar: abre horizontalmente. O lado depende de qual mao e.
    if mao == "Right":
        estado["polegar"] = landmarks[4].x < landmarks[3].x
    else:
        estado["polegar"] = landmarks[4].x > landmarks[3].x

    return estado


def classificar_gesto(landmarks, mao="Right"):
    """
    Traduz o estado dos dedos em um nome de gesto.
    Devolve uma string (ex: "mao_aberta") ou None se nenhum gesto bate.
    """
    d = dedos_levantados(landmarks, mao)

    polegar = d["polegar"]
    indicador = d["indicador"]
    medio = d["medio"]
    anelar = d["anelar"]
    mindinho = d["mindinho"]

    qtd = sum([polegar, indicador, medio, anelar, mindinho])

    # Mao totalmente aberta (5 dedos)
    if qtd == 5:
        return "mao_aberta"

    # Punho fechado (nenhum dedo)
    if qtd == 0:
        return "punho"

    # So o indicador levantado -> ponteiro virtual
    if indicador and not medio and not anelar and not mindinho:
        return "apontar"

    # Indicador + medio (sinal de paz / V) -> zoom
    if indicador and medio and not anelar and not mindinho:
        return "paz"

    # So o polegar (joinha) -> ultimo slide (gesto personalizado da equipe!)
    if polegar and not indicador and not medio and not anelar and not mindinho:
        return "joinha"

    return None


def ponta_indicador(landmarks, largura, altura):
    """
    Devolve as coordenadas em PIXELS da ponta do indicador (landmark 8).
    Usado para desenhar o ponteiro virtual na tela.
    """
    lm = landmarks[8]
    return int(lm.x * largura), int(lm.y * altura)
