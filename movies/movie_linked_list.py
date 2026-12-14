# Node class for Linked List
class Node:
    """
    Represents single item (node) in linked list
    Each node holds one movie dictionary / reference to next node
    """
    def __init__(self, movie):
        self.movie = movie    # movie data (dictionary)
        self.next = None      # Pointer to next node

# Linked List class
class LinkedList:
    """
    Singly linked list designed to hold movies in specific order
    Used for Watchlist / Viewed List
    """
    def __init__(self):
        # list starts empty, so head points to nothing
        self.head = None
        
    # Add movie to end of list
    def add_movie(self, movie):
        """
        Creates new node with movie, adds it to end of list
        If list is empty, new node becomes head
        """
        new_node = Node(movie)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            # Walk to end of list
            while current.next != None:
                current = current.next
            # Attach new node at end
            current.next = new_node
            
    # Get all movies as standard Python list
    def get_movies(self):
        """
        Walks linked list, returns regular Python list containing all movie dictionaries
        Useful for saving / displaying
        """
        movies = []
        current = self.head
        while current is not None:
            movies.append(current.movie)
            current = current.next
            
        return movies
    
    # Remove specific movie from list
    def remove_movie(self, title):
        """
        Finds movie by title, removes it from list
        Returns True if removed, False if not found
        """
        if self.head is None:
            return False  # Empty list, nothing to remove
        
        # Case 1: movie to remove is head
        if self.head.movie["title"].lower() == title.lower():
            self.head = self.head.next
            return True
            
        # Case 2: movie is somewhere else in list
        previous = self.head
        current = self.head.next
        
        while current is not None:
            if current.movie["title"].lower() == title.lower():
                # Skip over current node to remove it
                previous.next = current.next
                return True
            previous = current
            current = current.next
            
        return False  # Movie not found
    
    # Modify specific attribute of movie
    def modify_movie(self, title, attribute, new_value):
        """
        Finds movie, changes specific attribute (like 'rating' or 'review')
        Returns True if modified, False if not found
        """
        current = self.head 
        while current is not None:
            if current.movie["title"].lower() == title.lower():
                current.movie[attribute] = new_value
                return True
            current = current.next
        return False
    
    # Find middle node (used for merge sort)
    def find_middle(self, head):
        """
        Uses slow/fast pointer technique to find middle node
        slow pointer moves one step, fast pointer moves two
        When fast reaches end, slow is at middle
        """
        slow = head
        fast = head.next
        while fast is not None and fast.next is not None:
            slow = slow.next
            fast = fast.next.next
        return slow
    
    # Merge two sorted halves (used for merge sort)
    def merge(self, left, right, attribute, ascending):
        """
        Merges two sorted halves of list based on specific attribute
        (like 'title' or 'genre'), can sort ascending or descending
        """
        if left is None:
            return right
        if right is None:
            return left
        
        # Get values to compare
        left_value = left.movie[attribute]
        right_value = right.movie[attribute]
        
        # If values are strings, make them case-insensitive for fair comparison
        if isinstance(left_value, str):
            left_value = left_value.casefold()
        if isinstance(right_value, str):
            right_value = right_value.casefold()
            
        # Compare values
        if (ascending and left_value <= right_value) or \
            (not ascending and left_value >= right_value):
            result = left
            result.next = self.merge(left.next, right, attribute, ascending)
        else:
            result = right
            result.next = self.merge(left, right.next, attribute, ascending)
        return result
            
    # Recursive merge sort function
    def merge_sort(self, head, attribute, ascending=True):
        """
        Main recursive sorting algorithm. Splits list in half,
        sorts each half, then merges them back together
        """
        if head is None or head.next is None:
            return head  # Base case: list is empty or has one item
        
        # Find middle, split list
        middle = self.find_middle(head)
        right = middle.next
        middle.next = None
        
        # Recursively sort both halves
        left = self.merge_sort(head, attribute, ascending)
        right = self.merge_sort(right, attribute, ascending)
        
        # Merge sorted halves
        return self.merge(left, right, attribute, ascending)
    
    # Public method to get sorted list of movies
    def get_sorted_movies(self, attribute, ascending=True):
        """
        Creates temp copy of list, sorts copy using merge sort,
        returns sorted movies as standard list
        (Ensures original list is not modified)
        """
        temp_list = LinkedList()
        current = self.head
        # Copy every movie into new temp linked list
        while current is not None:
            temp_list.add_movie(current.movie.copy())  # .copy() protects original data
            current = current.next
        
        # Sort temp list
        temp_list.head = temp_list.merge_sort(temp_list.head, attribute, ascending)
        return temp_list.get_movies()
    
    # Check if list contains specific movie
    def contains_movie(self, title):
        """
        Returns True if movie exists in list, otherwise False
        Used to prevent adding duplicate movies
        """
        current = self.head
        while current is not None:
            if current.movie["title"].lower() == title.lower():
                return True
            current = current.next
        
        return False
        
    # Insert movie at specific position
    def insert_movie(self, movie, position):
        """
        Adds movie at specific 1-based position
        Returns True if successful, False if position is invalid
        """
        # Safety checks: position must be valid integer within range
        if type(position) is not int:
            return False
        if position <= 0 or position > self.get_size() + 1:
            return False
        
        new_node = Node(movie)
        # Case 1: Insert at very beginning
        if position == 1:
            new_node.next = self.head
            self.head = new_node
            return True
        
        # Case 2: Insert somewhere else
        current = self.head
        index = 1
        # Walk to node just before insertion point
        while index < position - 1:
            current = current.next
            index += 1
            
        # Insert new node
        new_node.next = current.next
        current.next = new_node
        
        return True
            
    # Get number of movies in list
    def get_size(self):
        """
        Counts / returns total number of movies in linked list
        """
        count = 0
        current = self.head
        while current is not None:
            count += 1
            current = current.next
        
        return count
    
    # Move movie to new position (used for changing priority)
    def move_movie(self, title, new_position):
            """
            Finds movie, removes from its current position, and
            re-inserts at new position. Used for "Change Priority" feature
            """
            # Safety checks
            if type(new_position) is not int:
                return False
            if new_position < 1 or new_position > self.get_size():
                return False

            # Step 1: Find movie / its current position
            previous = None
            current = self.head
            current_position = 1
            while current is not None:
                if current.movie["title"].lower() == title.lower():
                    break
                previous = current
                current = current.next
                current_position += 1
                
            if current is None:
                return False  # Movie not found
            if current_position == new_position:
                return True  # Already in correct position, no change needed
            
            # Step 2: Remove movie from its current position
            if previous is None:
                self.head = current.next
            else:
                previous.next = current.next
            
            # Step 3: Re-insert movie at new position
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
            
            # Insert movie
            current.next = temp.next
            temp.next = current
            
            return True
