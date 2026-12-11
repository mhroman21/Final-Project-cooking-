import pyxel

from dish import RECIPES, RECIPE_IMAGES


class Order:
    """A customer ticket with its recipe, countdown, reward and penalty."""

    # The assignment does not specify these values; retain the project's
    # existing 30-second limit and scoring values.
    DURATION = 30 * 45
    POINTS = 100
    PENALTY = 50

    def __init__(self, recipe, frames_left=DURATION,
                points=POINTS, penalty=PENALTY):
        if recipe not in RECIPES:
            raise ValueError(f"Unknown recipe: {recipe}")
        self.recipe = recipe
        self.frames_left = frames_left
        self.points = points
        self.penalty = penalty

    @property
    def ingredients(self):
        """Ingredient names required by this recipe."""
        return RECIPES[self.recipe][1]

    def update(self):
        """Advance one frame. Return True exactly when the ticket expires."""
        if self.frames_left > 0:
            self.frames_left -= 1
        return self.frames_left <= 0
    
    def text_outline(self, x, y, text, color, outline=0):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx != 0 or dy != 0:
                    pyxel.text(x + dx, y + dy, text, outline)

        pyxel.text(x, y, text, color)
    
    def draw(self, x, y, width=39):
        pyxel.rect(x, y, width, 29, 5)
        pyxel.rectb(x, y, width, 29, 7)

    # Finished dish icon
        pyxel.blt(x + 1, y + 3, *RECIPE_IMAGES[self.recipe])

    # Ingredient abbreviations
        abbreviations = {
            "tomato": "TO",
            "potato": "PO",
            "onion": "ON",
            "chorizo": "CH",
            "eggs": "EG"
        }

    # Preparation states
        states = {
            "raw": "RA",
            "chopped": "CH",
            "cooked": "CO"
        }

    # Display each ingredient and its required preparation
        for i, (name, state) in enumerate(self.ingredients):
            ingredient = abbreviations[name]
            preparation = states[state]

            self.text_outline(
        x + 18,
        y + 3 + i * 6,
        f"{ingredient} {preparation}",
        7,
        0
        )

    # Remaining time
        seconds = max(0, (self.frames_left + 29) // 30)

        self.text_outline(
        x + 3,
    y + 22,
    f"{seconds}s",
    8 if seconds <= 10 else 10,
    0
)

