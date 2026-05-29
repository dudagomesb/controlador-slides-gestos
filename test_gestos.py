"""Teste rapido da logica de classificacao, sem precisar de camera."""
from gestos import classificar_gesto

class LM:
    def __init__(self, x, y):
        self.x, self.y = x, y

def mao(polegar_up, ind_up, med_up, ane_up, min_up, mao="Right"):
    """Constroi 21 landmarks ficticios com o estado desejado de cada dedo."""
    lm = [LM(0.5, 0.5) for _ in range(21)]
    # Polegar: tip=4, ip=3. Right -> levantado quando tip.x < ip.x
    lm[3] = LM(0.50, 0.5)
    lm[4] = LM(0.45 if polegar_up else 0.55, 0.5)
    # Demais dedos: tip acima (y menor) da pip = levantado
    for tip, pip, up in [(8,6,ind_up),(12,10,med_up),(16,14,ane_up),(20,18,min_up)]:
        lm[pip] = LM(0.5, 0.50)
        lm[tip] = LM(0.5, 0.30 if up else 0.60)
    return lm

casos = [
    ("mao_aberta", mao(1,1,1,1,1)),
    ("punho",      mao(0,0,0,0,0)),
    ("apontar",    mao(0,1,0,0,0)),
    ("paz",        mao(0,1,1,0,0)),
    ("joinha",     mao(1,0,0,0,0)),
]

ok = True
for esperado, landmarks in casos:
    obtido = classificar_gesto(landmarks, "Right")
    status = "OK " if obtido == esperado else "FALHOU"
    if obtido != esperado: ok = False
    print(f"  [{status}] esperado={esperado:12s} obtido={obtido}")

print("\nTodos os testes passaram!" if ok else "\nAlgum teste falhou.")
