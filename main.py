"""
main.py
-------
Controlador de apresentacoes por gestos das maos.

Pipeline:
    camera (OpenCV) -> MediaPipe Hands (21 landmarks)
                    -> classificacao do gesto (gestos.py)
                    -> acao no sistema (acoes.py)
                    -> feedback visual / ponteiro (interface.py)

Como usar:
    1. Abra sua apresentacao (PowerPoint ou PDF) em modo apresentacao.
    2. Rode este script:  python main.py
    3. Posicione a mao na frente da camera e faca os gestos.
    4. Pressione 'q' na janela da camera para sair.

Equipe: <preencham com os nomes>
Disciplina: Interacao Humano-Computador
"""

import cv2
import mediapipe as mp

from gestos import classificar_gesto, ponta_indicador
from acoes import ControladorAcoes
from interface import desenhar_hud, desenhar_ponteiro

# Configuracao do MediaPipe Hands
mp_maos = mp.solutions.hands
mp_desenho = mp.solutions.drawing_utils


def main():
    captura = cv2.VideoCapture(0)
    # Resolucao reduzida garante ~30fps e menos latencia
    captura.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    captura.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not captura.isOpened():
        print("Erro: nao foi possivel acessar a camera.")
        return

    controlador = ControladorAcoes()

    with mp_maos.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    ) as maos:

        print("Controlador iniciado. Pressione 'q' para sair.")

        while True:
            ok, frame = captura.read()
            if not ok:
                break

            # Espelha a imagem (fica mais natural, como um espelho)
            frame = cv2.flip(frame, 1)
            altura, largura = frame.shape[:2]

            # MediaPipe espera RGB; OpenCV trabalha em BGR
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            resultado = maos.process(rgb)

            gesto = None
            feedback = None

            if resultado.multi_hand_landmarks:
                mao_landmarks = resultado.multi_hand_landmarks[0]

                # Qual mao foi detectada (esquerda/direita)
                rotulo = "Right"
                if resultado.multi_handedness:
                    rotulo = resultado.multi_handedness[0].classification[0].label

                # Desenha o esqueleto da mao
                mp_desenho.draw_landmarks(
                    frame, mao_landmarks, mp_maos.HAND_CONNECTIONS
                )

                # Classifica o gesto
                gesto = classificar_gesto(mao_landmarks.landmark, rotulo)

                # Se for o gesto de apontar, desenha o ponteiro virtual (AR)
                if gesto == "apontar":
                    px, py = ponta_indicador(mao_landmarks.landmark, largura, altura)
                    desenhar_ponteiro(frame, px, py)

                # Executa a acao (com debounce)
                feedback = controlador.executar(gesto)

            # Desenha o painel de status
            desenhar_hud(frame, gesto, feedback)

            cv2.imshow("Controlador de Slides por Gestos", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    captura.release()
    cv2.destroyAllWindows()
    print("Encerrado.")


if __name__ == "__main__":
    main()
