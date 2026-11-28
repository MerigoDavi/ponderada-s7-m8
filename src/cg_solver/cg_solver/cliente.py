import time

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from cg_interfaces.msg import RobotSensors
from cg_interfaces.srv import GetMap, MoveCmd, Reset

from .labirinto import ALVO, ROBO, SENSORES, encontrar


class ClienteLabirinto(Node):

    def __init__(self, nome):
        super().__init__(nome)
        self.cli_mover = self.create_client(MoveCmd, 'move_command')
        self.cli_mapa = self.create_client(GetMap, 'get_map')
        self.cli_reset = self.create_client(Reset, 'reset')
        self.create_subscription(RobotSensors, '/culling_games/robot_sensors',
                                 self.receber_sensores, qos_profile_sensor_data)
        self.sensores = None
        self.mensagens = 0

        for cli in (self.cli_mover, self.cli_mapa, self.cli_reset):
            while not cli.wait_for_service(timeout_sec=2.0):
                self.get_logger().info('Esperando o simulador (ros2 run cg maze)...')

    def chamar(self, cli, req):
        futuro = cli.call_async(req)
        rclpy.spin_until_future_complete(self, futuro)
        return futuro.result()

    def pegar_mapa(self):
        resp = self.chamar(self.cli_mapa, GetMap.Request())
        linhas, colunas = resp.occupancy_grid_shape
        dados = list(resp.occupancy_grid_flattened)
        return [dados[i * colunas:(i + 1) * colunas] for i in range(linhas)]

    def mover(self, direcao):
        resp = self.chamar(self.cli_mover, MoveCmd.Request(direction=direcao))
        pos = (int(resp.robot_pos[0]), int(resp.robot_pos[1]))
        alvo = (int(resp.target_pos[0]), int(resp.target_pos[1]))
        return resp.success, pos, alvo

    def reiniciar(self, inicio=None):
        self.chamar(self.cli_reset, Reset.Request(is_random=False))
        # o simulador so aplica o reset no proximo frame do pygame
        while True:
            mapa = self.pegar_mapa()
            robo = encontrar(mapa, ROBO)
            if encontrar(mapa, ALVO) and (inicio is None or robo == inicio):
                break
            time.sleep(0.1)
        time.sleep(0.5)

    def receber_sensores(self, msg):
        self.sensores = {nome: getattr(msg, nome) for nome in SENSORES}
        self.mensagens += 1

    def ler_sensores(self):
        # joga fora o que ficou na fila de antes do movimento
        while True:
            antes = self.mensagens
            rclpy.spin_once(self, timeout_sec=0)
            if self.mensagens == antes:
                break
        esperado = self.mensagens + 2
        while self.mensagens < esperado:
            rclpy.spin_once(self, timeout_sec=0.1)
        return self.sensores
