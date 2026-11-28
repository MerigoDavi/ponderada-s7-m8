import argparse
import sys

import rclpy

from .busca import ESTRATEGIAS
from .cliente import ClienteLabirinto
from .estados import CarregarMapa, Contexto, rodar


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--algoritmo', choices=ESTRATEGIAS, default='astar')
    args, _ = parser.parse_known_args()

    rclpy.init()
    cliente = ClienteLabirinto('parte1')
    ctx = Contexto(cliente, ESTRATEGIAS[args.algoritmo](), log=cliente.get_logger().info)
    try:
        ok = rodar(CarregarMapa(), ctx)
    finally:
        cliente.destroy_node()
        rclpy.shutdown()
    sys.exit(0 if ok else 1)
