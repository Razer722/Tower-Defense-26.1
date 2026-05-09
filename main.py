import pygame as pg
import constants as c
from Enemy import Enemy  # From Enemy file import the enemy class
from world import World
from turret import Turret
from buttons import Button
import json
from turret_data import TURRET_DATA
from city import Tile

"""
    if game_over == False:
        # check if player has lost
        if world.health <= 0:
            game_over = True
            game_outcome = -1  # Loss
        # Check if player has won
        if world.level > c.TOTAL_LEVELS:
            game_over = True
            game_outcome = 1  # Win

        # ---------- Update Groups ----------
        enemy_group.update(world)
        turret_group.update(enemy_group, world, shockwave_group)
        shockwave_group.update()

        # Highlight selected turret
        if selected_turret:
            selected_turret.selected = True

        # -------------------- Draw level --------------------
        world.draw(screen)

        # -------------------- Draw enemy path (draw waypoints) (optional) --------------------
        pg.draw.lines(screen, "grey0", False, world.waypoints)

        # -------------------- Draw Groups --------------------
        enemy_group.draw(screen)
        shockwave_group.draw(screen)
        for turret in turret_group:
            turret.draw(screen)

        # Check if you have lost the game
        if game_over == False:
            # -------------------- Check if level has been started --------------------
            if level_started == False:
                if begin_button.draw(screen):
                    level_started = True
            else:
                # Fast-forward option
                world.game_speed = 1
                if fast_forward_button.draw(screen):
                    world.game_speed = 3
                # -------------------- Spawn enemies --------------------
                if pg.time.get_ticks() - last_enemy_spawn > (c.SPAWN_COOLDOWN / world.game_speed):
                    # -------------------- Enemy --------------------
                    if world.spawned_enemies < len(world.enemy_list):
                        enemy_type = world.enemy_list[world.spawned_enemies]
                        enemy = Enemy(enemy_type, world.waypoints, enemy_images)
                        enemy_group.add(enemy)  # add enemy to enemy list
                        world.spawned_enemies += 1
                        last_enemy_spawn = pg.time.get_ticks()

            # Check if wave has finished
            if world.check_level_complete() == True:
                world.money += c.LEVEL_COMPLETE_REWARD
                world.level += 1
                level_started = False
                last_enemy_spawn = pg.time.get_ticks()
                world.reset_level()
                world.process_enemies()

            # Draw turret on mouse when placing
            if placing_turrets:
                mouse_pos = pg.mouse.get_pos()
                # Change cursor_turret to use the active type
                cursor_img = cursor_images[active_turret_type]
                rect = cursor_img.get_rect()
                rect.center = mouse_pos
                screen.blit(cursor_img, rect)
        else:
            pg.draw.rect(screen, "darkgreen", (200 + 75, 200 + 75, 400, 200), border_radius=30)
            if game_outcome == -1:
                draw_text("GAME OVER", large_font, "grey0", 310 + 75, 230 + 75)
            elif game_outcome == 1:
                draw_text("YOU WIN!", large_font, "grey0", 310 + 75, 230 + 75)
            if restart_button.draw(screen):
                game_over = False
                level_started = False
                placing_turrets = False
                selected_turret = None
                last_enemy_spawn = pg.time.get_ticks()
                world = World(world_data, map_image)
                world.process_data()
                world.process_enemies()
                # Clear Groups
                enemy_group.empty()
                turret_group.empty()
                shockwave_group.empty()
                used_turrets.empty()

    # print(turret_group)  # FOR DEBUGGING HOW MANY TURRETS EXIST
    """

# ---------- Initialize pygame ----------
pg.init()

# ---------- Create Clock ----------
clock = pg.time.Clock()

# ---------- Create game window ----------
screen = pg.display.set_mode((c.SCREEN_WIDTH + c.SIDE_PANEL, c.SCREEN_HEIGHT))
pg.display.set_caption("Tower Defense")

# ---------- Game Variables ----------
current_game_state = "CITY"  # Possible states: "CITY", "BATTLE", "UPGRADE_MENU"
player_inventory = [{"basic_turret": 3}, {"basic_turret": 3}]
used_turrets = []
player_coins = c.player_data["coins"]
current_time = pg.time.get_ticks()
all_tiles = []
building_types = ["farm", "shelter", "workshop", "plains", "forest", "lake"]
last_income_time = pg.time.get_ticks()
game_over = False
game_outcome = 0  # -1 is a loss | 1 is a win
level_started = False
last_enemy_spawn = pg.time.get_ticks()
placing_turrets = False
selected_turret = None
selected_city_tile = False
active_turret_type = "basic"
buy_buttons = {}
font = pg.font.Font('Turrets/General/BasicFont.ttf', 16)
text_surf = font.render("FARM", False, (255, 255, 255))

# ---------- Load Images ----------
# Map
map_image = pg.image.load('MapForEnemiesOrPlacingTurrets.png').convert_alpha()

# Turret Images
turret_spritesheets = {
    "basic": pg.image.load(f'Turrets/Spritesheets/basic/level1.png').convert_alpha(),
    "bomb": pg.image.load('Turrets/Spritesheets/bomb/bomb.png').convert_alpha(),
    "ice": pg.image.load('Turrets/Spritesheets/ice/ice.png').convert_alpha(),
    "tesla": pg.image.load('Turrets/Spritesheets/tesla/tesla.png').convert_alpha(),
    "laser": pg.image.load('Turrets/Spritesheets/laser/laser.png').convert_alpha(),
    "poison": pg.image.load('Turrets/Spritesheets/poison/poison.png').convert_alpha(),
    "shockwave": pg.image.load('Turrets/Spritesheets/railgun/railgun.png').convert_alpha(),
    "flamethrower": pg.image.load('Turrets/Spritesheets/flamethrower/flamethrower.png').convert_alpha(),
    "cannon": pg.image.load('Turrets/Spritesheets/cannon/cannon.png').convert_alpha()
}
cursor_images = {
    "basic": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/basic.png').convert_alpha(), (25, 25)),
    "bomb": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/bomb.png').convert_alpha(), (25, 25)),
    "ice": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/ice.png').convert_alpha(), (25, 25)),
    "tesla": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/tesla.png').convert_alpha(), (25, 25)),
    "laser": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/laser.png').convert_alpha(), (25, 25)),
    "poison": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/poison.png').convert_alpha(), (25, 25)),
    "shockwave": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/railgun.png').convert_alpha(), (25, 25)),
    "flamethrower": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/flamethrower.png').convert_alpha(), (25, 25)),
    "cannon": pg.transform.scale(pg.image.load('Turrets/ActualTurrets/cannon.png').convert_alpha(), (25, 25))
}
turret_types = ["basic", "bomb", "ice", "tesla", "laser", "poison", "shockwave", "flamethrower", "cannon"]

# Enemies
enemy_images = {
    "weak": pg.image.load('Enemies/weak.png').convert_alpha(),
    "medium": pg.image.load('Enemies/medium.png').convert_alpha(),
    "strong": pg.image.load('Enemies/strong.png').convert_alpha(),
    "elite": pg.image.load('Enemies/elite.png').convert_alpha(),
    "slimer": pg.image.load('Enemies/slimer.png').convert_alpha(),
    "boss": pg.image.load('Enemies/boss.png').convert_alpha()
}
# ------------------------------------------------- Buttons ------------------------------------------------------------
#  -- Turrets --
buy_turret_image = pg.transform.scale(pg.image.load("Turrets/General/BasicTurret.png").convert_alpha(), (150, 50))
bomb_turret_image = pg.transform.scale(pg.image.load('Turrets/General/BombTower.png').convert_alpha(), (150, 50))
cannon_turret_image = pg.transform.scale(pg.image.load('Turrets/General/cannon.png').convert_alpha(), (150, 50))
flamethrower_turret_image = pg.transform.scale(pg.image.load('Turrets/General/flamethrower.png').convert_alpha(), (150, 50))
ice_turret_image = pg.transform.scale(pg.image.load('Turrets/General/ice.png').convert_alpha(), (150, 50))
laser_turret_image = pg.transform.scale(pg.image.load('Turrets/General/laser.png').convert_alpha(), (150, 50))
poison_turret_image = pg.transform.scale(pg.image.load('Turrets/General/poison.png').convert_alpha(), (150, 50))
railgun_turret_image = pg.transform.scale(pg.image.load('Turrets/General/railgun.png').convert_alpha(), (150, 50))
tesla_turret_image = pg.transform.scale(pg.image.load('Turrets/General/tesla.png').convert_alpha(), (150, 50))
# -- General --
cancel_image = pg.transform.scale(pg.image.load("Turrets/General/cancel.png").convert_alpha(), (150, 50))
upgrade_turret_image = pg.transform.scale(pg.image.load('Turrets/General/UpgradeTurretButton.png').convert_alpha(), (150, 50))
begin_image = pg.transform.scale(pg.image.load('Turrets/General/BeginLevel.png').convert_alpha(), (150, 50))
restart_image = pg.image.load('Turrets/General/RestartGame.png').convert_alpha()
fast_forward_image = pg.transform.scale(pg.image.load('Turrets/General/FastForward.png').convert_alpha(), (150, 50))
sell_turret_image = pg.transform.scale(pg.image.load('Turrets/General/SellTurret.png').convert_alpha(), (150, 50))
start_battle_img = pg.transform.scale(pg.image.load('City/start_battle.jpg').convert_alpha(), (64, 64))
# -- City --
farm_image = pg.transform.scale(pg.image.load('City/farm.png').convert_alpha(), (90, 90))
shelter_image = pg.transform.scale(pg.image.load('City/shelter.png').convert_alpha(), (90, 90))
workshop_image = pg.transform.scale(pg.image.load('City/workshop.png').convert_alpha(), (90, 90))
lake_image = pg.transform.scale(pg.image.load('City/lake.png').convert_alpha(), (90, 90))
plains_image = pg.transform.scale(pg.image.load('City/plains.png').convert_alpha(), (90, 90))
forest_image = pg.transform.scale(pg.image.load('City/forest.png').convert_alpha(), (90, 90))
building_images = {
    "farm": farm_image,
    "shelter": shelter_image,
    "workshop": workshop_image,
    "plains": plains_image,
    "forest": forest_image,
    "lake": lake_image,
}

# Not yet configured
# basic_turret_image = pg.transform.scale(pg.image.load('Turrets/General/BasicTurret.png').convert_alpha(), (150, 50))
sniper_turret_image = pg.transform.scale(pg.image.load('Turrets/General/SniperTurret.png').convert_alpha(), (150, 50))

# GUI
heart_image = pg.image.load('Turrets/General/heart.png').convert_alpha()
coin_image = pg.image.load('Turrets/General/coin.png').convert_alpha()
logo_image = pg.image.load('Turrets/General/logo.png').convert_alpha()

# Load sounds (I don't have a sound yet but This is the code)
shot_fx = pg.mixer.Sound('Turrets/General/shot.ogg')
shot_fx.set_volume(0.25)

# ---------- Load JSON data for level ----------
with open('Waypoints.tmj') as file:
    world_data = json.load(file)

# Load fonts for displaying text on the screen
text_font = pg.font.SysFont("Consolas", 24, bold=True)
large_font = pg.font.SysFont("Consolas", 36)


# Function for outputting text onto the screen
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


def display_data():
    # Draw panel
    pg.draw.rect(screen, "grey100", (c.SCREEN_WIDTH, 0, c.SIDE_PANEL, 400), 10)
    pg.draw.rect(screen, "navyblue", (c.SCREEN_WIDTH, 0, c.SIDE_PANEL, c.SCREEN_HEIGHT))
    screen.blit(logo_image, (c.SCREEN_WIDTH, 825))
    # Display data:
    draw_text("Level: " + str(world.level), text_font, "white", c.SCREEN_WIDTH + 10, 10)
    screen.blit(heart_image, (c.SCREEN_WIDTH + 10, 25))
    draw_text(str(world.health), text_font, "red", c.SCREEN_WIDTH + 50, 40)
    screen.blit(coin_image, (c.SCREEN_WIDTH + 10, 55))
    draw_text(str(world.money), text_font, "green", c.SCREEN_WIDTH + 50, 70)


def create_turret(mouse_pos, turret_type):
    mouse_tile_x = mouse_pos[0] // c.TILE_SIZE
    mouse_tile_y = mouse_pos[1] // c.TILE_SIZE
    mouse_tile_num = (mouse_tile_y * c.COLS) + mouse_tile_x

    if world.tile_map[mouse_tile_num] == 884:
        space_is_free = True
        for turret in turret_group:
            if (mouse_tile_x, mouse_tile_y) == (turret.tile_x, turret.tile_y):
                space_is_free = False

        if space_is_free:
            cost = TURRET_DATA[turret_type][0]["cost"]
            if world.money >= cost:
                new_turret = Turret(turret_spritesheets[turret_type], mouse_tile_x, mouse_tile_y, shot_fx, turret_type)
                turret_group.add(new_turret)
                world.money -= cost
                used_turrets.append(new_turret)


def select_turret(mouse_pos):
    mouse_tile_x = mouse_pos[0] // c.TILE_SIZE
    mouse_tile_y = mouse_pos[1] // c.TILE_SIZE
    for turret in turret_group:
        if (mouse_tile_x, mouse_tile_y) == (turret.tile_x, turret.tile_y):
            turret.selected = True
            return turret


def clear_selection():
    for turret in turret_group:
        turret.selected = False
    global selected_turret
    selected_turret = None


# ---------- Create world ----------
world = World(world_data, map_image)
world.process_data()
world.process_enemies()

# ---------- Create Groups ----------
shockwave_group = pg.sprite.Group()
enemy_group = pg.sprite.Group()
turret_group = pg.sprite.Group()

# Create buttons
battle_button = Button(c.SCREEN_WIDTH // 2, 500, start_battle_img, True)
cancel_button = Button(c.SCREEN_WIDTH + 150, 1, cancel_image, True)
bomb_turret_button = Button(c.SCREEN_WIDTH + 150, 100, bomb_turret_image, True)
turret_button = Button(c.SCREEN_WIDTH, 100, buy_turret_image, True)
sell_turret_button = Button(c.SCREEN_WIDTH, 450, sell_turret_image, True)
start_battle_button = Button(1200, 0, start_battle_img, True)
# Create a dictionary to hold all buy buttons
# Load your custom button graphics ----------------------------------------------------------------------------------------
turret_button_images = {}
for t_type in turret_types:
    # Adjust the path to match your actual folder!
    img = pg.image.load(f'Turrets/General/{t_type}.png').convert_alpha()
    turret_button_images[t_type] = pg.transform.scale(img, (75, 50))

upgrade_button = Button(c.SCREEN_WIDTH, 400, upgrade_turret_image, True)
begin_button = Button(c.SCREEN_WIDTH, 700, begin_image, True)
restart_button = Button(100 + 75, 125 + 75, restart_image, True)
fast_forward_button = Button(c.SCREEN_WIDTH + -150, 700, fast_forward_image, False)

# ---------- draw city tiles ----------
for row in range(c.ROWS_CITY):
    for col in range(c.COLS_CITY):
        # Calculate index to pull from building_types
        index = (row * c.COLS_CITY) + col

        # Create tile with a grid offset
        new_tile = Tile(75 + (col * c.TILE_SPACING), 0 + (row * c.TILE_SPACING))
        new_tile.captured = True

        # Assign building type (using index % len to avoid errors if list is short)
        new_tile.building = building_types[index % len(building_types)]
        all_tiles.append(new_tile)

        # Make the first 3 captured, and the rest uncaptured (red)
        if index < 3:
            new_tile.captured = True
        else:
            new_tile.captured = False
# ---------- Draw buttons ----------
# Draw all buttons from dictionary ------------------------------------------------------------------------------------------------------
for i, t_type in enumerate(turret_types):
    # Math for 2 columns:
    '''
    column = i % 3
    row = i // 3
    x_pos = c.SCREEN_WIDTH + 15 + (column * 100)
    y_pos = 100 + (row * 80)
    '''

    # --- 3 COLUMNS ---
    column = i % 3  # The remainder determines the column (0, 1, or 2)
    row = i // 3  # The floor division determines the row

    # Adjust spacing to fit 3 columns in the side panel
    # Reducing 110 to 85 so three buttons can fit side-by-side
    x_pos = c.SCREEN_WIDTH + 15 + (column * 85)
    y_pos = 100 + (row * 85)

    # Get specific button image for turret
    button_img = turret_button_images[t_type]

    # Create button
    buy_buttons[t_type] = Button(x_pos, y_pos, button_img, True)

# ---------- Game loop ----------
run = True
while run:
    clock.tick(c.FPS)

    # --- CITY STATE LOGIC ---
    if current_game_state == "CITY":
        screen.fill("black")
        for tile in all_tiles:
            color = (34, 139, 34) if tile.captured else (139, 0, 0)
            pg.draw.rect(screen, color, tile.rect)
            if tile.building in building_images:
                img = building_images[tile.building]
                screen.blit(img, img.get_rect(center=tile.rect.center))

        if not game_over:
            if selected_city_tile and not selected_city_tile.captured:
                # Display cost to attack tile
                if selected_city_tile == "shelter":
                    draw_text("Cost: 100 Coins, 4 Food", text_font, "white", c.SCREEN_WIDTH + 10, 450)
                elif selected_city_tile == "farm":
                    draw_text("Cost: 25 Coins, 1 Food", text_font, "white", c.SCREEN_WIDTH + 10, 450)
                else:
                    draw_text("Cost: 50 Coins, 2 Food", text_font, "white", c.SCREEN_WIDTH + 10, 450)

            if selected_city_tile:
                pg.draw.rect(screen, (255, 255, 255), selected_city_tile.rect, 3)
                if start_battle_button.draw(screen):
                    if world.money >= 50 and world.food >= 2:
                        if world.total_turrets_limit > 0:  # Must have at least 1 workshop
                            world.money -= 50
                            world.food -= 2
                            world.level = 1
                            current_game_state = "BATTLE"
                            level_started = False
                            game_over = False
                            world.spawned_enemies = 0
                            world.killed_enemies = 0
                            world.missed_enemies = 0
                            world.enemy_list = []
                            world.process_enemies()
                            world.health = c.HEALTH  # Reset health for the next battle
                        else:
                            print("Need a Workshop first!")
                    else:
                        print("Not enough resources!")

    # --- BATTLE STATE LOGIC ---
    elif current_game_state == "BATTLE":
        screen.fill("grey100")

        # DRAWING
        world.draw(screen)
        pg.draw.lines(screen, "grey0", False, world.waypoints)
        enemy_group.draw(screen)
        shockwave_group.draw(screen)
        for turret in turret_group:
            turret.draw(screen)

        # UPDATES
            if level_started:
                if pg.time.get_ticks() - last_enemy_spawn > (c.SPAWN_COOLDOWN / world.game_speed):
                    if world.spawned_enemies < len(world.enemy_list):
                        enemy_type = world.enemy_list[world.spawned_enemies]
                        enemy = Enemy(enemy_type, world.waypoints, enemy_images)
                        enemy_group.add(enemy)
                        world.spawned_enemies += 1
                        last_enemy_spawn = pg.time.get_ticks()
            # Reset battle groups
            enemy_group.update(world)
            turret_group.update(enemy_group, world, shockwave_group)
            shockwave_group.update()

            # Check if level completed
            if world.check_level_complete():
                world.money += c.LEVEL_COMPLETE_REWARD
                world.level += 1
                level_started = False
                world.reset_level()

                if world.level <= c.TOTAL_LEVELS:
                    world.process_enemies()
                else:
                    # --- WIN LOGIC ---
                    game_over = True
                    game_outcome = 1
                    if selected_city_tile:
                        selected_city_tile.captured = True
                    # clear groups so they don't stay on screen
                    enemy_group.empty()
                    turret_group.empty()

            # If the player has lost
            if world.health <= 0:
                game_over = True
                game_outcome = -1

            # If the player has lost
            if world.health <= 0:
                game_over = True
                game_outcome = -1

        else:  # If game_over True
            # Create a black transparent overlay
            overlay = pg.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 180))  # 180 is the "darkness" level
            screen.blit(overlay, (0, 0))
            # Draw a "WIN" or "LOSS" message so you know it ended
            if game_outcome == 1:
                draw_text("VICTORY!", large_font, "green", c.SCREEN_WIDTH // 2 - 100, c.SCREEN_HEIGHT // 2 + 30)
                draw_text("TILE CAPTURED", large_font, "white", c.SCREEN_WIDTH // 2 - 100, c.SCREEN_HEIGHT // 2 + 70)
            else:
                draw_text("DEFEAT!", large_font, "red", c.SCREEN_WIDTH // 2 - 100, c.SCREEN_HEIGHT // 2)

            if restart_button.draw(screen):
                # Reset battle-specific variables
                current_game_state = "CITY"
                selected_city_tile = None
                level_started = False
                # Clear sprites for the next time we enter a battle
                enemy_group.empty()
                turret_group.empty()
                shockwave_group.empty()

        # UI
        pg.draw.rect(screen, (30, 30, 30), (c.SCREEN_WIDTH, 0, c.SIDE_PANEL, c.SCREEN_HEIGHT))
        display_data()

        if not level_started and not game_over:
            if begin_button.draw(screen):
                level_started = True

        if cancel_button.draw(screen):
            placing_turrets = False

        # Buy Buttons Loop
        for t_type, button in buy_buttons.items():
            if button.draw(screen):
                placing_turrets = True
                active_turret_type = t_type
            # Show price for all turrets
            cost = TURRET_DATA[t_type][0]["cost"]
            draw_text(str(cost), text_font, "grey100", button.rect.centerx - 15, button.rect.bottom + 2)

        # Mouse Preview
        if placing_turrets and not game_over:
            cursor_img = cursor_images[active_turret_type]
            screen.blit(cursor_img, cursor_img.get_rect(center=pg.mouse.get_pos()))

        # Turret selection UI
        if selected_turret:
            selected_turret.selected = True
            refund = int(selected_turret.total_cost * c.REFUND_TURRET_RATE)
            draw_text(str(refund), text_font, "grey100", c.SCREEN_WIDTH + 215, 475)
            if sell_turret_button.draw(screen):
                world.money += refund
                selected_turret.kill()
                selected_turret = None

            if selected_turret and selected_turret.upgrade_level < c.TURRET_LEVELS:
                draw_text(str(c.UPGRADE_COST), text_font, "grey100", c.SCREEN_WIDTH + 215, 425)
                if upgrade_button.draw(screen):
                    if world.money >= c.UPGRADE_COST:
                        selected_turret.upgrade()
                        world.money -= c.UPGRADE_COST

    # ------------------------------ Event Handler ------------------------------
    for event in pg.event.get():
        if event.type == pg.QUIT:
            run = False

        if event.type == pg.KEYDOWN:
            if event.key == pg.K_f:  # Press 'F' to toggle speed
                world.game_speed = 3 if world.game_speed == 1 else 1

        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pg.mouse.get_pos()

            if current_game_state == "CITY":
                for tile in all_tiles:
                    if tile.rect.collidepoint(mouse_pos):
                        selected_city_tile = tile

            elif current_game_state == "BATTLE":
                # Only click in game area (left of panel)
                if mouse_pos[0] < c.SCREEN_WIDTH:
                    if placing_turrets:
                        # SUCCESSFUL PLACEMENT LOGIC
                        create_turret(mouse_pos, active_turret_type)
                    else:
                        clear_selection() # remove the range preview circle
                        selected_turret = select_turret(mouse_pos)

    pg.display.flip()

pg.quit()