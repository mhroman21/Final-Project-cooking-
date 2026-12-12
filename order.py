import pyxel

from dish import RECIPES, RECIPE_IMAGES

FPS = 30


class Order:
    """A customer ticket with its recipe, countdown, reward and penalty."""

    # recipe -> (points, seconds to deliver it, penalty if it expires)
    VALUES = {
        "gazpacho": (10, 48, 5),
        "omelette": (12, 60, 6),
        "broken eggs": (12, 60, 6),
    }
    ABBREVIATIONS = {"tomato": "TO", "potato": "PO", "onion": "ON",
                    "chorizo": "CH", "eggs": "EG"}
    STATES = {"raw": "RA", "chopped": "CH", "cooked": "CO"}

    def __init__(self, recipe):
        if recipe not in RECIPES:
            raise ValueError(f"Unknown recipe: {recipe}")
        self.recipe = recipe
        self.points, seconds, self.penalty = Order.VALUES[recipe]
        self.frames_left = seconds * FPS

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
        """Draw text with a 1 px outline so it is readable on any colour."""
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx != 0 or dy != 0:
                    pyxel.text(x + dx, y + dy, text, outline)
        pyxel.text(x, y, text, color)

    def draw(self, x, y, width=39):
        """Draw the ticket: dish icon, required ingredients and time left."""
        pyxel.rect(x, y, width, 29, 5)
        pyxel.rectb(x, y, width, 29, 7)

        # Finished dish icon
        pyxel.blt(x + 1, y + 3, *RECIPE_IMAGES[self.recipe])

        # Each ingredient with its required preparation, e.g. "TO CH"
        for i, (name, state) in enumerate(self.ingredients):
            text = f"{Order.ABBREVIATIONS[name]} {Order.STATES[state]}"
            self.text_outline(x + 18, y + 3 + i * 6, text, 7)

        # Remaining time (red when 10 s or less)
        seconds = max(0, (self.frames_left + FPS - 1) // FPS)
        self.text_outline(x + 3, y + 22, f"{seconds}s", 8 if seconds <= 10 else 10)