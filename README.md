# Navegação autônoma - Culling Games

Atividade ponderada de navegação em labirinto usando o simulador
[culling_games](https://github.com/rmnicola/culling_games).

O pacote `cg_solver` tem dois nós:

- `parte1`: pega o mapa pelo `/get_map`, calcula a menor rota até o alvo e move o robô por ela.
- `parte2`: explora o labirinto usando só os sensores, monta o mapa e mostra que ele é suficiente para refazer a rota da parte 1.

## Como rodar

Precisa do ROS 2 (testei no Jazzy) e do pygame (`sudo apt install python3-pygame`).

```bash
source /opt/ros/jazzy/setup.bash
git clone https://github.com/MerigoDavi/ponderada-s7-m8.git
cd ponderada-s7-m8
./scripts/setup.sh
source install/setup.bash
```

O `setup.sh` clona o simulador em `src/culling_games` e roda o `colcon build`.

Terminal 1:

```bash
ros2 run cg maze -- --map 1.csv
```

Terminal 2 (rodar os dois da mesma pasta, porque a parte 2 lê a rota salva pela parte 1):

```bash
ros2 run cg_solver parte1
ros2 run cg_solver parte2
```

Os dois aceitam `--algoritmo astar` (padrão) ou `--algoritmo bfs`.

Arquivos gerados em `resultados/`:

- `rota_parte1.csv`: células da rota da parte 1
- `mapa_construido.csv`: mapa montado na parte 2 (`?` = célula que o robô nunca viu)

Testes (não precisam do ROS):

```bash
cd src/cg_solver
python3 -m pytest test/
```

## Como funciona

O labirinto é tratado como um grafo: cada célula livre é um vértice, e duas
células livres vizinhas (cima, baixo, esquerda, direita) são ligadas por uma
aresta. Todo movimento custa 1.

### Parte 1

Com o mapa completo, a rota é calculada com A* usando a distância de Manhattan
como heurística. Como o robô só anda em 4 direções e cada passo custa 1, a
distância de Manhattan nunca é maior que o custo real, então o A* encontra a
menor rota. A BFS também encontra a menor rota (o grafo não tem pesos) e pode
ser usada no lugar do A* para comparar.

### Parte 2

O robô começa sem saber nada e usa as coordenadas relativas à posição inicial,
que é (0, 0). A exploração é uma DFS:

1. lê os sensores e guarda no mapa as 8 células em volta;
2. se tem vizinho livre ainda não visitado, vai para ele e empilha o movimento;
3. se não tem, desempilha e volta pelo caminho de onde veio;
4. quando a pilha esvazia, todas as células alcançáveis foram visitadas.

O robô nunca entra no alvo durante a exploração, porque o simulador encerra o
jogo quando isso acontece. O alvo é registrado quando aparece nos sensores.

Depois da exploração:

- a rota é calculada com A* só com o mapa construído;
- o labirinto é reiniciado;
- o mapa construído é comparado com o mapa real (o `/get_map` só é usado aqui, para conferir);
- cada célula da rota da parte 1 é procurada no mapa construído, e o tamanho das duas rotas é comparado;
- o robô percorre a rota calculada com o mapa construído até o alvo.

## Padrões de projeto

Usei dois padrões comportamentais.

State (`estados.py`): cada etapa do robô é uma classe com o método `executar`,
que faz a etapa e retorna a próxima. Parte 1: CarregarMapa, Planejar,
SalvarRota, SeguirRota. Parte 2: Reiniciar, Explorar, MontarMapa, Planejar,
Verificar, SeguirRota. Planejar e SeguirRota são usados nas duas partes.

Strategy (`busca.py`): A* e BFS têm o mesmo método `buscar(mapa, inicio, fim)`,
então dá para trocar o algoritmo pelo `--algoritmo` sem mudar o resto.

## Arquivos

Em `src/cg_solver/cg_solver/`:

- `labirinto.py`: constantes, direções e funções do grid
- `busca.py`: A* e BFS
- `estados.py`: etapas das partes 1 e 2
- `cliente.py`: nó ROS que chama os serviços e lê os sensores
- `parte1.py` e `parte2.py`: executáveis
