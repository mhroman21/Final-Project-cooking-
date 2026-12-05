"""
Autor: Programming Professors. PLG. UC3M
Desde: 2026-10-21
Versión: 1.2

str and repr methods are added. x and y are received as parameters in the init
method.
"""


class Ingredient:
    """ This class contains a simple ingredient. It has a name and an image.
    The image is a read only attribute that depends on the name. In the
    future the image will depend also on the state of the ingredient: chopped,
    cooked, etc. """
    def __init__(self, name: str, x: int, y: int):
        self.name = name
        self.x = x
        self.y = y
        self.state="raw"

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str):
        NAMES = ('chorizo', 'potato', 'onion', 'tomato', 'eggs')
        if not isinstance(value, str):
            raise TypeError("The name of the ingredient must be a str")
        elif value.lower() not in NAMES:
            raise ValueError("The valid names are " + str(NAMES))
        else:
            self.__name = value.lower()

    @property
    def x(self) -> int:
        return self.__x

    @x.setter
    def x(self, value: int):
        if not isinstance(value, int):
            raise TypeError("The x coordinate must be an integer")
        elif value < 0:
            raise ValueError("The x coordinate must be a positive integer")
        else:
            self.__x = value

    @property
    def y(self) -> int:
        return self.__y

    @y.setter
    def y(self, value: int):
        if not isinstance(value, int):
            raise TypeError("The y coordinate must be an integer")
        elif value < 0:
            raise ValueError("The y coordinate must be a positive integer")
        else:
            self.__y = value

    @property
    def image(self) -> tuple:
        # We use a dictionary to map the name of the ingredient to its image.
        # It would be better if the images are read from a file in the Board
        # class and given asa parameter to the init
        IMAGES_RAW = {
            ("chorizo","raw"): ( 0,208, 16, 16, 16,0),
            ("chorizo","chopped"): ( 0,192, 16, 16, 16,0),

            ("potato","raw"): (0,80, 16, 16, 16,0),
            ("potato","chopped"): (0,128, 16, 16, 16,0),
            ("potato","blended"): (0,96, 16, 16, 16,0),
            ("potato","cooked"): (0,112, 16, 16, 16,0),
            
            ("onion","raw"): ( 0,144, 16, 16, 16,0),
            ("onion","chopped"): (0,16, 160, 16, 16,0),
            ("onion","blended"): (0,32, 160, 16, 16,0),

            ("tomato","raw"): ( 0,16, 16, 16, 16,0),
            ("tomato","chopped"): ( 0,48, 16, 16, 16,0),
            ("tomato","blended"): ( 0,32, 16, 16, 16,0),

            ("eggs","raw"): ( 0,16, 32, 16, 16,0),
            ("eggs","cooked"): ( 0,48, 32, 16, 16,0),
        }
        key = (self.name, self.state)
        return IMAGES_RAW.get(key, IMAGES_RAW[(self.name, "raw")])

    def __str__(self):
        return f"Ingredient: {self.name}, position: ({self.x}, {self.y})"

    def __repr__(self):
        return self.__str__()
