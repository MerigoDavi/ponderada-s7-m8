import os
import time

from .labirinto import ALVO, ROBO, encontrar, rota_para_comandos, salvar_csv


class Contexto:

    def __init__(self, cliente, estrategia, pasta='resultados', log=print, atraso=0.05):
        self.cliente = cliente
        self.estrategia = estrategia
        self.pasta = pasta
        self.log = log
        self.atraso = atraso
        self.mapa = None
        self.inicio = None
        self.alvo = None
        self.rota = None
        self.comandos = None
        self.sucesso = True


class Estado:

    def executar(self, ctx):
        raise NotImplementedError


def rodar(estado, ctx):
    while estado is not None:
        estado = estado.executar(ctx)
    return ctx.sucesso


# Estados usados nas duas partes

class Planejar(Estado):

    def __init__(self, proximo):
        self.proximo = proximo

    def executar(self, ctx):
        ctx.rota = ctx.estrategia.buscar(ctx.mapa, ctx.inicio, ctx.alvo)
        if ctx.rota is None:
            raise RuntimeError('Nao existe caminho ate o alvo')
        ctx.comandos = rota_para_comandos(ctx.rota)
        ctx.log(f'{ctx.estrategia.nome}: rota com {len(ctx.comandos)} passos')
        return self.proximo


class SeguirRota(Estado):

    def __init__(self):
        self.passo = 0

    def executar(self, ctx):
        direcao = ctx.comandos[self.passo]
        ok, pos, alvo = ctx.cliente.mover(direcao)
        if not ok:
            raise RuntimeError(f'Movimento {self.passo + 1} ({direcao}) bateu na parede')
        self.passo += 1
        time.sleep(ctx.atraso)
        if self.passo < len(ctx.comandos):
            return self
        chegou = pos == alvo
        ctx.sucesso = ctx.sucesso and chegou
        ctx.log('Alvo alcancado!' if chegou else 'A rota terminou fora do alvo')
        return None


# Parte 1

class CarregarMapa(Estado):

    def executar(self, ctx):
        mapa = ctx.cliente.pegar_mapa()
        if encontrar(mapa, ALVO) is None:
            ctx.log('O jogo ja tinha terminado, reiniciando o labirinto')
            ctx.cliente.reiniciar()
            mapa = ctx.cliente.pegar_mapa()
        ctx.mapa = mapa
        ctx.inicio = encontrar(mapa, ROBO)
        ctx.alvo = encontrar(mapa, ALVO)
        ctx.log(f'Robo em {ctx.inicio}, alvo em {ctx.alvo}')
        return Planejar(SalvarRota())


class SalvarRota(Estado):

    def executar(self, ctx):
        os.makedirs(ctx.pasta, exist_ok=True)
        salvar_csv(os.path.join(ctx.pasta, 'rota_parte1.csv'), ctx.rota)
        return SeguirRota()
