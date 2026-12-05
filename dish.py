RECIPES = {
    "gazpacho": ("blender", [("tomato", "chopped"), ("onion", "chopped")]),
    "omelette": ("pan", [("potato", "chopped"), ("onion", "chopped"), ("eggs", "raw")]),
    "broken eggs": ("pan", [("potato", "chopped"), ("eggs", "raw"), ("chorizo", "chopped")]),
}
RECIPE_IMAGES = {
    "gazpacho": (0, 160, 0, 16, 16, 0),
    "omelette": (0, 32, 224, 16, 16, 0),
    "broken eggs": (0, 48, 224, 16, 16, 0),
}
MUSH_IMAGE = (0, 224, 160, 16, 16, 0)


class Dish:
    # TODO: put real plate sprite coords from your pyxres
    PLATE_IMAGE = (0, 224, 0, 16, 16, 0)

    def __init__(self):
        self.ingredients = []
        self.recipe = None    # name of recipe if one was made
        self.done = False

    def add_ingredient(self, ingredient):
        if self.done:
            return False
        self.ingredients.append(ingredient)
        return True
    
    def process(self,station):
        if self.done:
            return "Already done"
        if not self.ingredients:
            return "Empty plate!"
        if station=="chopping_board":
            for i in self.ingredients:
                i.state="chopped"
            return "Chopped"
        self.done=True
        have=sorted((i.name, i.state) for i in self.ingredients)
        for name, (equipment,needed) in RECIPES.items():
            if equipment == station and have == sorted(needed):
                self.recipe = name
                return name.capitalize() + "!"
        return "Ruined!"
    @property
    def images(self):
        if self.recipe:
            return [Dish.PLATE_IMAGE, RECIPE_IMAGES[self.recipe]]
        if self.done:
            return [Dish.PLATE_IMAGE, MUSH_IMAGE]   # ruined = grey mush
        return [Dish.PLATE_IMAGE] + [i.image for i in self.ingredients]

    def __str__(self):
        if self.recipe:
            return self.recipe
        if self.done:
            return "mush"
        if not self.ingredients:
            return "empty"
    # * = chopped
        return " ".join(("*" if i.state == "chopped" else "") + i.name[:3]
                    for i in self.ingredients)