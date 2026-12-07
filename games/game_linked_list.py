class Node:
    def __init__(self, game):
        self.game = game
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def matches_game(self, game, name, platform):
        return (
            game["name"].lower().strip() == name.lower().strip()
            and game["platform"].lower().strip() == platform.lower().strip()
        )

    def add_game(self, game):
        new_node = Node(game)

        if self.head is None:
            self.head = new_node
        else:
            current = self.head

            while current.next is not None:
                current = current.next

            current.next = new_node

    def get_games(self):
        games = []
        current = self.head

        while current is not None:
            games.append(current.game)
            current = current.next

        return games

    def remove_game(self, name, platform):
        if self.head is None:
            return False

        if self.matches_game(self.head.game, name, platform):
            self.head = self.head.next
            return True

        previous = self.head
        current = self.head.next

        while current is not None:
            if self.matches_game(current.game, name, platform):
                previous.next = current.next
                return True

            previous = current
            current = current.next

        return False

    def modify_game(self, name, platform, attribute, new_value):
        current = self.head

        while current is not None:
            if self.matches_game(current.game, name, platform):
                current.game[attribute] = new_value
                return True

            current = current.next

        return False

    def find_middle(self, head):
        slow = head
        fast = head.next

        while fast is not None and fast.next is not None:
            slow = slow.next
            fast = fast.next.next

        return slow

    def merge(self, left, right, attribute, ascending):
        if left is None:
            return right

        if right is None:
            return left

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

    def merge_sort(self, head, attribute, ascending=True):
        if head is None or head.next is None:
            return head

        middle = self.find_middle(head)
        right = middle.next
        middle.next = None

        left = self.merge_sort(head, attribute, ascending)
        right = self.merge_sort(right, attribute, ascending)

        return self.merge(left, right, attribute, ascending)

    def get_sorted_games(self, attribute, ascending=True):
        temp_list = LinkedList()
        current = self.head

        while current is not None:
            temp_list.add_game(current.game.copy())
            current = current.next

        temp_list.head = temp_list.merge_sort(
            temp_list.head, attribute, ascending
        )

        return temp_list.get_games()

    def contains_game(self, name, platform):
        current = self.head

        while current is not None:
            if self.matches_game(current.game, name, platform):
                return True

            current = current.next

        return False

    def insert_game(self, game, position):
        if type(position) is not int:
            return False

        if position <= 0 or position > self.get_size() + 1:
            return False

        new_node = Node(game)

        if position == 1:
            new_node.next = self.head
            self.head = new_node
            return True

        current = self.head
        index = 1

        while index < position - 1:
            current = current.next
            index += 1

        new_node.next = current.next
        current.next = new_node

        return True

    def get_size(self):
        count = 0
        current = self.head

        while current is not None:
            count += 1
            current = current.next

        return count

    def move_game(self, name, platform, new_position):
        if type(new_position) is not int:
            return False

        if new_position < 1 or new_position > self.get_size():
            return False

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
            return False

        if current_position == new_position:
            return True

        # Remove game from current position
        if previous is None:
            self.head = current.next
        else:
            previous.next = current.next

        # Move game to first position
        if new_position == 1:
            current.next = self.head
            self.head = current
            return True

        temp = self.head
        current_position = 1

        while current_position < new_position - 1:
            temp = temp.next
            current_position += 1

        # Move game to new position
        current.next = temp.next
        temp.next = current

        return True
