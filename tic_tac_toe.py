# Tic Tac Toe (two players, X and O)

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6)               # diagonals
]


def display_board(board):
    print()
    for i in range(0, 9, 3):
        print(" " + board[i] + " | " + board[i + 1] + " | " + board[i + 2])
        if i < 6:
            print("---+---+---")
    print()


def display_guide():
    print("Position guide:")
    display_board([str(i) for i in range(1, 10)])


def is_winner(board, player):
    for a, b, c in WIN_LINES:
        if board[a] == board[b] == board[c] == player:
            return True
    return False


def play_game():
    board = [" "] * 9          # Step 1: board of 9 empty cells
    current_player = "X"       # Step 2
    display_guide()            # Step 3

    while True:                # Step 4
        display_board(board)   # 4a

        # 4b and 4c: read a valid position
        while True:
            move = input("Player " + current_player + ", enter position (1 to 9): ")
            if move.isdigit() and 1 <= int(move) <= 9 and board[int(move) - 1] == " ":
                p = int(move) - 1
                break
            print("Invalid move")

        board[p] = current_player                  # 4d

        if is_winner(board, current_player):       # 4e
            display_board(board)
            print("Player " + current_player + " wins!")
            return

        if " " not in board:                       # 4f
            display_board(board)
            print("Draw")
            return

        current_player = "O" if current_player == "X" else "X"   # 4g


def main():
    while True:
        play_game()
        again = input("Play again? (y/n): ").strip().lower()   # Step 5
        if again != "y":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
