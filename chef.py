
from ingredients import Ingredient
from dish import Dish
import pyxel
INGREDIENTS = ("tomato", "potato", "onion", "chorizo", "eggs")

class Chef:
    """ A first version of the Chef class for the final project. It just
    contains properties and setters. It may or not have a dish """
    def __init__(self, x: int, y: int ,p1: int ,p2: int, isChef2: bool):
        """ Init method of the class
        :param x: the x of the chef
        :param y: the y of the chef
        """
        self.x = x
        self.y = y
        self.isChef2 = isChef2
        self.dish=None
        self.inaction = 0
        # The initial sprite will be always the same, so no parameter is needed
        # In Pyxel the image is a tuple with the coordinates of the image in
        # the image bank.
        # The tuple is (image_bank, starting_x, starting_y, horizontal_size,
        # vertical_size)
        # It would be a good idea to make the sprite read-only, we will see how
        # to do it in next lectures
        self.image = (0, p1, p2, 16, 16,0)
        self.message = ""
        self.message_timer = 0
    

    @property
    def x(self) -> int:
        return self.__x

    @property
    def y(self) -> int:
        return self.__y

    @property
    def image(self) -> tuple:
        return self.__image

    @property
    def has_dish(self) -> bool:
        return self.__has_dish

    @x.setter
    def x(self, x: int):
        if not isinstance(x, int):
            raise TypeError("The x position must be an int")
        elif x < 0:
            raise ValueError("The x cannot be negative")
        else:
            self.__x = x

    @y.setter
    def y(self, y: int):
        if not isinstance(y, int):
            raise TypeError("The y position must be an int")
        elif y < 0:
            raise ValueError("The y cannot be negative")
        else:
            self.__y = y

    @image.setter
    def image(self, image: tuple):
        if not isinstance(image, tuple):
            raise TypeError("The image must be a tuple with 6 elements")
        elif len(image) != 6:
            raise ValueError("The image must be a tuple with 6 elements")
        else:
            self.__image = image

    @has_dish.setter
    def has_dish(self, dish: bool):
        if not isinstance(dish, bool):
            raise TypeError("The has_dish attribute must be bool")
        else:
            self.__has_dish = dish

    def inaction(self, num:int):
        self.inaction = num

    def move(self, direction, kitchen):
        new_x = self.x
        new_y = self.y
        if direction == "left":
            new_x -= 2
        elif direction == "right":
            new_x += 2
        elif direction == "up":
            new_y -= 2
        elif direction == "down":
            new_y += 2
        if kitchen.can_move(new_x, new_y):
            self.x = new_x
            self.y = new_y
        
    def interact(self, kitchen, game=None):
        obj = kitchen.get_adjacent_object(self)
        if obj is None:
            self.say("Too far away!")
            pyxel.play(3, 12)   # channel 3 so it doesn't cut the music or order sounds
            return
        name = obj["name"]
        if name == "free_worktop" or name=="pass":
            pos = tuple(obj["position"])
            on_table = kitchen.worktop_dishes.get(pos)
            if self.dish is not None and on_table is None:
                pyxel.play(3, 13)
                kitchen.worktop_dishes[pos] = self.dish   
                self.dish = None
            elif self.dish is None and on_table is not None:
                pyxel.play(3, 13)   # channel 3 so it doesn't cut the music or order sounds
                self.dish = kitchen.worktop_dishes.pop(pos)
            elif self.dish is not None:
                pyxel.play(3, 12)   # channel 3 so it doesn't cut the music or order sounds
                self.say("Table full!")
            else:
                pyxel.play(3, 12)   # channel 3 so it doesn't cut the music or order sounds
                self.say("Nothing here!")
            return

        if name == "serve":
            if game is None:
                self.say("Cannot serve now!")
            elif self.dish is None or not self.dish.done:
                self.say("That dish is not ready!")
            else:
                # A completed dish that matches no waiting ticket is a failure.
                if game.serve_dish(self.dish):
                    self.say("Order served!")
                else:
                    game.fail_delivery()
                    self.say("Wrong order!")
                self.dish = None
        elif name == "plate":
            if self.dish is None:
                pyxel.play(3,14)
                self.dish = Dish()
            else:
                pyxel.play(3, 12)   # channel 3 so it doesn't cut the music or order sounds
                self.say("You have a plate!")
        elif self.dish is None:
            pyxel.play(3, 12)   # channel 3 so it doesn't cut the music or order sounds
            self.say("Get a plate first!")
        elif name in INGREDIENTS:
            if not self.dish.add_ingredient(Ingredient(name, self.x, self.y)):
                pyxel.play(3, 14)   # when the chef uses a station (chopping board, stove, etc.)
                self.say("Dish is done!")
        elif name in ("chopping_board", "blender", "pan"):
            pyxel.play(3, 14)   # when the chef uses a station (chopping board, stove, etc.)
            self.say(self.dish.process(name))
        elif name == "bin":
            pyxel.play(3, 15)   # dish thrown in the bin
            self.dish = None

    def say(self, text):
        self.message = text
        self.message_timer = 30

    def update_message(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        else:
            self.message = ""