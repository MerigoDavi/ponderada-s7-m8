import glob
import os

import pytest

from cg_solver.busca import BuscaAEstrela, BuscaLargura
from cg_solver.estados import CarregarMapa, Contexto, Reiniciar, rodar
from cg_solver.labirinto import (ALVO, DIRECOES, PAREDE, ROBO, SENSORES,
                                 encontrar, ler_csv, somar)

MAPAS = sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'maps', '*.csv')))


class SimuladorFalso:
    """Mesmas regras do Robot.py e do Game.py do culling_games."""

    def __init__(self, mapa):
        self.original = mapa
        self.reiniciar()

    def reiniciar(self, inicio=None):
        self.mapa = [linha[:] for linha in self.original]
        self.pos = encontrar(self.mapa, ROBO)
        self.alvo = encontrar(self.mapa, ALVO)
        self.venceu = False

    def pegar_mapa(self):
        return [linha[:] for linha in self.mapa]

    def mover(self, direcao):
        if self.venceu:
            return False, self.pos, self.pos
        prox = somar(self.pos, DIRECOES[direcao])
        ok = self.mapa[prox[0]][prox[1]] != PAREDE
        if ok:
            self.mapa[self.pos[0]][self.pos[1]] = 'f'
            self.mapa[prox[0]][prox[1]] = ROBO
            self.pos = prox
            self.venceu = prox == self.alvo
        return ok, self.pos, self.alvo

    def ler_sensores(self):
        return {nome: self.mapa[self.pos[0] + d[0]][self.pos[1] + d[1]]
                for nome, d in SENSORES.items()}


def contexto(sim, pasta, estrategia=None):
    return Contexto(sim, estrategia or BuscaAEstrela(), pasta=str(pasta),
                    log=lambda *_: None, atraso=0)


@pytest.mark.parametrize('arquivo', MAPAS, ids=os.path.basename)
def test_astar_e_bfs_tem_mesmo_tamanho(arquivo):
    mapa = ler_csv(arquivo)
    inicio, fim = encontrar(mapa, ROBO), encontrar(mapa, ALVO)
    assert len(BuscaAEstrela().buscar(mapa, inicio, fim)) == len(BuscaLargura().buscar(mapa, inicio, fim))


@pytest.mark.parametrize('arquivo', MAPAS, ids=os.path.basename)
def test_parte1_e_parte2(arquivo, tmp_path):
    sim = SimuladorFalso(ler_csv(arquivo))

    ctx1 = contexto(sim, tmp_path)
    assert rodar(CarregarMapa(), ctx1)
    assert sim.venceu

    ctx2 = contexto(sim, tmp_path)
    assert rodar(Reiniciar(), ctx2)
    assert sim.venceu
    assert len(ctx2.comandos) == len(ctx1.comandos)


def test_sem_caminho():
    mapa = [list('bbbbb'), list('brbtb'), list('bbbbb')]
    assert BuscaAEstrela().buscar(mapa, (1, 1), (1, 3)) is None
    assert BuscaLargura().buscar(mapa, (1, 1), (1, 3)) is None
