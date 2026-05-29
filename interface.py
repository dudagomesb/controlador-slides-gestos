"""
interface.py
------------
Desenha o feedback visual (HUD) sobre o frame da camera usando OpenCV.

Mostra:
  - o nome do gesto detectado e a acao correspondente (canto superior)
  - o ponteiro virtual (circulo colorido) quando o usuario aponta o dedo
  - uma legenda dos gestos disponiveis (canto inferior)

O ponteiro virtual e o nosso elemento de "realidade aumentada": um objeto
virtual desenhado em tempo real sobre a imagem real captada pela camera.
"""

import cv2

# Cores em BGR (padrao do OpenCV)
VERDE = (80, 200, 120)
AZUL = (220, 150, 40)
LARANJA = (40, 150, 240)
BRANCO = (245, 245, 245)
PRETO = (30, 30, 30)

FONTE = cv2.FONT_HERSHEY_SIMPLEX

LEGENDA = [
    "Mao aberta: proximo",
    "Punho: anterior",
    "Joinha: ultimo slide",
    "Paz (V): tela cheia",
    "Indicador: ponteiro",
]


def _caixa_texto(frame, texto, x, y, cor_fundo, cor_texto=BRANCO, escala=0.7):
    """Desenha um texto com um retangulo de fundo para legibilidade."""
    (w, h), _ = cv2.getTextSize(texto, FONTE, escala, 2)
    cv2.rectangle(frame, (x - 8, y - h - 10), (x + w + 8, y + 8), cor_fundo, -1)
    cv2.putText(frame, texto, (x, y), FONTE, escala, cor_texto, 2, cv2.LINE_AA)


def desenhar_hud(frame, gesto, feedback):
    """Desenha o painel de status no topo da tela."""
    altura, largura = frame.shape[:2]

    titulo = "Controlador de Slides por Gestos"
    _caixa_texto(frame, titulo, 20, 40, PRETO, BRANCO, escala=0.6)

    if gesto:
        texto = feedback if feedback else gesto.replace("_", " ").title()
        _caixa_texto(frame, f"Gesto: {texto}", 20, 80, VERDE, PRETO)
    else:
        _caixa_texto(frame, "Aguardando gesto...", 20, 80, (90, 90, 90))

    # Legenda no rodape
    y = altura - 20 - (len(LEGENDA) - 1) * 24
    for item in LEGENDA:
        cv2.putText(frame, item, (largura - 280, y), FONTE, 0.5, BRANCO, 1, cv2.LINE_AA)
        y += 24


def desenhar_ponteiro(frame, x, y):
    """
    Desenha o ponteiro virtual (estilo laser) na posicao da ponta do indicador.
    Este e o componente de realidade aumentada do projeto.
    """
    cv2.circle(frame, (x, y), 18, LARANJA, 2)
    cv2.circle(frame, (x, y), 6, LARANJA, -1)
