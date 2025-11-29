#modules/libraries
import pygame
from pygame.locals import *
import math
import numpy as np

#imported scripts
from level_constants import *

class FogOfWar:
    """Class to handle fog of war and vision"""
    def __init__(self, map_width, map_height):
        self.map_width = map_width
        self.map_height = map_height
        
        # Create fog surface
        self.fog_surface = pygame.Surface((map_width * TILE_SIZE, map_height * TILE_SIZE), pygame.SRCALPHA)
        self.fog_surface.fill((0, 0, 0, 255))  # Fully opaque fog
        
        # Create a vision mask for line of sight calculations
        self.vision_mask = pygame.Surface((map_width * TILE_SIZE, map_height * TILE_SIZE), pygame.SRCALPHA)
        
    def update(self, player_pos, tile_map, radius=5):
        """Update the fog of war based on player's position and line of sight"""
        # Clear vision mask
        self.vision_mask.fill((0, 0, 0, 0))
        
        # Get player's tile position
        player_tile_x = int(player_pos[0] // TILE_SIZE)
        player_tile_y = int(player_pos[1] // TILE_SIZE)
        
        # Calculate line of sight using ray casting
        for angle in range(360):
            rad = math.radians(angle)
            dx = math.cos(rad)
            dy = math.sin(rad)
            
            x, y = player_pos
            for i in range(radius * TILE_SIZE):
                # Calculate next point along the ray
                x += dx
                y += dy
                
                # Check if we're outside the map
                tile_x = int(x // TILE_SIZE)
                tile_y = int(y // TILE_SIZE)
                if tile_x < 0 or tile_x >= self.map_width or tile_y < 0 or tile_y >= self.map_height:
                    break
                
                # Check if the tile is a wall
                tile = tile_map.get((tile_x, tile_y))
                if tile and hasattr(tile, 'tile_id') and tile.tile_id == WALL:
                    # Draw the wall tile and break
                    pygame.draw.rect(self.vision_mask, (255, 255, 255, 255), (tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
                    break
                elif tile:
                    # Draw the visible tile
                    pygame.draw.rect(self.vision_mask, (255, 255, 255, 255), (tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        
        # Update the fog surface
        self.fog_surface.blit(self.vision_mask, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        
    def draw(self, surface):
        """Draw the fog of war on the given surface"""
        surface.blit(self.fog_surface, (0, 0))