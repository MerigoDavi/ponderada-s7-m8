#!/bin/bash
# baixa o simulador e compila
cd "$(dirname "$0")/.."
if [ ! -d src/culling_games ]; then
  git clone https://github.com/rmnicola/culling_games src/culling_games
fi
colcon build
