import heapq
from collections import deque

from .labirinto import DIRECOES, passavel, somar


class EstrategiaBusca:
    nome = ''

    def buscar(self, mapa, inicio, fim):
        raise NotImplementedError

    def _montar_rota(self, pais, fim):
        rota = [fim]
        while pais[rota[-1]] is not None:
            rota.append(pais[rota[-1]])
        return rota[::-1]


class BuscaLargura(EstrategiaBusca):
    nome = 'BFS'

    def buscar(self, mapa, inicio, fim):
        pais = {inicio: None}
        fila = deque([inicio])
        while fila:
            atual = fila.popleft()
            if atual == fim:
                return self._montar_rota(pais, fim)
            for d in DIRECOES.values():
                prox = somar(atual, d)
                if prox not in pais and passavel(mapa, prox):
                    pais[prox] = atual
                    fila.append(prox)
        return None


class BuscaAEstrela(EstrategiaBusca):
    nome = 'A*'

    def buscar(self, mapa, inicio, fim):
        def h(pos):
            return abs(pos[0] - fim[0]) + abs(pos[1] - fim[1])

        custo = {inicio: 0}
        pais = {inicio: None}
        abertos = [(h(inicio), inicio)]
        while abertos:
            _, atual = heapq.heappop(abertos)
            if atual == fim:
                return self._montar_rota(pais, fim)
            for d in DIRECOES.values():
                prox = somar(atual, d)
                novo_custo = custo[atual] + 1
                if passavel(mapa, prox) and novo_custo < custo.get(prox, float('inf')):
                    custo[prox] = novo_custo
                    pais[prox] = atual
                    heapq.heappush(abertos, (novo_custo + h(prox), prox))
        return None


ESTRATEGIAS = {
    'astar': BuscaAEstrela,
    'bfs': BuscaLargura,
}
