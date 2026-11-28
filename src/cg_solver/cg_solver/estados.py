import os
import time

from .labirinto import (ALVO, DESCONHECIDO, DIRECOES, LIVRE, OPOSTA, ROBO,
                        SENSORES, encontrar, ler_csv, passavel,
                        rota_para_comandos, salvar_csv, somar)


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
        self.origem = None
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


# Parte 2

class Reiniciar(Estado):

    def executar(self, ctx):
        ctx.cliente.reiniciar()
        return Explorar()


class Explorar(Estado):
    """DFS: avanca para um vizinho livre ainda nao visitado; sem opcao, volta um passo."""

    def __init__(self):
        self.pos = (0, 0)
        self.conhecido = {(0, 0): LIVRE}
        self.visitados = {(0, 0)}
        self.lidos = set()
        self.pilha = []
        self.passos = 0
        self.deslocamento = None

    def executar(self, ctx):
        if self.pos not in self.lidos:
            self.ler_sensores(ctx)

        for direcao, d in DIRECOES.items():
            vizinho = somar(self.pos, d)
            if vizinho not in self.visitados and self.conhecido.get(vizinho) == LIVRE:
                self.mover(ctx, direcao)
                self.pilha.append(direcao)
                self.visitados.add(self.pos)
                return self

        if self.pilha:
            self.mover(ctx, OPOSTA[self.pilha.pop()])
            return self

        ctx.log(f'Exploracao terminou em {self.passos} passos, '
                f'{len(self.conhecido)} celulas conhecidas')
        return MontarMapa(self)

    def ler_sensores(self, ctx):
        leitura = ctx.cliente.ler_sensores()
        for nome, d in SENSORES.items():
            self.conhecido[somar(self.pos, d)] = leitura[nome]
        self.lidos.add(self.pos)

    def mover(self, ctx, direcao):
        ok, pos_real, _ = ctx.cliente.mover(direcao)
        if not ok:
            raise RuntimeError(f'Movimento inesperado bloqueado: {direcao}')
        self.pos = somar(self.pos, DIRECOES[direcao])
        self.passos += 1
        # posicao absoluta so e guardada para comparar com o mapa real no final
        self.deslocamento = (pos_real[0] - self.pos[0], pos_real[1] - self.pos[1])


class MontarMapa(Estado):

    def __init__(self, exploracao):
        self.exploracao = exploracao

    def executar(self, ctx):
        conhecido = self.exploracao.conhecido
        linhas = [p[0] for p in conhecido]
        colunas = [p[1] for p in conhecido]
        i0, j0 = min(linhas), min(colunas)
        ctx.mapa = [[conhecido.get((i, j), DESCONHECIDO)
                     for j in range(j0, max(colunas) + 1)]
                    for i in range(i0, max(linhas) + 1)]
        ctx.inicio = (-i0, -j0)
        ctx.alvo = encontrar(ctx.mapa, ALVO)
        if ctx.alvo is None:
            raise RuntimeError('O alvo nao foi encontrado na exploracao')

        # origem do mapa construido em coordenadas do simulador
        di, dj = self.exploracao.deslocamento
        ctx.origem = (i0 + di, j0 + dj)

        os.makedirs(ctx.pasta, exist_ok=True)
        salvar_csv(os.path.join(ctx.pasta, 'mapa_construido.csv'), ctx.mapa)
        return Planejar(Verificar())


class Verificar(Estado):

    def executar(self, ctx):
        oi, oj = ctx.origem
        inicio_real = (ctx.inicio[0] + oi, ctx.inicio[1] + oj)
        ctx.cliente.reiniciar(inicio_real)

        real = ctx.cliente.pegar_mapa()
        erros = 0
        for i, linha in enumerate(ctx.mapa):
            for j, celula in enumerate(linha):
                valor_real = real[i + oi][j + oj]
                if valor_real == ROBO:
                    valor_real = LIVRE
                if celula != DESCONHECIDO and celula != valor_real:
                    erros += 1
        ctx.log(f'Celulas diferentes do mapa real: {erros}')
        ctx.sucesso = erros == 0

        arquivo = os.path.join(ctx.pasta, 'rota_parte1.csv')
        if not os.path.exists(arquivo):
            ctx.log('rota_parte1.csv nao encontrado, rode a parte 1 antes para comparar')
            return SeguirRota()

        rota1 = [(int(i) - oi, int(j) - oj) for i, j in ler_csv(arquivo)]
        fora = [p for p in rota1 if not passavel(ctx.mapa, p)]
        mesmo_tamanho = len(rota1) == len(ctx.rota)
        ctx.log(f'Rota da parte 1: {len(rota1) - 1} passos, '
                f'{len(fora)} celulas fora do mapa construido, '
                f'mesmo tamanho: {"sim" if mesmo_tamanho else "nao"}')
        ctx.sucesso = ctx.sucesso and not fora and mesmo_tamanho
        return SeguirRota()
