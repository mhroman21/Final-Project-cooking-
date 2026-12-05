# Importing the pyxel library
import pyxel
# Importing the Chef class to be able to use it in the Board class
from chef import Chef
from kitchen import Kitchen

class Board:
    """This class contains a simple board"""
    def __init__(self, width: int, height: int):
        """ Method that creates the board.
        :param width: The width of the board
        :param height: The height of the board
        """
        # Setting the attributes
        self.width = width
        self.height = height
        self.kitchen = Kitchen()
        self.frames_left = 3 * 60 * 30   # 3 min at 30 fps
        # The board will contain a Chef in the middle of it, so one of
        # the attributes of the board will be a Chef object. Note that what is
        # at the middle of the board is the top left corner of the chef.
        self.chef = Chef(88, 64, 160, 80,False)
        self.chef2 = Chef(88, 128,96,96,True)
        # In this init we also need to initialize pyxel
        # This instruction is used to initialize pyxel, see API for more
        # parameters
        pyxel.init(self.width, self.height, title="Pyxel game demo",display_scale=4)
        # Loading the pyxres file with the images
        pyxel.load("assets/zservice_rush.pyxres")
        # Running the game, this will call the update and draw methods in every
        # frame, see API for more
        pyxel.run(self.update, self.draw)

    # Properties and setters
    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    @width.setter
    def width(self, width: int):
        if not isinstance(width, int):
            raise TypeError("The width must be an integer")
        elif width < 1:
            raise ValueError("The width must be a positive integer")
        else:
            self.__width = width

    @height.setter
    def height(self, height: int):
        if not isinstance(height, int):
            raise TypeError("The height must be an integer")
        elif height < 1:
            raise ValueError("The height must be a positive integer")
        else:
            self.__height = height

    def update(self):
        """ This is the pyxel method that gets executed in every iteration of
        the game (every frame). You need to put here all the code that has to
        be executed in every frame. Now it contains the logic to exit the
        program if Q key is pressed and to move the chef horizontally if an 
        arrow key is pressed."""

        # To exit the game
        if pyxel.btn(pyxel.KEY_Q):
            pyxel.quit()
        
        if self.frames_left > 0:
            self.frames_left -= 1
        else:
            return  # time up, no more moves

        # chef 1 movement
        if pyxel.btn(pyxel.KEY_LEFT):
            self.chef.move("left", self.kitchen)
            self.chef.image=(0, 0, 96, 16, 16,0)
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.chef.move("right", self.kitchen)
            self.chef.image=(0, 48, 96, 16, 16,0)
        if pyxel.btn(pyxel.KEY_UP):
            self.chef.move("up", self.kitchen)
            self.chef.image=(0, 208, 80, 16, 16,0)
        if pyxel.btn(pyxel.KEY_DOWN):
            self.chef.move("down", self.kitchen)
            self.chef.image=(0, 160, 80, 16, 16,0)

        # chef 2 movement
        if pyxel.btn(pyxel.KEY_A):
            self.chef2.move("left", self.kitchen) 
            self.chef2.image=(0, 192, 96, 16, 16,0)
        if pyxel.btn(pyxel.KEY_D):
            self.chef2.move("right", self.kitchen)
            self.chef2.image=(0, 240, 96, 16, 16,0)
        if pyxel.btn(pyxel.KEY_W):
            self.chef2.move("up", self.kitchen)
            self.chef2.image=(0, 144, 96, 16, 16,0)
        if pyxel.btn(pyxel.KEY_S):
            self.chef2.move("down", self.kitchen)
            self.chef2.image=(0, 96, 96, 16, 16,0)

        # chef 1 action button
        if pyxel.btnp(pyxel.KEY_SPACE):
            self.chef.interact(self.kitchen)

        # chef 2 action button
        if pyxel.btnp(pyxel.KEY_E):
            self.chef2.interact(self.kitchen)
            
        self.chef.update_message()
        self.chef2.update_message()
        
    def text_outline(self, x, y, text, color, outline=0):
    # black copies around, one pixel away
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx != 0 or dy != 0:
                    pyxel.text(x + dx, y + dy, text, outline)
    # real text on top
        pyxel.text(x, y, text, color)
        
    def draw_held(self, chef):
        if chef.dish is not None:
            for img in chef.dish.images:
                pyxel.blt(chef.x, chef.y + 2, *img, 0, 0.7)
    
    def held_name(self, chef):
        return chef.dish if chef.dish is not None else "-"

    def draw_hud(self):
        secs = max(0, (self.frames_left + 29) // 30)
        text = "TIME UP" if secs == 0 else f"{secs // 60}:{secs % 60:02d}"
        color = 8 if secs <= 30 else 7   # red in last 30 s
        pyxel.text(self.width - len(text) * 4 - 2, 2, text, color)
        pyxel.text(2, 2, f"UP: {self.held_name(self.chef)}", 7)
        pyxel.text(2, 10, f"DOWN: {self.held_name(self.chef2)}", 7)
        #pyxel.text(70, 2, f"({self.chef.x}, {self.chef.y})", 7)
        #pyxel.text(70, 10, f"({self.chef2.x}, {self.chef2.y})", 7)

    def draw_message(self, chef):
        if chef.message_timer > 0:
            w = len(chef.message) * 4          # font = 4 px per letter
        # center on chef, keep inside screen
            x = max(0, min(chef.x + 8 - w // 2, self.width - w))
            self.text_outline(x, chef.y - 8, chef.message, 8)


    def draw(self):
        """This is the pyxel method that gets executed in every iteration of
        the game (every frame). You need to put here all the code to draw the
        sprites of the game.
        """
        # Erasing the previous screen
        pyxel.cls(0)
        self.kitchen.draw()

        # Drawing the chef. Parameters of pyxel.blt are (x, y, sprite_tuple)
        # The * is used to unpack the sprite tuple
        pyxel.blt(self.chef.x, self.chef.y, *self.chef.image)
        pyxel.blt(self.chef2.x, self.chef2.y, *self.chef2.image)

        # A text to show the position of the chef, parameters of
        # pyxel.text are (x, y, text, color)
        self.draw_held(self.chef)
        self.draw_held(self.chef2)
        self.draw_message(self.chef)
        self.draw_message(self.chef2)
        self.draw_hud()
