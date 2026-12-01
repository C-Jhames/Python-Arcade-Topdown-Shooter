
import math
import random
import arcade
from PIL import Image   # Pillow gets installed automatically with arcade


SCROLL_SPEED = 60       # how fast the water moves UP (pixels per second)
PIXEL_SIZE = 4          # how chunky the pixels are (try 3, 4, 6, 8)
TILE_PIXELS = 64        # tile size in "art pixels" (64 x 64)
WHITECAPS = 18          # how many whitecaps per tile (more = choppier)
SWELLS = 6              # how many wavy dark swell lines per tile
ANIM_FPS = 4            # how many times per second the waves wiggle

# color palette
DEEP = (16, 56, 168)        # darkest blue
WATER = (32, 96, 216)       # main blue
LIGHT = (80, 160, 248)      # light blue (just under the foam)
FOAM = (240, 248, 255)      # white foam


def make_tile(frame, num_frames):
    """Paint one square of pixel-art water and return it as an image.

    Layers, painted in order:
      1. Plain blue water everywhere.
      2. Darker wavy "swell" lines made with sin() math. A checkerboard
         "dither" softens their edges (a classic retro-game trick).
      3. Little white whitecaps scattered around. They grow and shrink a bit
         each animation frame, so the water sparkles.

    """
    n = TILE_PIXELS
    img = Image.new("RGB", (n, n), WATER)
    px = img.load()

    def put(x, y, color):
        # y=0 is the TOP in PIL; % n makes anything off one edge wrap around
        px[x % n, y % n] = color

    # 2) Swell lines: broken, wavy streaks of darker water
    for k in range(SWELLS):
        base_y = k * n // SWELLS + (k * 5) % 7
        freq = 1 + k % 2                    # whole number -> wraps seamlessly
        for x in range(n):
            # Only draw some stretches, so the lines look broken up
            if math.sin(math.tau * 2 * x / n + k * 1.7) < -0.2:
                continue
            y = base_y + round(2 * math.sin(math.tau * freq * x / n + k))
            put(x, y, DEEP)
            put(x, y - 1, LIGHT if x % 3 else WATER)   # thin highlight on top
            if (x + y) % 2 == 0:                       # dithered soft edge
                put(x, y + 1, DEEP)

    # 3) Whitecaps: (x, y, size). Same spots every frame, so they don't jump.
    rng = random.Random(7)
    caps = [(rng.randrange(n), rng.randrange(n), rng.choice([4, 5, 6, 8]))
            for _ in range(WHITECAPS)]

    for i, (cx, cy, size) in enumerate(caps):
        # Each whitecap pulses on its own timing
        pulse = round(1.5 * math.sin(math.tau * frame / num_frames + i))
        w = max(2, size + pulse)
        half = w // 2
        for dx in range(-half, w - half):
            edge = dx in (-half, w - half - 1)
            put(cx + dx, cy, LIGHT if edge else FOAM)   # top: white foam
            put(cx + dx, cy + 1, LIGHT)                 # under it: light blue
            put(cx + dx, cy + 2, DEEP)                  # shadow below
        put(cx, cy - 1, FOAM if w >= 4 else LIGHT)      # little peak on top

   
    big = n * PIXEL_SIZE
    return img.resize((big, big), Image.NEAREST).convert("RGBA")


class OceanBackground:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.time = 0.0
        self.scroll = 0.0

        # 1) Make the animation frames (4 slightly different tiles)
        num_frames = 4
        self.textures = [
            arcade.Texture(make_tile(f, num_frames), hash=f"ocean_tile_{f}")
            for f in range(num_frames)
        ]
        self.tile_size = TILE_PIXELS * PIXEL_SIZE      # 256 screen pixels

        # 2) Cover the screen with tile sprites (one extra row for scrolling)
        cols = math.ceil(width / self.tile_size) + 1
        rows = math.ceil(height / self.tile_size) + 1
        self.tiles = arcade.SpriteList()
        for r in range(rows):
            for c in range(cols):
                tile = arcade.Sprite(self.textures[0])
                tile.left = c * self.tile_size
                tile.grid_row = r                       # remember its row
                self.tiles.append(tile)

        self._place_tiles()

    def _place_tiles(self):
        """Put every tile at its spot for the current scroll amount."""
        # Snap the scroll to whole chunky pixels, so the water moves in
        # little steps like a real retro game instead of perfectly smoothly.
        offset = int(self.scroll) % self.tile_size
        offset -= offset % PIXEL_SIZE

        for tile in self.tiles:
            # Start one tile below the screen and slide up by `offset`.
            # When offset wraps back to 0, the pattern lines up
            # exactly, so you never see a jump.
            tile.bottom = (tile.grid_row - 1) * self.tile_size + offset

    # call these every frame 

    def update(self, delta_time):
        """Move the animation forward. Call from your Window's on_update()."""
        self.time += delta_time
        self.scroll += SCROLL_SPEED * delta_time        # move UP
        self._place_tiles()

        # Flipbook animation: pick which tile frame to show right now
        frame = int(self.time * ANIM_FPS) % len(self.textures)
        texture = self.textures[frame]
        for tile in self.tiles:
            tile.texture = texture

    def draw(self):
        """Draw the ocean. Call from on_draw() BEFORE drawing anything else."""
        self.tiles.draw(pixelated=True)                 # keep pixels crisp


# ---------------- Demo: run this file directly ----------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Ocean Background Demo"


class OceanDemo(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.ocean = OceanBackground(self.width, self.height)

    def on_update(self, delta_time):
        self.ocean.update(delta_time)

    def on_draw(self):
        self.clear()
        self.ocean.draw()

    def on_key_press(self, symbol, modifiers):
        if symbol in (arcade.key.Q, arcade.key.ESCAPE):
            arcade.close_window()


if __name__ == "__main__":
    OceanDemo()
    arcade.run()