#modules/libraries
import pygame
from pygame.locals import *
import json

#imported scripts
from level_constants import *

class Item:
    """Class to represent an item"""
    def __init__(self, name, item_type, stats=None):
        self.name = name
        self.item_type = item_type
        self.stats = stats or {}
        
    def __str__(self):
        return f"{self.name} ({self.item_type}) - {self.stats}"

class Inventory:
    """Class to handle player inventory"""
    def __init__(self, capacity=20):
        self.capacity = capacity
        self.items = []
        self.equipped = {
            "weapon": None,
            "armor": None,
            "accessory": None
        }
        
    def add_item(self, item):
        """Add an item to the inventory"""
        if len(self.items) < self.capacity:
            self.items.append(item)
            return True
        return False
        
    def remove_item(self, item):
        """Remove an item from the inventory"""
        if item in self.items:
            self.items.remove(item)
            return True
        return False
        
    def equip_item(self, item):
        """Equip an item"""
        if item.item_type in self.equipped:
            # Unequip current item if any
            current = self.equipped[item.item_type]
            if current:
                self.items.append(current)
            
            # Equip new item
            self.equipped[item.item_type] = item
            self.items.remove(item)
            return True
        return False
        
    def get_item_count(self, item_name):
        """Get the count of a specific item"""
        return sum(1 for item in self.items if item.name == item_name)
        
    def consume_materials(self, materials):
        """Consume materials from inventory"""
        for name, count in materials.items():
            available = self.get_item_count(name)
            if available < count:
                return False
            
            # Remove the required number of items
            removed = 0
            i = 0
            while i < len(self.items) and removed < count:
                if self.items[i].name == name:
                    del self.items[i]
                    removed += 1
                else:
                    i += 1
        return True