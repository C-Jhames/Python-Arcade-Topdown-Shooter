"""CS 122 Arcade demo: spawn, move, and fire enemy planes."""

import random

import arcade

from Planes.plane import Plane

from Ocean_Background import OceanBackground

WIDTH = 640
HEIGHT = 720
SPAWN_INTERVAL = 1.4
ASSETS = ":resources:images/space_shooter/"

class EnemyPlane(Plane):
    """TAn enemy that flies down and fires automatically."""

    def __init__(self, x, y):
        super().__init__(ASSETS + "playerShip1_orange.png", x, y, speed=150)
        self.scale = 0.55
        self.angle = 180

        #pick a landing point within 160 pixels of the spawn position.
        target_x = x + random.randint(-160, 160)
        target_x = max(40, min(WIDTH - 40, target_x))

        # FLy downward while drifting toward that point.
        self.set_direction((target_x - x) / y, -1)

        self.shot_cooldown = 0.75

    def update(self, delta_time):
        # Let the parent class move the enemy, tehn count down to its next shot.
        super().update(delta_time)
        self.shot_cooldown -= delta_time

    def shoot(self):
        bullet = arcade.SpriteSolidColor(5, 16, color=(255, 204, 88))
        bullet.center_x = self.center_x
        bullet.top = self.bottom
        self.shot_cooldown = 1.15
        return bullet

class HeroPlane(Plane):
    def __init__(self, x, y):   
        super().__init__(ASSETS + "playerShip1_blue.png", x, y, speed = 300)
        self.scale = 0.55


class EnemyDemo(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, HEIGHT, "CS 122 | Enemy Plane Demo")
        self.background_color = (14, 24, 41)
        self.ocean = OceanBackground(WIDTH, HEIGHT)
        self.enemies = arcade.SpriteList()
        self.enemy_bullets = arcade.SpriteList()
        self.player_bullets = arcade.SpriteList()
        
        #Start the blue hero near the bottom center.
        self.hero = HeroPlane(WIDTH / 2, 65)
        self.hero_sprites = arcade.SpriteList()
        self.hero_sprites.append(self.hero)
        self.held_keys = set()

        #add game over
        self.game_over = False

        self.time_until_spawn = SPAWN_INTERVAL
        self.spawn_enemy()

    def spawn_enemy(self):
        x = random.randint(40, WIDTH - 40)
        self.enemies.append(EnemyPlane(x, HEIGHT + 35))

    def on_draw(self):
        self.clear()
        self.ocean.draw()

        #When the round ends, draw only the message on a blank screen.
        if self.game_over:
            arcade.draw_text(
                "GAME OVER", WIDTH / 2 + 3, HEIGHT / 2 - 3,
                (6, 12, 18), 56, bold = True,
                anchor_x = "center", anchor_y = "center",
            )
            arcade.draw_text(
                "GAME OVER", WIDTH / 2, HEIGHT / 2,
                (255, 80, 80), 56, bold=True,
                anchor_x="center", anchor_y="center",
            )
            arcade.draw_text(
                "Esc to exit", WIDTH / 2, HEIGHT / 2 - 58,
                (220, 232, 240), 15,
                anchor_x="center", anchor_y="center",
            )
            return
        
        self.enemies.draw()
        self.hero_sprites.draw()
        self.enemy_bullets.draw()
        #Draw any blue test bullets currently on the screen
        self.player_bullets.draw()

    def on_update(self, delta_time):
        #Freeze the game once the rounf ends.
        if self.game_over:
            return
        #scroll the ocean and animate the waves each frame
        self.ocean.update(delta_time)

        # Turn the held arrow keys into a movement direction.
        keys = self.held_keys
        dx = int(arcade.key.RIGHT in keys) - int(arcade.key.LEFT in keys)
        dy = int(arcade.key.UP in keys) - int(arcade.key.DOWN in keys)
        self.hero.set_direction(dx, dy)
        self.hero.update(delta_time)

        # Keep the blue plane fully inside the window.
        half_width = self.hero.width / 2
        half_height = self.hero.height / 2
        self.hero.center_x = max(half_width, min(WIDTH - half_width, self.hero.center_x))
        self.hero.center_y = max(half_height, min(HEIGHT - half_height, self.hero.center_y))
        
        self.time_until_spawn -= delta_time
        if self.time_until_spawn <= 0:
            self.spawn_enemy()
            self.time_until_spawn += SPAWN_INTERVAL

        self.enemies.update(delta_time)

        for enemy in list(self.enemies):
            if enemy.top < 0:
                enemy.remove_from_sprite_lists()
            elif enemy.top <= HEIGHT and enemy.shot_cooldown <= 0:
                self.enemy_bullets.append(enemy.shoot())

        for bullet in list(self.enemy_bullets):
            bullet.center_y -= 275 * delta_time

            #Check whether a yellow bullet hit the blue hero.
            if arcade. check_for_collision(bullet, self.hero):
                self.hero.take_damage()
                bullet.remove_from_sprite_lists()
                self.game_over = self.hero.is_destroyed()
                if self.game_over:
                    return
            elif bullet.top < 0:
                bullet.remove_from_sprite_lists()

        for bullet in list(self.player_bullets):
            #Move the blue bullet upward each frame.
            bullet.center_y += 400 * delta_time

            # Remove both bullets when a blue shot hits a yellow shot.
            bullet_hits = arcade.check_for_collision_with_list(
                bullet, self.enemy_bullets
            )
            if bullet_hits:
                bullet_hits[0].remove_from_sprite_lists()
                bullet.remove_from_sprite_lists()
                continue

            #If the bullet touches an enemy, damage it and remove the bullet.
            hits = arcade.check_for_collision_with_list(bullet, self.enemies)
            if hits:
                hits[0].take_damage()
                bullet.remove_from_sprite_lists()
            elif bullet.bottom > HEIGHT:
                bullet.remove_from_sprite_lists()

    def on_key_press(self, symbol, modifiers):
        self.held_keys.add(symbol)
        if symbol == arcade.key.ESCAPE:
            self.close()
        elif symbol == arcade.key.SPACE:
            # Create a blue test bullet at the bottom center of the window.
            bullet = arcade.SpriteSolidColor(5, 16, color=(80, 200, 225))
            # Start the shot at the blue hero's nose.
            bullet.center_x = self.hero.center_x
            bullet.bottom = self.hero.top
            self.player_bullets.append(bullet)

    def on_key_release(self, symbol, modifiers):
        self.held_keys.discard(symbol)

if __name__ == "__main__":
    window = EnemyDemo()
    arcade.run()
