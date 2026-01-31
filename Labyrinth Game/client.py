import grpc
import labyrinth_pb2
import labyrinth_pb2_grpc

def display_player_status(player_status):
    """Display the player's current status."""
    print(f"Player Status: Score = {player_status.score}, Health = {player_status.health}, "
          f"Position = ({player_status.current_position.x}, {player_status.current_position.y}), "
          f"Remaining Spells = {player_status.remaining_spells}")

def display_labyrinth_info(labyrinth_info):
    """Display the dimensions of the labyrinth."""
    print(f"Labyrinth dimensions: Width = {labyrinth_info.width}, Height = {labyrinth_info.height}")

def get_move_input():
    """Get a move direction from the player."""
    print("Enter a direction to move (up, down, left, right), or type 'spell' to cast a spell.")
    move = input("Your choice: ").upper().strip()
    return move

def get_spell_input():
    """Get spell type and target input from the player."""
    print("Which spell would you like to cast? (revelio, bombarda)")
    spell_type = input("Spell: ").lower().strip()
    if spell_type == "revelio":
        print("Enter the target position for Revelio (x, y):")
        x = int(input("x: ").strip())
        y = int(input("y: ").strip())
        tile_type = int(input("What do you want to reveal (coin=1, wall=2)?: ").strip())
        return spell_type, (x, y), tile_type
    elif spell_type == "bombarda":
        targets = []
        print("Enter 3 positions to destroy with Bombarda (x, y). Enter one at a time.")
        for i in range(3):
            x = int(input(f"Position {i+1} - x: ").strip())
            y = int(input(f"Position {i+1} - y: ").strip())
            targets.append(labyrinth_pb2.Position(x=x, y=y))
        return spell_type, targets, None
    else:
        print("Invalid spell.")
        return None, None, None

def main():
    # Create a channel to connect to the gRPC server
    with grpc.insecure_channel('localhost:50051') as channel:
        # Create a stub (client) that makes requests to the server
        stub = labyrinth_pb2_grpc.LabyrinthStub(channel)

        # Get and display labyrinth info
        labyrinth_info = stub.GetLabyrinthInfo(labyrinth_pb2.EmptyRequest())
        display_labyrinth_info(labyrinth_info)

        # Game loop
        while True:
            # Get player status
            player_status = stub.GetPlayerStatus(labyrinth_pb2.EmptyRequest())
            display_player_status(player_status)

            # Check if the player is dead or victorious
            if player_status.health <= 0:
                print("You have died. Game over.")
                break
            if (player_status.current_position.x == labyrinth_info.width - 1 and 
                player_status.current_position.y == labyrinth_info.height - 1):
                print("Congratulations! You've reached the end of the labyrinth.")
                break

            # Get user input for next action (move or spell)
            move = get_move_input()

            if move == "SPELL":
                spell_type, spell_targets, tile_type = get_spell_input()
                if spell_type == "revelio":
                    # Cast Revelio spell
                    x, y = spell_targets
                    response = stub.Revelio(labyrinth_pb2.RevelioRequest(target=labyrinth_pb2.Position(x=x, y=y), tile_type=tile_type))
                    print(f"Revealed tiles of type '{tile_type}' around ({x}, {y}):")
                    for tile in response:
                        print(f"Tile at ({tile.x}, {tile.y})")
                elif spell_type == "bombarda":
                    # Cast Bombarda spell
                    response = stub.Bombarda(iter(spell_targets))
                    print("Bombarda spell cast successfully. 3 tiles destroyed.")
            else:
                # Register a move
                move_request = labyrinth_pb2.MoveRequest(direction=move)
                move_response = stub.RegisterMove(move_request)
                print(f"Move result: {move_response.status}")

if __name__ == '__main__':
    main()
