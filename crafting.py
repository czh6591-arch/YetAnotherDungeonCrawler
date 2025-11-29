#modules/libraries
import pygame
from pygame.locals import *
import json

#imported scripts
from level_constants import *
from inventory import Item

class CraftingSystem:
    """Class to handle item crafting"""
    def __init__(self, inventory):
        self.inventory = inventory
        self.recipes = self.load_recipes()
        
    def load_recipes(self):
        """Load crafting recipes from JSON file"""
        try:
            with open('craft_recipes.json', 'r') as f:
                data = json.load(f)
                return data.get('recipes', [])
        except FileNotFoundError:
            print("craft_recipes.json file not found")
            return []
            
    def can_craft(self, recipe_name):
        """Check if player has enough materials to craft a recipe"""
        recipe = next((r for r in self.recipes if r['name'] == recipe_name), None)
        if not recipe:
            return False
            
        for material, count in recipe['materials'].items():
            if self.inventory.get_item_count(material) < count:
                return False
        return True
        
    def craft_item(self, recipe_name):
        """Craft an item from a recipe"""
        recipe = next((r for r in self.recipes if r['name'] == recipe_name), None)
        if not recipe:
            return False
            
        # Check if player has enough materials
        if not self.can_craft(recipe_name):
            return False
            
        # Consume materials
        if not self.inventory.consume_materials(recipe['materials']):
            return False
            
        # Create and add the crafted item
        crafted_item = Item(recipe['name'], recipe['type'], recipe['stats'])
        self.inventory.add_item(crafted_item)
        return True
        
    def get_available_recipes(self):
        """Get list of recipes player can craft"""
        available = []
        for recipe in self.recipes:
            if self.can_craft(recipe['name']):
                available.append(recipe)
        return available