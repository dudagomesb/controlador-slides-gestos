"""
acoes.py
--------
Mapeia cada gesto reconhecido para um comando no sistema operacional.

Usamos o pyautogui para simular teclas. As teclas escolhidas funcionam
tanto no PowerPoint quanto em visualizadores de PDF no modo apresentacao:
    seta direita / Page Down -> proximo slide
    seta esquerda / Page Up  -> slide anterior
    F5                       -> iniciar apresentacao / tela cheia
    End                      -> ultimo slide

O DEBOUNCE evita que um mesmo gesto seja disparado varias vezes seguidas
enquanto a mao continua na mesma posicao. So aceitamos um novo comando
depois de um intervalo minimo (COOLDOWN) E quando o gesto realmente muda.
"""

import time
import pyautogui

# pyautogui as vezes tem uma pausa interna entre acoes; deixamos curta.
pyautogui.PAUSE = 0.05
# Desliga o fail-safe que aborta ao levar o mouse pro canto (atrapalha o ponteiro).
pyautogui.FAILSAFE = False

# Tempo minimo (segundos) entre dois comandos aceitos
COOLDOWN = 0.8

# Mapa: nome do gesto -> (tecla a pressionar, texto pro feedback visual)
COMANDOS = {
    "mao_aberta": ("right", "Proximo slide"),
    "punho": ("left", "Slide anterior"),
    "joinha": ("end", "Ultimo slide"),
    "paz": ("f5", "Iniciar / tela cheia"),
    # "apontar" nao gera tecla: e o modo ponteiro, tratado no main.
}


class ControladorAcoes:
    """Guarda o estado do ultimo gesto para aplicar o debounce."""

    def __init__(self):
        self.ultimo_gesto = None
        self.ultimo_tempo = 0.0

    def executar(self, gesto):
        """
        Recebe o gesto atual. Se for um comando valido, ainda nao executado
        e o cooldown ja passou, dispara a tecla e devolve o texto de feedback.
        Caso contrario devolve None.
        """
        agora = time.time()

        # Modo ponteiro nao dispara tecla
        if gesto == "apontar":
            return "Ponteiro ativo"

        if gesto not in COMANDOS:
            # Mao saiu / gesto nao reconhecido: libera o proximo comando
            self.ultimo_gesto = None
            return None

        # So dispara se o gesto mudou OU se ja passou o cooldown
        mudou = gesto != self.ultimo_gesto
        passou_cooldown = (agora - self.ultimo_tempo) >= COOLDOWN

        if mudou and passou_cooldown:
            tecla, texto = COMANDOS[gesto]
            pyautogui.press(tecla)
            self.ultimo_gesto = gesto
            self.ultimo_tempo = agora
            return texto

        return None
