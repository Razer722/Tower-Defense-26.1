import pygame as pg
import constants as c
from pygame.math import Vector2
import math
from turret_data import TURRET_DATA
from enemy_data import ENEMY_DATA


class Shockwave(pg.sprite.Sprite):
    def __init__(self, x, y, max_radius, color=(150, 255, 255)):
        super().__init__()
        self.x = x
        self.y = y
        self.radius = 10
        self.max_radius = max_radius
        self.color = color
        self.alpha = 255
        self.expansion_speed = 5
        self.fade_speed = 255 / (max_radius / self.expansion_speed)

        # Create a surface with per-pixel alpha
        self.image = pg.Surface((max_radius * 2, max_radius * 2), pg.SRCALPHA)
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self):
        # Increase radius and decrease alpha
        self.radius += self.expansion_speed
        self.alpha -= self.fade_speed

        if self.alpha <= 0 or self.radius >= self.max_radius:
            self.kill()
        else:
            self.draw_shockwave()

    def draw_shockwave(self):
        self.image.fill((0, 0, 0, 0))  # Clear previous frame
        # Draw the circle with the current alpha
        current_color = (*self.color, int(self.alpha))
        pg.draw.circle(self.image, current_color, (self.max_radius, self.max_radius), int(self.radius), 3)


class Turret(pg.sprite.Sprite):
    def __init__(self, sprite_sheet, tile_x, tile_y, shot_fx, turret_type):
        pg.sprite.Sprite.__init__(self)
        self.turret_type = turret_type
        self.shot_fx = shot_fx

        # --- INITIALIZE MISSING ATTRIBUTES ---
        self.target = None
        self.selected = False
        self.last_shot = pg.time.get_ticks()
        # Get base cost from TURRET_DATA
        self.total_cost = TURRET_DATA[self.turret_type][0]["cost"]

        # --- Animation Logic ---
        self.animation_list = self.load_images(sprite_sheet)
        self.frame_index = 0
        self.update_time = pg.time.get_ticks()

        self.upgrade_level = 1
        self.angle = 90

        # Pull stats
        stats = TURRET_DATA[self.turret_type][self.upgrade_level - 1]
        self.range = stats.get("range")
        self.cooldown = stats.get("cooldown")

        # Position
        self.x = (tile_x + 0.5) * c.TILE_SIZE
        self.y = (tile_y + 0.5) * c.TILE_SIZE
        self.tile_x = tile_x
        self.tile_y = tile_y

        # Image setup
        self.original_image = self.animation_list[self.frame_index]
        self.image = pg.transform.rotate(self.original_image, self.angle)
        self.rect = self.image.get_rect()
        self.rect.center = (self.x, self.y)

        # Railgun variables
        self.beam_end_pos = (self.x, self.y)
        self.draw_beam_timer = 0

        # --- CREATE RANGE CIRCLE ---
        self.recreate_range_circle()

    def recreate_range_circle(self):
        """Helper to create or update the range circle"""
        self.range_image = pg.Surface((self.range * 2, self.range * 2))
        self.range_image.fill((0, 0, 0))
        self.range_image.set_colorkey((0, 0, 0))
        pg.draw.circle(self.range_image, "grey100", (self.range, self.range), self.range)
        self.range_image.set_alpha(100)
        self.range_rect = self.range_image.get_rect()
        self.range_rect.center = self.rect.center

    def load_images(self, sprite_sheet):
        # Detect frame size (assuming they are squares, use the height)
        size = sprite_sheet.get_height()
        # See how many frames are in the sheet
        num_frames = sprite_sheet.get_width() // size

        temp_list = []
        for x in range(num_frames):
            # Cut out one frame
            temp_img = sprite_sheet.subsurface(x * size, 0, size, size)
            # SCALE IT HERE (to match your tile size or 25x25)
            temp_img = pg.transform.scale(temp_img, (25, 25))
            temp_list.append(temp_img)
        return temp_list

    def update_animation(self):
        # Only animate if we aren't on frame 0 (idle)
        if self.frame_index > 0:
            if pg.time.get_ticks() - self.update_time > c.ANIMATION_DELAY:
                self.update_time = pg.time.get_ticks()
                self.frame_index += 1
                if self.frame_index >= len(self.animation_list):
                    self.frame_index = 0  # Reset to idle

    def update(self, enemy_group, world, shockwave_group):
        if self.target:
            # Update angle to follow the moving target
            x_dist = self.target.pos[0] - self.x
            y_dist = self.target.pos[1] - self.y
            self.angle = math.degrees(math.atan2(-y_dist, x_dist))

            self.play_animation()
        else:
            if pg.time.get_ticks() - self.last_shot > (self.cooldown / world.game_speed):
                self.pick_target(enemy_group, shockwave_group)

    def get_damage(self):
        # Pulled from Turret_data using the turret type and level
        return TURRET_DATA[self.turret_type][self.upgrade_level - 1]["damage"]


    def pick_target(self, enemy_group, shockwave_group):
        # Check distance to each enemy to see if it is in range
        targets_in_range = []

        # Find the primary target (the one furthest along the path)
        primary_target = None
        for enemy in enemy_group:
            if enemy.health > 0:
                x_dist = enemy.pos[0] - self.x
                y_dist = enemy.pos[1] - self.y
                dist = math.sqrt(x_dist ** 2 + y_dist ** 2)
                if dist < self.range:
                    primary_target = enemy
                    break  # Just take the first one for the direction

        if primary_target:
            # Aim the turret
            self.target = primary_target
            self.angle = math.degrees(math.atan2(-(primary_target.pos[1] - self.y), primary_target.pos[0] - self.x))

            # Check Cooldown
            if pg.time.get_ticks() - self.last_shot > self.cooldown:
                self.last_shot = pg.time.get_ticks()

                if self.turret_type == "shockwave":
                    # --- PIERCING LINE LOGIC ---
                    # Create a vector pointing from turret to target
                    direction = Vector2(primary_target.pos[0] - self.x, primary_target.pos[1] - self.y)

                    # Stretch that vector to the turret's full range
                    if direction.length() > 0:
                        direction.scale_to_length(self.range)

                    # Calculate where the beam ends
                    beam_start = (self.x, self.y)
                    beam_end = (self.x + direction.x, self.y + direction.y)

                    self.beam_end_pos = beam_end  # Save for the draw() method
                    self.draw_beam_timer = 10

                    # Damage ONLY enemies touching the line
                    for enemy in enemy_group:
                        if enemy.health > 0:
                            # clipline checks if the line segment intersects the enemy's rectangle
                            if enemy.rect.clipline(beam_start, beam_end):
                                enemy.health -= 40
                else:
                    # Normal single-target damage for other turrets
                    primary_target.health -= self.get_damage()

        for enemy in enemy_group:
            if enemy.health > 0:
                x_dist = enemy.pos[0] - self.x
                y_dist = enemy.pos[1] - self.y
                dist = math.sqrt(x_dist ** 2 + y_dist ** 2)

                if dist < self.range:
                    targets_in_range.append(enemy)


        if targets_in_range:
            # Sort by how far they are along the path (optional, but better targeting)
            targets_in_range.sort(key=lambda x: x.target_waypoint, reverse=True)
            primary_target = targets_in_range[0]
            self.target = primary_target
            self.angle = math.degrees(math.atan2(-(primary_target.pos[1] - self.y), primary_target.pos[0] - self.x))

            # --- Apply Special Abilities ---
            if self.turret_type == "ice":
                # Slow effect: only hits the primary target (or all in range for AOE slow)
                primary_target.speed = ENEMY_DATA["weak"]["speed"] * 0.5  # Example half speed
                primary_target.health -= self.get_damage()

            elif self.turret_type == "flamethrower" or "tesla":
                # Splash damage: hits everyone currently in range
                for enemy in targets_in_range:
                    enemy.health -= self.get_damage()

            elif self.turret_type == "shockwave":
                # Piercing: hits everyone in a line (simplified here as everyone in range)
                for enemy in targets_in_range:
                    enemy.health -= self.get_damage()

                new_shockwave = Shockwave(self.x, self.y, self.range)
                shockwave_group.add(new_shockwave)

            else:
                # Standard single target (basic, sniper, etc.)
                primary_target.health -= self.get_damage()

    def play_animation(self):
        # Update image
        self.original_image = self.animation_list[self.frame_index]
        # Check if enough time has passed since the last update
        if pg.time.get_ticks() - self.update_time > c.ANIMATION_DELAY:
            self.update_time = pg.time.get_ticks()
            self.frame_index += 1
            # Check if animation finished
            if self.frame_index >= len(self.animation_list):
                self.frame_index = 0
                # record completed time and clear target so cooldown can begin
                self.last_shot = pg.time.get_ticks()
                self.target = None

    def upgrade(self):
        if self.upgrade_level < len(TURRET_DATA[self.turret_type]):
            self.upgrade_level += 1
            stats = TURRET_DATA[self.turret_type][self.upgrade_level - 1]
            self.range = stats.get("range")
            self.cooldown = stats.get("cooldown")

            # Use animation_list instead of sprite_sheets
            self.original_image = self.animation_list[0]
            self.total_cost += c.UPGRADE_COST

            # Refresh the range circle size
            self.create_range_image()

    def draw(self, surface):
        # Rotate the original image based on the current angle
        self.image = pg.transform.rotate(self.original_image, self.angle - 90)
        self.rect = self.image.get_rect()
        self.rect.center = (self.x, self.y)

        rotated_image = pg.transform.rotate(self.image, self.angle)
        self.rect = rotated_image.get_rect(center=(self.x, self.y))

        surface.blit(self.image, self.rect)

        if self.selected:
            surface.blit(self.range_image, self.range_rect)

            self.image = pg.transform.rotate(self.original_image, self.angle - 90)
            self.rect = self.image.get_rect(center=(self.x, self.y))
            surface.blit(self.image, self.rect)


            if self.selected:
                surface.blit(self.range_image, self.range_rect)

    def create_range_image(self):
        self.range_image = pg.Surface((self.range * 2, self.range * 2))
        self.range_image.fill((0, 0, 0))
        self.range_image.set_colorkey((0, 0, 0))
        pg.draw.circle(self.range_image, "grey100", (self.range, self.range), self.range)
        self.range_image.set_alpha(100)
        self.range_rect = self.range_image.get_rect()
        self.range_rect.center = (self.x, self.y)
