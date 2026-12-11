"""
Author: Programming professors. PLG. UC3M
Since: 2026-11-03
Version: 1.0    

This is the main file of the project. It will create a Board object, that in
the init will initialize the game and will run the game.
"""
#from playsound3 import playsound

#sound = playsound("music.mp3", block=False)  # plays in the background
# sound.stop() to stop it


from board import Board
# Creating the board object will also initialize pyxel
board = Board(192, 176)

