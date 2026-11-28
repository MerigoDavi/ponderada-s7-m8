import csv

LIVRE = 'f'
PAREDE = 'b'
ROBO = 'r'
ALVO = 't'
DESCONHECIDO = '?'

DIRECOES = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1),
}

OPOSTA = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}

SENSORES = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1),
    'up_left': (-1, -1),
    'up_right': (-1, 1),
    'down_left': (1, -1),
    'down_right': (1, 1),
}


def somar(pos, delta):
    return pos[0] + delta[0], pos[1] + delta[1]


def encontrar(mapa, valor):
    for i, linha in enumerate(mapa):
        for j, celula in enumerate(linha):
            if celula == valor:
                return i, j
    return None


def passavel(mapa, pos):
    i, j = pos
    if i < 0 or j < 0 or i >= len(mapa) or j >= len(mapa[0]):
        return False
    return mapa[i][j] in (LIVRE, ROBO, ALVO)


def rota_para_comandos(rota):
    comandos = []
    for atual, prox in zip(rota, rota[1:]):
        delta = (prox[0] - atual[0], prox[1] - atual[1])
        for nome, d in DIRECOES.items():
            if d == delta:
                comandos.append(nome)
    return comandos


def salvar_csv(caminho, linhas):
    with open(caminho, 'w', newline='') as f:
        csv.writer(f).writerows(linhas)


def ler_csv(caminho):
    with open(caminho) as f:
        return [linha for linha in csv.reader(f) if linha]
