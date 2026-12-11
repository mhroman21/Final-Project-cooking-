import json
import pyxel

class Kitchen:

    def __init__(self):

        # Support both the original assets/ layout and a project folder where
        # config.json is stored beside the Python files.
        try:
            config_file = open("assets/config.json", "r")
        except FileNotFoundError:
            config_file = open("config.json", "r")
        with config_file:
            self.config = json.load(config_file)

        self.width, self.height = self.config["board_size"]
        self.worktop_dishes = {}  # (x, y) -> Dish
    
    def draw_drawers(self):
        for drawer in self.config["drawers"]:
            positionx=drawer["position"][0]
            positiony=drawer["position"][1]
            sprites1=drawer["sprites"][0]
            sprites2=drawer["sprites"][1]
            sprites1*=16
            sprites2*=16
            pyxel.blt(positionx,positiony,0,sprites1,sprites2,16,16)
        
    def draw_stations(self):
        for station in self.config["stations"]:
            positionx=station["position"][0]
            positiony=station["position"][1]
            sprites1=station["sprites"][0]
            sprites2=station["sprites"][1]
            sprites1*=16
            sprites2*=16
            pyxel.blt(positionx,positiony,0,sprites1,sprites2,16,16)
            
    def draw_tiles(self):
        for tile in self.config["tiles"]:
            sprites1=tile["sprites"][0]
            sprites2=tile["sprites"][1]
            sprites1*=16
            sprites2*=16
            i=0
            if tile["name"] == "floor":
                for row in tile["rows"]:
                    i+=1
                    for column in range(12):
                        white1=tile["sprites"][2]*16
                        white2=tile["sprites"][3]*16
                        x = column * 16
                        y = 32 + row * 16
                        if i%2:
                            if column%2:
                                pyxel.blt(x,y,0,sprites1,sprites2,16,16)
                            else:
                                pyxel.blt(x,y,0,white1,white2,16,16)
                        else:
                            if column%2:
                                pyxel.blt(x,y,0,white1,white2,16,16)
                            else:
                                pyxel.blt(x,y,0,sprites1,sprites2,16,16)
            else:
                for position in tile["positions"]:
                    x = position[0]
                    y = position[1]
                    pyxel.blt(x,y,0,sprites1,sprites2,16,16)
                    
                    
    def can_move(self, x, y):
    # Get the rows where the chef is allowed to walk
        floor_rows = []
        for tile in self.config["tiles"]:
            if tile["name"] == "floor":
                floor_rows.extend(tile["rows"])
    # Check all four corners of the chef
        corners = [
            (x, y),
            (x + 15, y),
            (x, y + 15),
            (x + 15, y + 15)
        ]
        for px, py in corners:
            column = px // 16
            row = (py - 32) // 16
            if column < 0 or column >= 12:
                return False
            if row not in floor_rows:
                return False

    # Collect positions of objects that block movement
        obstacles = []

        for category in ["drawers", "stations"]:
            for item in self.config[category]:
                obstacles.append(item["position"])

        for tile in self.config["tiles"]:
            if tile["name"] != "floor":
                if "positions" in tile:
                    obstacles.extend(tile["positions"])
    # Check whether the chef overlaps an obstacle
        for ox, oy in obstacles:
            if (x < ox + 16 and x + 16 > ox and y < oy + 16 and y + 16 > oy):
                return False
        return True
                
    def get_adjacent_object(self, chef, reach=4):   
    # drawers and stations already have "position"
        candidates = []
        for category in ["drawers", "stations"]:
            candidates.extend(self.config[category])
    # free worktops live in tiles with a "positions" list,
    # so make one item per worktop
        for tile in self.config["tiles"]:
            if tile["name"] == "free_worktop" or tile['name']=="pass":
                for pos in tile["positions"]:
                    candidates.append({"name": tile["name"], "position": pos})

        closest = None
        best = None
        for item in candidates:
            ox, oy = item["position"]
        # Chef box (16x16) touch object box, with a few px of slack
            touching = (chef.x < ox + 16 + reach and chef.x + 16 > ox - reach and chef.y < oy + 16 + reach and chef.y + 16 > oy - reach)
            if touching:
                dist = abs(chef.x - ox) + abs(chef.y - oy)
                if best is None or dist < best:
                    best = dist
                    closest = item
        return closest
    
    def draw_worktop_dishes(self):
        for (x, y), dish in self.worktop_dishes.items():
            for img in dish.images:
                pyxel.blt(x, y + 2, *img, 0, 0.7)
    
    
    def draw(self):
        self.draw_tiles()
        self.draw_stations()
        self.draw_drawers()
        self.draw_worktop_dishes()