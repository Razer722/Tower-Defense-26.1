import pygame as pg

class Tile:
    def __init__(self, x, y):
        self.rect = pg.Rect(x, y, 100, 100) # Each tile is 100x100 pixels
        self.captured = False
        self.building = None # Can be "Farm", "Shelter", or "Workshop"