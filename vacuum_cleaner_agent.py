# Vacuum Cleaner Agent
# Status of each room: 0 = clean, 1 = dirty


def print_rooms(rooms, pos):
    line = ""
    for i, status in enumerate(rooms):
        label = "Dirty" if status == 1 else "Clean"
        marker = "*" if i == pos else " "
        line += "[" + marker + "R" + str(i + 1) + ":" + label + "] "
    print(line)


def vacuum_agent(rooms, pos):
    cost = 0
    direction = "RIGHT"
    n = len(rooms)

    print("\nInitial state (* marks the agent):")
    print_rooms(rooms, pos)
    print()

    while 1 in rooms:                          # Step 3: any room dirty
        if rooms[pos] == 1:                    # 3a
            rooms[pos] = 0
            cost += 1
            print("Room", pos + 1, ": Suck   | cost =", cost)
        else:                                  # 3b
            if pos == n - 1:
                direction = "LEFT"
            if pos == 0:
                direction = "RIGHT"
            pos = pos + 1 if direction == "RIGHT" else pos - 1
            cost += 1
            print("Move", direction.ljust(5), "to Room", pos + 1, "| cost =", cost)
        print_rooms(rooms, pos)

    print("\nAll rooms clean")                 # Step 4
    print("Total cost:", cost)


def main():
    n = int(input("Enter number of rooms: "))                     # Step 1
    rooms = []
    for i in range(n):
        while True:
            s = input("Status of Room " + str(i + 1) + " (0 clean, 1 dirty): ")
            if s in ("0", "1"):
                rooms.append(int(s))
                break
            print("Enter 0 or 1")

    while True:                                                   # Step 2
        start = int(input("Enter starting room (1 to " + str(n) + "): "))
        if 1 <= start <= n:
            break
        print("Invalid room")

    vacuum_agent(rooms, start - 1)


if __name__ == "__main__":
    main()
