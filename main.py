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
import copy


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

def avoidsCollisionsWithBody(new_head_x, new_head_y, body):
    for segment in body:
        segment_x = segment["x"]
        segment_y = segment["y"]
        #print(f"new head x: {new_head_x}, new head y: {new_head_y}")
        #print(f"segment x: {segment_x}, segment y: {segment_y}")
        hit = segment_x == new_head_x and segment_y == new_head_y
        if hit == True:
            return False
    
    return True

def avoidsCollisionWithBodies(new_head_x, new_head_y, game_state, myBody):
    if not avoidsCollisionsWithBody(new_head_x, new_head_y, myBody[:-1]):
        return False
    
    for snake in game_state["board"]["snakes"]:
        # Ignore tail, as it moves
        # Ignoreing Tail FAILS if enemy eats...
        if not avoidsCollisionsWithBody(new_head_x, new_head_y, snake["body"][:-1]):
            return False

    return True


def avoidsBoundaries(new_head_x, new_head_y, board_width, board_height):
    if(new_head_x >= board_width):
        return False
    if(new_head_x < 0):
        return False
    if(new_head_y >= board_height):
        return False
    if(new_head_y < 0):
        return False

    return True

def isMoveSafeRecursive(my_head_x, my_head_y, game_state, myBody, recursionCount, maxRecursion, prevMove):
    #print(f"Recursion: {recursionCount}, head_x: {my_head_x}, head_y {my_head_y}")
    if recursionCount > maxRecursion:
            return maxRecursion
    
    moves = {"up", "down", "left", "right"}
    safe_moves = []
    for move in moves:
        move_x = 0
        move_y = 0
        if move == "up":
            move_y = 1
            if prevMove == "down":
                continue
            #print("up recursive")
        if move == "down":
            move_y = -1
            if prevMove == "up":
                continue
            #print("down")
        if move == "right":
            move_x = 1
            if prevMove == "left":
                continue
            #print("right")
        if move == "left":
            move_x = -1
            if prevMove == "right":
                continue
            #print("left")

        new_head_x = my_head_x + move_x
        new_head_y = my_head_y + move_y

        board_width = game_state['board']['width']
        board_height = game_state['board']['height']
        if not (avoidsBoundaries(new_head_x, new_head_y, board_width, board_height)):
            #print(f"Boundary Collisison on {move}")
            continue

        if not (avoidsCollisionWithBodies(new_head_x, new_head_y, game_state, myBody)):
            #print(f"Body Collisison on {move}")
            continue

        recursionCount = recursionCount +1;
        #print(f"go deeper on {move}")
        newBody = copy.deepcopy(myBody)
        newBody.append({"x":new_head_x, "y":new_head_y})
        safe_moves.append(isMoveSafeRecursive(new_head_x, new_head_y, game_state, newBody, recursionCount, maxRecursion, prevMove=move))

    #print(f"Return safe moves greater then {len(safe_moves)}")
    return -1 if len(safe_moves) == 0 else max(safe_moves)

def getSafeMoves(game_state: typing.Dict):
    moves = {"up", "down", "left", "right"}
    
    # We've included code to prevent your Battlesnake from moving backwards
    my_head = game_state["you"]["body"][0]  # Coordinates of your head

    # TODO: Step 1 - Prevent your Battlesnake from moving out of bounds
    board_width = game_state['board']['width']
    board_height = game_state['board']['height']

    # TODO: Step 2 - Prevent your Battlesnake from colliding with itself
    safe_moves = []
    for move in moves:
        move_x = 0
        move_y = 0
        #print(f"---------------{move}-------------")
        if move == "up":
            move_y = 1
            #print("up recursive")
        if move == "down":
            move_y = -1
            #print("down")
        if move == "right":
            move_x = 1
            #print("right")
        if move == "left":
            move_x = -1
            #print("left")

        new_head_x = my_head["x"] + move_x
        new_head_y = my_head["y"] + move_y

        board_width = game_state['board']['width']
        board_height = game_state['board']['height']
        if not (avoidsBoundaries(new_head_x, new_head_y, board_width, board_height)):
            #print(f"Boundary Collisison on {move}")
            continue
        myBody = game_state["you"]["body"]
        if not (avoidsCollisionWithBodies(new_head_x, new_head_y, game_state, myBody)):
            #print(f"Body Collisison on {move}")
            continue

        recursionDepth = isMoveSafeRecursive(new_head_x, new_head_y, game_state, myBody, 0, 12, move)
        #print(f"Added Save move {move}")
        safe_moves.append({"move":move, "depth":recursionDepth})

    return safe_moves


# move is called on every turn and returns your next move
# Valid moves are "up", "down", "left", or "right"
# See https://docs.battlesnake.com/api/example-move for available data
def move(game_state: dict) -> dict:
    safe_moves = getSafeMoves(game_state)

    if len(safe_moves) == 0:
        #print(f"MOVE {game_state['turn']}: No safe moves detected! Moving down")
        return {"move": "down"}

    maxDepth = max(move["depth"] for move in safe_moves)
    best_moves = [x for x in safe_moves if x["depth"] == maxDepth]
    flat_moves = [d["move"] for d in best_moves]

    # Step 4 - Move towards food instead of random, to regain health and survive longer
    food: list[dict[str, int]] = game_state['board']['food']
    if len(food) > 0:
        next_move = move_towards_food(game_state, flat_moves)
    else:
        # Choose a random move from the safe ones
        next_move = random.choice(flat_moves)

    #print(f"MOVE {game_state['turn']}: {next_move}")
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
    #print(f"NEAREST FOOD: {nearest_food}")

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
    #print(f"BEST MOVE TOWARDS FOOD: {best_move}")

    return best_move


# Start server when `python main.py` is run
if __name__ == "__main__":
    from server import run_server

    run_server({"info": info, "start": start, "move": move, "end": end})
