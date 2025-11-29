#modules/libraries
import pygame
from pygame.locals import *
import math
import numpy as np

#imported scripts
from level_constants import *

class LightSource:
    """Class to represent a light source"""
    def __init__(self, x, y, radius=3, intensity=255, color=(255, 255, 0)):
        self.x = x
        self.y = y
        self.radius = radius
        self.intensity = intensity
        self.color = color
        
        # Create light surface
        self.surface = pygame.Surface((radius * 2 * TILE_SIZE, radius * 2 * TILE_SIZE), pygame.SRCALPHA)
        self.update_surface()
        
    def update_surface(self):
        """Update the light surface with gradient"""
        self.surface.fill((0, 0, 0, 0))
        
        # Create radial gradient
        for r in range(self.radius * TILE_SIZE, 0, -1):
            alpha = int(self.intensity * (r / (self.radius * TILE_SIZE)))
            pygame.draw.circle(self.surface, (*self.color, alpha), 
                             (self.radius * TILE_SIZE, self.radius * TILE_SIZE), r)
    
    def draw(self, surface):
        """Draw the light source on the given surface"""
        surface.blit(self.surface, (self.x - self.radius * TILE_SIZE, self.y - self.radius * TILE_SIZE), special_flags=pygame.BLEND_RGBA_ADD)

class LightManager:
    """Class to manage all light sources"""
    def __init__(self):
        self.lights = []
        self.player_light = None
        
    def add_light(self, light):
        """Add a light source"""
        self.lights.append(light)
        
    def set_player_light(self, light):
        """Set the player's light source"""
        self.player_light = light
        
    def update_player_light(self, x, y):
        """Update the player's light source position"""
        if self.player_light:
            self.player_light.x = x
            self.player_light.y = y
            
    def draw(self, surface):
        """Draw all light sources"""
        for light in self.lights:
            light.draw(surface)
        if self.player_light:
            self.player_light.draw(surface)