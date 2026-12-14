# Node class for Linked List
class Node:
    """
    Represents single item (node) in linked list
    Each node holds one game dictionary and reference to next node
    """
    def __init__(self, game):
        self.game = game    # Game data (dictionary)
        self.next = None    # Pointer to next node

# Linked List class
class LinkedList:
    """
    Singly linked list made to hold games in specific order
    Used for Backlog and Completed Games lists
    """
    def __init__(self):
        # List starts empty, so head points to nothing
        self.head = None

    # Helper func to check if game matches given name/platform
    def matches_game(self, game, name, platform):
        """
        Checks if game dict matches given name and platform
        Ignores case and extra spaces
        """
        return (
            game["name"].lower().strip() == name.lower().strip()
            and game["platform"].lower().strip() == platform.lower().strip()
        )

    # --- Get all games as a standard Python list ---
    def get_games(self):
        """
        Walks linked list, returns regular list containing all game dictionaries
        Used for saving / displaying
        """
        games = []
        current = self.head

        while current is not None:
            games.append(current.game)
            current = current.next

        return games

    # Test ASAP, Not sure If I can include this function without breaking the code
    # Add, Remove, Modify, Move, Sort, and Search Games
    #def add_game(self, game):
    """        
        Adds a new game to the end of the linked list.
        
        new_node = Node(game)

        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next is not None:
            current = current.next

        current.next = new_node
    """

    # Remove specific game from list
    def remove_game(self, name, platform):
        """
        Finds game by name / platform, removes it from list
        Returns True if removed, False if not found.
        """
        if self.head is None:
            return False  # Empty list, nothing to remove

        # Case 1: Game to remove is head
        if self.matches_game(self.head.game, name, platform):
            self.head = self.head.next
            return True

        # Case 2: Game is somewhere else in list
        previous = self.head
        current = self.head.next

        while current is not None:
            if self.matches_game(current.game, name, platform):
                # Skip over current node to remove it
                previous.next = current.next
                return True
            previous = current
            current = current.next

        return False  # Game not found
    
    # Modify specific attribute of game
    def modify_game(self, name, platform, attribute, new_value):
        """
        Finds game by name / platform, modifies specific attribute
        Returns True if modified, False if not found
        """
        current = self.head

        while current is not None:
            if self.matches_game(current.game, name, platform):
                current.game[attribute] = new_value
                return True
            current = current.next
        return False

    # Find middle node
    def find_middle(self, head):
        """
        Uses slow/fast pointer technique to find middle node
        Slow pointer moves one step, fast pointer moves two
        When fast reaches end, slow is at middle
        """
        slow = head
        fast = head.next

        while fast is not None and fast.next is not None:
            slow = slow.next
            fast = fast.next.next

        return slow

    # Merge two sorted halves
    def merge(self, left, right, attribute, ascending):
        """
        Merges two sorted halves of list based on specific attribute ('name' or 'platform').
        Can sort ascending or descending
        """
        if left is None:
            return right
        if right is None:
            return left

        # Compare attribute values of two nodes
        if (ascending and left.game[attribute] <= right.game[attribute]) or \
           (not ascending and left.game[attribute] >= right.game[attribute]):
            result = left
            result.next = self.merge(
                left.next, right, attribute, ascending
            )
        else:
            result = right
            result.next = self.merge(
                left, right.next, attribute, ascending
            )
        return result

    # Recursive merge sort function
    def merge_sort(self, head, attribute, ascending=True):
        """
        Main recursive sorting algorithm. Splits list in half,
        sorts each half, then merges back together
        """
        if head is None or head.next is None:
            return head  # Base case: list is empty or has one item

        # Find middle and split list
        middle = self.find_middle(head)
        right = middle.next
        middle.next = None

        # Recursively sort both halves
        left = self.merge_sort(head, attribute, ascending)
        right = self.merge_sort(right, attribute, ascending)

        # Merge sorted halves
        return self.merge(left, right, attribute, ascending)

    # Public method to get sorted list of games
    def get_sorted_games(self, attribute, ascending=True):
        """
        Creates temp copy of list, sorts copy using merge sort,
        returns sorted games as standard list
        (ensures original list is not modified)
        """
        temp_list = LinkedList()
        current = self.head

        # Copy every game into new temp linked list
        while current is not None:
            temp_list.add_game(current.game.copy())  # .copy() protects original data
            current = current.next

        # Sort temp list
        temp_list.head = temp_list.merge_sort(
            temp_list.head, attribute, ascending
        )

        return temp_list.get_games()

    # Check if list contains specific game
    def contains_game(self, name, platform):
        """
        Returns True if game exists in list, otherwise False
        Used to prevent adding duplicate games
        """
        current = self.head

        while current is not None:
            if self.matches_game(current.game, name, platform):
                return True
            current = current.next
        return False

    # Insert game at specific position
    def insert_game(self, game, position):
        """
        Inserts game at specified position in list
        Returns True if successful, False otherwise.
        """
        # Safety checks: position must be valid integer within range
        if type(position) is not int:
            return False
        if position <= 0 or position > self.get_size() + 1:
            return False

        new_node = Node(game)
        # Case 1: Insert at beginning
        if position == 1:
            new_node.next = self.head
            self.head = new_node
            return True

        # Case 2: Insert somewhere else
        current = self.head
        index = 1
        # Walk to node before insertion point
        while index < position - 1:
            current = current.next
            index += 1
        # Insert new node
        new_node.next = current.next
        current.next = new_node

        return True

    # Get number of games in list
    def get_size(self):
        """
        Counts / returns total number of games in linked list
        """
        count = 0
        current = self.head
        while current is not None:
            count += 1
            current = current.next
        return count

    # Move a game to a specific position
    def move_game(self, name, platform, new_position):
        """
        Finds game, moves it to specified position in the list
        Used for "Change Priority" feature
        Returns True if successful, False otherwise
        """
        # Safety checks
        if type(new_position) is not int:
            return False
        if new_position < 1 or new_position > self.get_size():
            return False

        # Step 1: Find game and its current position
        previous = None
        current = self.head
        current_position = 1

        while current is not None:
            if self.matches_game(current.game, name, platform):
                break
            previous = current
            current = current.next
            current_position += 1

        if current is None:
            return False  # Game not found
        if current_position == new_position:
            return True  # Already in correct position, no change needed

        # Step 2: Remove game from current position
        if previous is None:
            self.head = current.next
        else:
            previous.next = current.next

        # Step 3: Re-insert game at new position
        # If moving to first position
        if new_position == 1:
            current.next = self.head
            self.head = current
            return True
        # Otherwise, walk to insertion point
        temp = self.head
        current_position = 1

        while current_position < new_position - 1:
            temp = temp.next
            current_position += 1
        # Insert game
        current.next = temp.next
        temp.next = current

        return True
