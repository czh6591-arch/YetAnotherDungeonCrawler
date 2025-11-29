#modules/libraries
import pygame, sys
from pygame.locals import *
import random

#imported scripts
import level
from level_constants import *
import gameplay
from gameplay_constants import *
import display
import fog_of_war
import light_manager
from light_manager import LightSource
import crafting_ui


#set False to mute music
MUSIC = True

#global variables
dungeon = None
weightedgrid = None
player = None
allenemies = []

def create_level():
    global dungeon
    global weightedgrid
    global player
    global allenemies
    global fog
    global light_manager
    global crafting_ui

    # Create dungeon with appropriate dimensions
    dungeon_width = 50
    dungeon_height = 50
    dungeon = level.Dungeon(dungeon_width, dungeon_height, gameplay.screen)

    player_room = dungeon.pick_random_room()
    player_spawn_point = player_room.pick_interior_point()
    player_spawn_point = tuple([c*TILE_SIZE for c in player_spawn_point])
    player = gameplay.Player(player_spawn_point[0], player_spawn_point[1], 0)

    num_enemies = random.randint(1, 5)

    for enemy in range(num_enemies):
        enemy_room = random.choice(dungeon.filter_rooms(player_room))
        enemy_spawn_point = enemy_room.pick_interior_point()
        enemy_spawn_point = tuple([c*TILE_SIZE for c in enemy_spawn_point])

        enemy = gameplay.Enemy(enemy_spawn_point[0], enemy_spawn_point[1], random.randint(1, 2))
        allenemies.append(enemy)

    # Add some items to the dungeon
    num_items = random.randint(5, 10)
    for _ in range(num_items):
        item_room = random.choice(dungeon.rooms)
        item_x, item_y = item_room.pick_interior_point()
        item_x *= TILE_SIZE
        item_y *= TILE_SIZE
        # Add a random item (wood, stone, or herb)
        item_type = random.choice(['Wood', 'Stone', 'Herb'])
        item = gameplay.Item(item_type, 'material')
        dungeon.add_item(item, item_x, item_y)

    dungeon.place_ladder(player_room)

    weightedgrid = gameplay.WeightedTileGrid(MAP_WIDTH,MAP_HEIGHT)
    weightedgrid.getwalls(dungeon)

    # Initialize fog of war
    fog = fog_of_war.FogOfWar(MAP_WIDTH, MAP_HEIGHT)

    # Initialize light manager
    light_manager = light_manager.LightManager()
    
    # Add some fixed lights in random rooms
    for _ in range(3):
        room = random.choice(dungeon.rooms)
        x, y = room.pick_interior_point()
        x *= TILE_SIZE
        y *= TILE_SIZE
        light = LightSource(x, y, radius=2, intensity=200)
        light_manager.add_light(light)
    
    # Give player a default light source
    player_light = LightSource(player.rect.x, player.rect.y, radius=3, intensity=255)
    light_manager.set_player_light(player_light)
    
    # Initialize crafting UI
    crafting_ui = crafting_ui.CraftingUI(player)

    da = display.DisplayArea()
    da.fill_area()

if MUSIC:
    pygame.mixer.music.load(song1)
    pygame.mixer.music.play(-1)

create_level()
running = True

while running:
    dungeon.draw((dungeon.width,), (dungeon.height,))

    player.draw()
    gameplay.checkhp(allenemies)
    
    # Update and draw fog of war
    fog.update((player.rect.x, player.rect.y), dungeon.tile_map)
    fog.draw(level.DISPLAY_SURFACE)
    
    # Draw enemies after fog to ensure they're only visible in lit areas
    for enemy in allenemies:
        enemy.draw()
    
    # Update and draw lights
    light_manager.update_player_light(player.rect.x, player.rect.y)
    light_manager.draw(level.DISPLAY_SURFACE)
    
    # Draw crafting UI if open
    crafting_ui.draw(level.DISPLAY_SURFACE)
    
    #win game/next level
    if dungeon.check_ladder_reached(player):
        print("Ladder reached")
        create_level()

    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.attack(allenemies)
            if event.key == pygame.K_c:
                crafting_ui.open = not crafting_ui.open
        if event.type == QUIT:
            running = False
        
        # Handle crafting UI events
        if crafting_ui.open:
            crafting_ui.handle_events(event)

    for enemy in allenemies:
        enemy.chase_player(player, weightedgrid)
        enemy.attack(player)

    if player.died():
        player.draw()
        pygame.display.update()
        print("GAME OVER")
        running = False

    keys_pressed = pygame.key.get_pressed()
    if keys_pressed[K_LEFT]:
        player.move(-1,0,dungeon.tile_map)
    if keys_pressed[K_RIGHT]:
        player.move(1,0,dungeon.tile_map)
    if keys_pressed[K_UP]:
        player.move(0,1,dungeon.tile_map)
    if keys_pressed[K_DOWN]:
        player.move(0,-1,dungeon.tile_map)

    # Check for item pickups
    player_tile_x = int(player.rect.x // TILE_SIZE)
    player_tile_y = int(player.rect.y // TILE_SIZE)
    tile = dungeon.tile_map.get((player_tile_x, player_tile_y))
    if tile and hasattr(tile, 'name'):
        # This is an item, add to inventory
        player.inventory.add_item(tile)
        # Remove from dungeon
        dungeon.items.remove(tile)
        dungeon.tile_map[(player_tile_x, player_tile_y)] = level.Tile(level.FLOOR, player_tile_x, player_tile_y)

    pygame.display.update()
    fpsClock.tick(FPS)

pygame.quit()
sys.exit()
