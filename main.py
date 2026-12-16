# Welcome to
# __________         __    __  .__                               __
# \______   \_____ _/  |__/  |_|  |   ____   ______ ____ _____  |  | __ ____
#  |    |  _/\__  \\   __\   __\  | _/ __ \ /  ___//    \\__  \ |  |/ // __ \
#  |    |   \ / __ \|  |  |  | |  |_\  ___/ \___ \|   |  \/ __ \|    <\  ___/
#  |________/(______/__|  |__| |____/\_____>______>___|__(______/__|__\\_____>
#
# This file can be a nice home for your Battlesnake logic and helper functions.
#
# To get you started we've included code to prevent your Battlesnake from moving backwards.
# For more info see docs.battlesnake.com

import random
import typing


# info is called when you create your Battlesnake on play.battlesnake.com
# and controls your Battlesnake's appearance
# TIP: If you open your Battlesnake URL in a browser you should see this data
def info() -> typing.Dict:
    print("INFO")

    return {
        "apiversion": "1",
        "author": "",  # TODO: Your Battlesnake Username
        "color": "#39C549",  # TODO: Choose color
        "head": "evil",  # TODO: Choose head
        "tail": "bolt",  # TODO: Choose tail
    }


# start is called when your Battlesnake begins a game
def start(game_state: typing.Dict):
    print("GAME START")


# end is called when your Battlesnake finishes a game
def end(game_state: typing.Dict):
    print("GAME OVER\n")

def avoidCollision(my_head, my_body, move_x, move_y):
    if(len(my_body) <= 2):
        print(f"Early out len:{len(my_body)}")
        return True

    #bunched up on one square at start
    if(my_body[1] == my_body[2]):
        return True

    new_head_x = my_head["x"] + move_x
    new_head_y = my_head["y"] + move_y

    #print(f"move: {move_x}/{move_y}")
    # skip head and neck
    for segment in my_body[2:]:
        segment_x = segment["x"]
        segment_y = segment["y"]
        #print(f"new head x: {new_head_x}, new head y: {new_head_y}")
        #print(f"segment x: {segment_x}, segment y: {segment_y}")
        hit = segment_x == new_head_x and segment_y == new_head_y
        if hit == True:
            return False

    return True

def avoidsBoundaries(new_head, board_width, board_height):
    if(new_head["x"] >= board_width):
        return False
    if(new_head["x"] < 0):
        return False
    if(new_head["y"] >= board_height):
        return False
    if(new_head["y"] < 0):
        return False

    return True


def getSafeMoves(game_state: typing.Dict):
    is_move_safe = {"up": True, "down": True, "left": True, "right": True}
    
    # We've included code to prevent your Battlesnake from moving backwards
    my_head = game_state["you"]["body"][0]  # Coordinates of your head
    my_neck = game_state["you"]["body"][1]  # Coordinates of your "neck"

    if my_neck["x"] < my_head["x"]:  # Neck is left of head, don't move left
        is_move_safe["left"] = False

    elif my_neck["x"] > my_head["x"]:  # Neck is right of head, don't move right
        is_move_safe["right"] = False

    elif my_neck["y"] < my_head["y"]:  # Neck is below head, don't move down
        is_move_safe["down"] = False

    elif my_neck["y"] > my_head["y"]:  # Neck is above head, don't move up
        is_move_safe["up"] = False

    # TODO: Step 1 - Prevent your Battlesnake from moving out of bounds
    board_width = game_state['board']['width']
    board_height = game_state['board']['height']

    is_move_safe["left"] = False if not is_move_safe["left"] else my_head["x"] - 1 > 0
    is_move_safe["right"] = False if not is_move_safe["right"] else my_head["x"] + 1 < board_width
    is_move_safe["up"] = False if not is_move_safe["up"] else my_head["y"] + 1 < board_height
    head = my_head["y"]
    #print(f"up: head: {head}, board height: {board_height}")
    is_move_safe["down"] = False if not is_move_safe["down"] else my_head["y"] - 1 > 0

    # TODO: Step 2 - Prevent your Battlesnake from colliding with itself

    my_body = game_state['you']['body']
    for move, isSafe in is_move_safe.items():
            if isSafe:
                move_x = 0
                move_y = 0
                if move == "up":
                    move_y = 1
                if move == "down":
                    move_y = -1
                if move == "right":
                    move_x = 1
                if move == "left":
                    move_x = -1

                is_move_safe[move] = avoidCollision( my_head, my_body, move_x, move_y)

    # TODO: Step 3 - Prevent your Battlesnake from colliding with other Battlesnakes
    # opponents = game_state['board']['snakes']

    # Are there any safe moves left?
    safe_moves = []
    for move, isSafe in is_move_safe.items():
        if isSafe:
            safe_moves.append(move)
            print(f"Added Save move {move}")


    return safe_moves


# move is called on every turn and returns your next move
# Valid moves are "up", "down", "left", or "right"
# See https://docs.battlesnake.com/api/example-move for available data
def move(game_state: dict) -> dict:
    safe_moves = getSafeMoves(game_state)

    if len(safe_moves) == 0:
        print(f"MOVE {game_state['turn']}: No safe moves detected! Moving down")
        return {"move": "down"}

    # Step 4 - Move towards food instead of random, to regain health and survive longer
    food: list[dict[str, int]] = game_state['board']['food']
    if len(food) > 0:
        next_move = move_towards_food(game_state, safe_moves)
    else:
        # Choose a random move from the safe ones
        next_move = random.choice(safe_moves)

    print(f"MOVE {game_state['turn']}: {next_move}")
    return {"move": next_move}


def move_towards_food(game_state: dict, safe_moves: list[str]) -> str:
    food: list[dict[str, int]] = game_state['board']['food']
    head: dict[str, int] = game_state['you']['head']
    food_distances: list[int] = []
    for f in food:
        dist_x = abs(f["x"] - head["x"])
        dist_y = abs(f["y"] - head["y"])
        dist = dist_x + dist_y
        food_distances.append(dist)

    smallest_distance = min(food_distances)
    nearest_food = food[food_distances.index(smallest_distance)]
    print(f"NEAREST FOOD: {nearest_food}")

    move_distances: list[int] = []
    for sm in safe_moves:
        dx = -1 if sm == "left" else 1 if sm == "right" else 0
        dy = -1 if sm == "down" else 1 if sm == "up" else 0
        new_x = head["x"] + dx
        new_y = head["y"] + dy
        dist_x = abs(nearest_food["x"] - new_x)
        dist_y = abs(nearest_food["y"] - new_y)
        dist = dist_x + dist_y
        move_distances.append(dist)

    smallest_distance_move = min(move_distances)
    best_move = safe_moves[move_distances.index(smallest_distance_move)]
    print(f"BEST MOVE TOWARDS FOOD: {best_move}")

    return best_move


# Start server when `python main.py` is run
if __name__ == "__main__":
    from server import run_server

    run_server({"info": info, "start": start, "move": move, "end": end})
