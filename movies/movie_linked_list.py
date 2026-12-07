class Node:
    def __init__(self, movie):
        self.movie = movie
        self.next = None
        
class LinkedList:
    def __init__(self):
        self.head = None
        
    def add_movie(self, movie):
        new_node = Node(movie)
        
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            
            while current.next != None:
                current = current.next
                
            current.next = new_node
            
    def get_movies(self):
        movies = []
        current = self.head
        
        while current is not None:
            movies.append(current.movie)
            current = current.next
            
        return movies
    
    def remove_movie(self, title):
        if self.head is None:
            return False
        
        if self.head.movie["title"].lower() == title.lower():
            self.head = self.head.next
            return True
        previous = self.head
        current = self.head.next
        
        while current is not None:
            if current.movie["title"].lower() == title.lower():
                previous.next = current.next
                return True
            previous = current
            current = current.next
            
        return False
    
    def modify_movie(self, title, attribute, new_value):
        current = self.head 
        
        while current is not None:
            if current.movie["title"].lower() == title.lower():
                current.movie[attribute] = new_value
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
        
        left_value = left.movie[attribute]
        right_value = right.movie[attribute]
        
        if isinstance(left_value, str):
            left_value = left_value.casefold()
            
        if isinstance(right_value, str):
            right_value = right_value.casefold()
            
        if (ascending and left_value <= right_value) or \
            (not ascending and left_value >= right_value):
            result = left
            result.next = self.merge(left.next, right, attribute, ascending)
        else:
            result = right
            result.next = self.merge(left, right.next, attribute, ascending)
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
    
    def get_sorted_movies(self, attribute, ascending=True):
        temp_list = LinkedList()
        current = self.head
        
        while current is not None:
            temp_list.add_movie(current.movie.copy())
            current = current.next
        
        temp_list.head = temp_list.merge_sort(temp_list.head, attribute, ascending)
        
        return temp_list.get_movies()
    
    def contains_movie(self, title):
        current = self.head
        
        while current is not None:
            if current.movie["title"].lower() == title.lower():
                return True
            
            current = current.next
        
        return False
        
    def insert_movie(self, movie, position):
        if type(position) is not int:
            return False
        
        if position <= 0 or position > self.get_size() + 1:
            return False
        
        new_node = Node(movie)
        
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
    
    def move_movie(self, title, new_position):
            if type(new_position) is not int:
                return False
            
            if new_position < 1 or new_position > self.get_size():
                return False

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
                return False
            
            if current_position == new_position:
                return True
            
            # Remove movie from current pos
            if previous is None:
                self.head = current.next
            else:
                previous.next = current.next
            
            # Move movie rank to 1 and find position 
            if new_position == 1:
                current.next = self.head
                self.head = current
                return True
            
            temp = self.head
            current_position = 1
            
            while current_position < new_position - 1:
                temp = temp.next
                current_position += 1
            
            # Move movie to new position
            current.next = temp.next
            temp.next = current
            
            return True
            
