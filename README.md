# Python-Arcade-Topdown-Shooter
Utilizing Python Arcade framework, we are attempting to create a simple top down shooter, akin to retro arcade games from the 80s-90s

## Run the game

Install Python 3, then clone this repository and open the project folder in a terminal. On macOS or Linus, run these commands one at a time:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install arcade == 3.3.3
python enemy_demo.py
```
The plan sprites come with Arcade. The game generates the ocean background when it starts.

Note - If python arcade is already downloaded inside .venv, then run this command:
''' bash
python enemy_demo.py
'''

## How to play

Fly the blue hero over the ocean, shoot down orange enemy planes, and dodge their yellow bullets.

- **Arrow keys** move the hero.
- **Space** fires from the hero's current position.
- **Esc** close the game.

A hit from an enemy bullet ends the round. 
When **GAME OVER** appears, press **Esc** and rerun `python enemy_demo.py` to play again. 

ENJOY... 😄
