import argparse
import sys

import rclpy

from .busca import ESTRATEGIAS
from .cliente import ClienteLabirinto
from .estados import Contexto, Reiniciar, rodar


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--algoritmo', choices=ESTRATEGIAS, default='astar')
    args, _ = parser.parse_known_args()

    rclpy.init()
    cliente = ClienteLabirinto('parte2')
    ctx = Contexto(cliente, ESTRATEGIAS[args.algoritmo](), log=cliente.get_logger().info)
    try:
        ok = rodar(Reiniciar(), ctx)
        if ok:
            ctx.log('O mapa construido reproduz a rota da parte 1')
    finally:
        cliente.destroy_node()
        rclpy.shutdown()
    sys.exit(0 if ok else 1)
