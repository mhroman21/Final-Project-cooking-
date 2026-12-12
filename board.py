import pyxel

from chef import Chef
from kitchen import Kitchen
from level import Level


class Board:
    """Main game controller; owns score, failures, services and HUD drawing."""

    SERVICE_FRAMES = 3 * 60 * 30  # 3 minutes at 30 FPS
    SERVICE_END_PAUSE = 90        # show final score for 3 seconds
    MAX_FAILURES = 3
    MAX_LEVEL = 5
    FAILURE_PENALTY = 50         # retained from the previous Order implementation

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.score = 0
        self.failures = 0
        self.level_number = 1
        self.frames_left = self.SERVICE_FRAMES
        self.level = Level(self.level_number, self.SERVICE_FRAMES)
        self.game_state = "playing"
        self.intermission_frames = 0

        self.kitchen = Kitchen()
        self.chef = Chef(88, 64, 160, 80, False)
        self.chef2 = Chef(88, 128, 96, 96, True)
        #pyxel.playm(0, loop=True)
        

        

        pyxel.init(self.width, self.height, title="Pyxel game demo",display_scale=4)
        pyxel.load("assets/zservice_rush.pyxres")   # load FIRST

# Music
        pyxel.sounds[0].set("e3g3c4e4g4e4c4g3a3c4e4a4g4e4d4c4", "t", "2", "f", 20)
        pyxel.sounds[1].set("c2rg2rc2rg2rf2rc3rg2rd3r", "p", "1", "f", 20)

# Order effects
        pyxel.sounds[10].set("g3c4e4g4", "s", "7", "f", 6)   # correct
        pyxel.sounds[11].set("e2c2a1", "p", "7", "s", 12)    # wrong
        # Can't pick up / nothing to interact with: short dull "nope"
        pyxel.sounds[12].set("c3a2", "s", "7", "f", 5)
        # Pick up a dish: quick rising "pop"
        pyxel.sounds[13].set("c3g3", "t", "7", "f", 4)
# Interact with a station: soft double "tick-tock"
        pyxel.sounds[14].set("e3c3", "p", "7", "f", 5)
        # Bin: falling noise "whoosh-thud"
        pyxel.sounds[15].set("c3a2f2c2", "n", "7", "f", 5)
        pyxel.play(0, 0, loop=True)
        pyxel.play(1, 1, loop=True)

        pyxel.run(self.update, self.draw)
        

    @property
    def width(self) -> int:
        return self.__width

    @width.setter
    def width(self, width: int):
        if not isinstance(width, int):
            raise TypeError("The width must be an integer")
        if width < 1:
            raise ValueError("The width must be a positive integer")
        self.__width = width

    @property
    def height(self) -> int:
        return self.__height

    @height.setter
    def height(self, height: int):
        if not isinstance(height, int):
            raise TypeError("The height must be an integer")
        if height < 1:
            raise ValueError("The height must be a positive integer")
        self.__height = height

    def add_failure(self, penalty=FAILURE_PENALTY):
        """Record a failure and apply an optional score deduction safely."""
        if self.game_state != "playing":
            return
        self.failures += 1
        self.score = max(0, self.score - penalty)
        if self.failures >= self.MAX_FAILURES:
            self.failures = self.MAX_FAILURES
            self.game_state = "game_over"

    def fail_delivery(self):
        """Called when a completed dish is handed in but matches no ticket."""
        pyxel.play(2, 11)
        self.add_failure()

    def serve_dish(self, dish):
        """Serve the oldest matching ticket and award its points."""
        for order in self.level.orders[:]:
            if order.recipe == dish.recipe:
                pyxel.play(2, 10)
                self.level.orders.remove(order)
                self.score += order.points
                return True
        return False
    

    def finish_service(self):
        """End this service without treating remaining tickets as failures."""
        if self.game_state != "playing":
            return
        self.level.orders.clear()
        if self.level_number >= self.MAX_LEVEL:
            self.game_state = "victory"
        else:
            self.game_state = "intermission"
            self.intermission_frames = self.SERVICE_END_PAUSE

    def start_next_service(self):
        """Clean the kitchen and start the next level, preserving totals."""
        if self.level_number >= self.MAX_LEVEL:
            self.game_state = "victory"
            return
        self.level_number += 1
        self.frames_left = self.SERVICE_FRAMES
        self.level = Level(self.level_number, self.SERVICE_FRAMES)

        self.chef.dish = None
        self.chef2.dish = None
        self.kitchen.worktop_dishes.clear()
        self.chef.x, self.chef.y = 88, 64
        self.chef2.x, self.chef2.y = 88, 128
        self.chef.message = ""
        self.chef2.message = ""
        self.chef.message_timer = 0
        self.chef2.message_timer = 0
        self.game_state = "playing"

    def update(self):
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()

        if self.game_state == "game_over":
            return

        if self.game_state == "intermission":
            self.intermission_frames -= 1
            if self.intermission_frames <= 0:
                self.start_next_service()
            return

        # Count down the three-minute service and update its tickets.
        if self.frames_left > 0:
            self.frames_left -= 1
            for expired_order in self.level.update():
                self.add_failure(expired_order.penalty)
                if self.game_state == "game_over":
                    return

        if self.level.is_over():
            self.finish_service()
            return

        if self.frames_left <= 0:
            # Tickets still waiting are discarded, not counted as failures.
            self.finish_service()
            return

        # Chef 1 movement (arrow keys).
        if pyxel.btn(pyxel.KEY_A):
            self.chef.move("left", self.kitchen)
            self.chef.image = (0, 0, 96, 16, 16, 0)
        if pyxel.btn(pyxel.KEY_D):
            self.chef.move("right", self.kitchen)
            self.chef.image = (0, 48, 96, 16, 16, 0)
        if pyxel.btn(pyxel.KEY_W):
            self.chef.move("up", self.kitchen)
            self.chef.image = (0, 208, 80, 16, 16, 0)
        if pyxel.btn(pyxel.KEY_S):
            self.chef.move("down", self.kitchen)
            self.chef.image = (0, 160, 80, 16, 16, 0)

        # Chef 2 movement (WASD).
        if pyxel.btn(pyxel.KEY_LEFT):
            self.chef2.move("left", self.kitchen)
            self.chef2.image = (0, 192, 96, 16, 16, 0)
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.chef2.move("right", self.kitchen)
            self.chef2.image = (0, 240, 96, 16, 16, 0)
        if pyxel.btn(pyxel.KEY_UP):
            self.chef2.move("up", self.kitchen)
            self.chef2.image = (0, 144, 96, 16, 16, 0)
        if pyxel.btn(pyxel.KEY_DOWN):
            self.chef2.move("down", self.kitchen)
            self.chef2.image = (0, 96, 96, 16, 16, 0)

        if pyxel.btnp(pyxel.KEY_E):
            self.chef.interact(self.kitchen, self)
        if pyxel.btnp(pyxel.KEY_RSHIFT):
            self.chef2.interact(self.kitchen, self)

        if self.level.is_over():
            self.finish_service()
            return

        self.chef.update_message()
        self.chef2.update_message()

    def text_outline(self, x, y, text, color, outline=0):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx != 0 or dy != 0:
                    pyxel.text(x + dx, y + dy, text, outline)
        pyxel.text(x, y, text, color)

    def draw_held(self, chef):
        if chef.dish is not None:
            for img in chef.dish.images:
                pyxel.blt(chef.x, chef.y + 2, *img, 0, 0.7)

    def draw_message(self, chef):
        if chef.message_timer > 0:
            width = len(chef.message) * 4
            x = max(0, min(chef.x + 8 - width // 2, self.width - width))
            self.text_outline(x, chef.y - 8, chef.message, 8)

    def draw_hud(self):
        """Draw the 32-pixel service board, including all waiting tickets."""
        pyxel.rect(0, 0, self.width, 32, 1)
        pyxel.line(0, 31, self.width, 31, 7)

        seconds = max(0, (self.frames_left + 29) // 30)
        timer = f"{seconds // 60}:{seconds % 60:02d}"
        self.text_outline(2, 2, f"L{self.level_number} S {self.score}", 10, 0)
        self.text_outline(2, 12, f"F {self.failures}/3", 8, 0)
        self.text_outline(2, 22, f"LEFT {self.level.tickets_left}", 7, 0)

        # Three 40-pixel tickets fit between the status and timer areas.
        for index, order in enumerate(self.level.orders[:Level.MAX_WAITING]):
            order.draw(38 + index * 41, 1, 40)
        timer_x = self.width - len(timer) * 4 - 3
        timer_color = 8 if seconds <= 30 else 7
        self.text_outline(timer_x, 2, timer, timer_color, 0)

    def draw(self):
        pyxel.cls(0)
        self.kitchen.draw()

        pyxel.blt(self.chef.x, self.chef.y, *self.chef.image)
        pyxel.blt(self.chef2.x, self.chef2.y, *self.chef2.image)
        self.draw_held(self.chef)
        self.draw_held(self.chef2)
        self.draw_message(self.chef)
        self.draw_message(self.chef2)
        self.draw_hud()

        if self.game_state == "intermission":
            pyxel.rect(35, 65, 122, 38, 0)
            pyxel.rectb(35, 65, 122, 38, 7)
            pyxel.text(69, 72, "SERVICE OVER", 10)
            pyxel.text(66, 84, f"SCORE {self.score}", 7)
        elif self.game_state == "game_over":
            pyxel.rect(35, 65, 122, 38, 0)
            pyxel.rectb(35, 65, 122, 38, 8)
            pyxel.text(75, 73, "GAME OVER", 8)
            pyxel.text(66, 85, f"SCORE {self.score}", 7)
        elif self.game_state == "victory":
            pyxel.rect(35, 65, 122, 38, 0)
            pyxel.rectb(35, 65, 122, 38, 10)
            pyxel.text(75, 73, "YOU WIN!", 10)
            pyxel.text(66, 85, f"SCORE {self.score}", 7)
