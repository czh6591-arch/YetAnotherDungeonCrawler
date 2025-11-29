#modules/libraries
import pygame
from pygame.locals import *
import sys

#imported scripts
from level_constants import *
from crafting import CraftingSystem

class CraftingUI:
    """Class to handle crafting UI"""
    def __init__(self, player):
        self.player = player
        self.crafting_system = CraftingSystem(player.inventory)
        self.font = pygame.font.Font(None, 24)
        self.open = False
        
        # UI dimensions
        self.width = 800
        self.height = 600
        self.x = (MAP_WIDTH * TILE_SIZE + DISPLAY_AREA_WIDTH * TILE_SIZE - self.width) // 2
        self.y = (MAP_HEIGHT * TILE_SIZE - self.height) // 2
        
        # UI surfaces
        self.background = pygame.Surface((self.width, self.height))
        self.background.fill((30, 30, 30))
        pygame.draw.rect(self.background, (100, 100, 100), (0, 0, self.width, self.height), 5)
        
        # Tabs
        self.tabs = ["Weapons", "Armor", "Materials", "Consumables", "Lights"]
        self.active_tab = 0
        
        # Selected recipe
        self.selected_recipe = None
        
        # Scroll positions
        self.recipe_scroll = 0
        self.inventory_scroll = 0
        
        # Buttons
        self.craft_button = pygame.Rect(self.width - 200, self.height - 100, 180, 50)
        self.craft_button_text = self.font.render("Craft Item", True, (255, 255, 255))
        
        # Close button
        self.close_button = pygame.Rect(self.width - 50, 10, 40, 30)
        self.close_button_text = self.font.render("X", True, (255, 255, 255))
        
    def handle_events(self, event):
        """Handle UI events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.open = False
                
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Get mouse position relative to UI
            mouse_x, mouse_y = event.pos
            ui_x = mouse_x - self.x
            ui_y = mouse_y - self.y
            
            # Check close button
            if self.close_button.collidepoint(ui_x, ui_y):
                self.open = False
                return
            
            # Check tabs
            for i, tab in enumerate(self.tabs):
                tab_rect = pygame.Rect(50 + i * 120, 20, 100, 30)
                if tab_rect.collidepoint(ui_x, ui_y):
                    self.active_tab = i
                    self.recipe_scroll = 0
                    return
                    
            # Check craft button
            if self.craft_button.collidepoint(ui_x, ui_y) and self.selected_recipe:
                if self.crafting_system.craft_item(self.selected_recipe['name']):
                    print(f"Crafted {self.selected_recipe['name']}!")
                else:
                    print("Not enough materials!")
                return
                
            # Check recipe list
            recipe_start_y = 70
            recipe_height = 30
            recipes = self.get_filtered_recipes()
            
            for i, recipe in enumerate(recipes[self.recipe_scroll:self.recipe_scroll+15]):
                recipe_rect = pygame.Rect(50, recipe_start_y + i * recipe_height, 300, recipe_height - 5)
                if recipe_rect.collidepoint(ui_x, ui_y):
                    self.selected_recipe = recipe
                    return
            
            # Check inventory items
            inventory_start_y = 70
            inventory_height = 30
            items_per_page = 15
            
            for i, item in enumerate(self.player.inventory.items[self.inventory_scroll:self.inventory_scroll+items_per_page]):
                item_rect = pygame.Rect(self.width - 350, inventory_start_y + i * inventory_height, 300, inventory_height - 5)
                if item_rect.collidepoint(ui_x, ui_y):
                    if self.player.inventory.equip_item(item):
                        self.player.update_stats()
                    return
            
        # Handle mouse wheel for scrolling
        if event.type == pygame.MOUSEWHEEL:
            if ui_x < 400:
                self.recipe_scroll = max(0, self.recipe_scroll - event.y)
            else:
                self.inventory_scroll = max(0, self.inventory_scroll - event.y)
    
    def get_filtered_recipes(self):
        """Get recipes filtered by active tab"""
        all_recipes = self.crafting_system.recipes
        tab = self.tabs[self.active_tab].lower()
        
        if tab == "weapons":
            return [r for r in all_recipes if r['type'] == 'weapon']
        elif tab == "armor":
            return [r for r in all_recipes if r['type'] == 'armor']
        elif tab == "materials":
            return [r for r in all_recipes if r['type'] == 'material']
        elif tab == "consumables":
            return [r for r in all_recipes if r['type'] == 'consumable']
        elif tab == "lights":
            return [r for r in all_recipes if r['type'] == 'light']
        else:
            return all_recipes
    
    def draw(self, surface):
        """Draw the crafting UI"""
        if not self.open:
            return
            
        # Draw background
        surface.blit(self.background, (self.x, self.y))
        
        # Draw title
        title_text = self.font.render("Crafting Menu", True, (255, 255, 255))
        surface.blit(title_text, (self.x + self.width//2 - title_text.get_width()//2, self.y + 10))
        
        # Draw close button
        pygame.draw.rect(surface, (200, 50, 50), (self.x + self.close_button.x, self.y + self.close_button.y, self.close_button.width, self.close_button.height))
        surface.blit(self.close_button_text, (self.x + self.close_button.x + 15, self.y + self.close_button.y + 5))
        
        # Draw tabs
        for i, tab in enumerate(self.tabs):
            tab_rect = pygame.Rect(self.x + 50 + i * 120, self.y + 20, 100, 30)
            if i == self.active_tab:
                pygame.draw.rect(surface, (150, 150, 150), tab_rect)
            else:
                pygame.draw.rect(surface, (80, 80, 80), tab_rect)
            
            tab_text = self.font.render(tab, True, (255, 255, 255))
            surface.blit(tab_text, (tab_rect.x + tab_rect.width//2 - tab_text.get_width()//2, tab_rect.y + 5))
        
        # Draw recipe list
        recipe_start_y = 70
        recipe_height = 30
        recipes = self.get_filtered_recipes()
        
        # Draw recipe list background
        pygame.draw.rect(surface, (50, 50, 50), (self.x + 50, self.y + recipe_start_y, 300, 450))
        
        # Draw recipes
        for i, recipe in enumerate(recipes[self.recipe_scroll:self.recipe_scroll+15]):
            y = self.y + recipe_start_y + i * recipe_height
            
            # Highlight selected recipe
            if self.selected_recipe and self.selected_recipe['name'] == recipe['name']:
                pygame.draw.rect(surface, (80, 80, 80), (self.x + 50, y, 300, recipe_height - 5))
            
            # Check if player can craft this recipe
            can_craft = self.crafting_system.can_craft(recipe['name'])
            text_color = (255, 255, 255) if can_craft else (100, 100, 100)
            
            recipe_text = self.font.render(recipe['name'], True, text_color)
            surface.blit(recipe_text, (self.x + 60, y + 5))
        
        # Draw recipe details
        if self.selected_recipe:
            details_x = self.x + 400
            details_y = self.y + 70
            
            # Draw recipe name
            name_text = self.font.render(f"Recipe: {self.selected_recipe['name']}", True, (255, 255, 255))
            surface.blit(name_text, (details_x, details_y))
            
            # Draw recipe type
            type_text = self.font.render(f"Type: {self.selected_recipe['type']}", True, (255, 255, 255))
            surface.blit(type_text, (details_x, details_y + 30))
            
            # Draw recipe stats
            if self.selected_recipe['stats']:
                stats_text = self.font.render(f"Stats: {self.selected_recipe['stats']}", True, (255, 255, 255))
                surface.blit(stats_text, (details_x, details_y + 60))
            
            # Draw required materials
            materials_title = self.font.render("Required Materials:", True, (255, 255, 255))
            surface.blit(materials_title, (details_x, details_y + 90))
            
            for i, (material, count) in enumerate(self.selected_recipe['materials'].items()):
                available = self.player.inventory.get_item_count(material)
                material_text = self.font.render(f"{material}: {available}/{count}", True, (255, 255, 255) if available >= count else (200, 50, 50))
                surface.blit(material_text, (details_x + 20, details_y + 120 + i * 25))
        
        # Draw inventory list
        inventory_start_y = 70
        inventory_height = 30
        
        # Draw inventory background
        pygame.draw.rect(surface, (50, 50, 50), (self.x + self.width - 350, self.y + inventory_start_y, 300, 450))
        
        # Draw inventory items
        for i, item in enumerate(self.player.inventory.items[self.inventory_scroll:self.inventory_scroll+15]):
            y = self.y + inventory_start_y + i * inventory_height
            
            # Highlight equipped items
            if item in self.player.inventory.equipped.values():
                pygame.draw.rect(surface, (80, 120, 80), (self.x + self.width - 350, y, 300, inventory_height - 5))
            
            item_text = self.font.render(f"{item.name} ({item.item_type})", True, (255, 255, 255))
            surface.blit(item_text, (self.x + self.width - 340, y + 5))
        
        # Draw craft button
        if self.selected_recipe:
            if self.crafting_system.can_craft(self.selected_recipe['name']):
                pygame.draw.rect(surface, (50, 200, 50), (self.x + self.craft_button.x, self.y + self.craft_button.y, self.craft_button.width, self.craft_button.height))
            else:
                pygame.draw.rect(surface, (100, 100, 100), (self.x + self.craft_button.x, self.y + self.craft_button.y, self.craft_button.width, self.craft_button.height))
            
            surface.blit(self.craft_button_text, (self.x + self.craft_button.x + 50, self.y + self.craft_button.y + 15))