# ----------------------------
# CONFIGURAÇÃO
# ----------------------------
WIDTH = 800
HEIGHT = 450
TILE_SIZE = 16

MOVE_SPEED = 3
GRAVITY = 0.4
JUMP_FORCE = 8

# ----------------------------
# MENU
# ----------------------------
menu_active = True
game_active = False
music_on = True
sounds_on = True

# Botões do menu
start_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 - 50), (200, 50))
exit_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 20), (200, 50))
music_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 100), (200, 50))
sounds_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 170), (200, 50))

# Música inicial do menu
if music_on:
    music.play("menu")
    music.set_volume(0.5)

# ----------------------------
# MAPA
# ----------------------------
level_map = [
    "00000000000000000000000000000000",
    "00000000000000000000000000000000",
    "00000000000000000000000000000000",
    "00000000000000000000000000000000",
    "00000000000000000000000000000000",
    "00000000000011110000000000000000",
    "00000000000000110000000000000000",
    "11111100000000001111000000000000",
    "00000000000000000000000000000000",
    "00000001111000000000000111000000",
    "00000000000000111100000000000011",
    "00000000000000000000000000000111",
    "11111111111111111111111111111111",
]

# Tiles e sólidos
tile_images = {"1": "ground"}
solid_tiles = []
for y, row in enumerate(level_map):
    for x, tile in enumerate(row):
        if tile == "1":
            solid_tiles.append(Rect((x * TILE_SIZE, y * TILE_SIZE), (TILE_SIZE, TILE_SIZE)))

# ----------------------------
# BASE CHARACTER
# ----------------------------
class Character:
    def __init__(self, x, y, animations, start_state):
        self.actor = Actor(animations[start_state][0], (x, y))
        self.animations = animations
        self.state = start_state
        self.frame = 0
        self.frame_timer = 0
        self.frame_delay = 8
        self.vx = 0
        self.velocity_y = 0
        self.on_ground = False
        self.direction = "right"

    def apply_gravity(self):
        self.velocity_y += GRAVITY
        self.actor.y += self.velocity_y

    def check_vertical_collision(self, tiles):
        for tile in tiles:
            if self.actor.colliderect(tile):
                if self.velocity_y > 0:
                    self.actor.bottom = tile.top
                    self.velocity_y = 0
                    self.on_ground = True
                elif self.velocity_y < 0:
                    self.actor.top = tile.bottom
                    self.velocity_y = 0

    def animate(self):
        frames = self.animations[self.state]
        self.frame_timer += 1
        if self.frame_timer >= self.frame_delay:
            self.frame_timer = 0
            self.frame = (self.frame + 1) % len(frames)
            self.actor.image = frames[self.frame]

# ----------------------------
# PLAYER
# ----------------------------
class Player(Character):
    def __init__(self, x, y, animations):
        super().__init__(x, y, animations, "idle_right")
        self.spawn_x = x
        self.spawn_y = y

    def move_horizontal(self, tiles):
        self.actor.x += self.vx
        for tile in tiles:
            if self.actor.colliderect(tile):
                if self.vx > 0:
                    self.actor.right = tile.left
                elif self.vx < 0:
                    self.actor.left = tile.right

    def update(self):
        moving = False
        self.vx = 0
        if keyboard.left:
            self.vx = -MOVE_SPEED
            self.direction = "left"
            moving = True
        elif keyboard.right:
            self.vx = MOVE_SPEED
            self.direction = "right"
            moving = True
        self.move_horizontal(solid_tiles)

        if keyboard.space and self.on_ground:
            self.velocity_y = -JUMP_FORCE
            self.on_ground = False
            if sounds_on:
                sounds.jump.play()

        self.on_ground = False
        self.apply_gravity()
        self.check_vertical_collision(solid_tiles)

        if not self.on_ground:
            self.state = f"jump_{self.direction}"
        elif moving:
            self.state = f"walk_{self.direction}"
        else:
            self.state = f"idle_{self.direction}"

        self.animate()

        # Caiu no precipício
        if self.actor.y > HEIGHT:
            if sounds_on:
                sounds.hurt.play()
            self.respawn()

    def respawn(self):
        self.actor.x = self.spawn_x
        self.actor.y = self.spawn_y
        self.vx = 0
        self.velocity_y = 0
        self.direction = "right"
        self.state = "idle_right"

# ----------------------------
# ENEMY
# ----------------------------
class Enemy(Character):
    def __init__(self, x, y, animations, speed=1.5):
        super().__init__(x, y, animations, "walk_right")
        self.vx = speed
        self.direction = "right"

    def move_horizontal(self, tiles):
        self.actor.x += self.vx
        collided = False
        for tile in tiles:
            if self.actor.colliderect(tile):
                collided = True
                if self.vx > 0:
                    self.actor.right = tile.left
                elif self.vx < 0:
                    self.actor.left = tile.right
        return collided

    def update(self):
        # Detecta chão à frente
        front_x = self.actor.x + (TILE_SIZE if self.direction == "right" else -TILE_SIZE)
        front_y = self.actor.y + 1
        on_ground_ahead = False
        for tile in solid_tiles:
            if tile.collidepoint(front_x, front_y + TILE_SIZE):
                on_ground_ahead = True
                break

        collided = self.move_horizontal(solid_tiles)
        if collided or not on_ground_ahead:
            self.vx *= -1
            self.direction = "left" if self.direction == "right" else "right"

        self.on_ground = False
        self.apply_gravity()
        self.check_vertical_collision(solid_tiles)

        self.state = f"walk_{self.direction}"
        self.animate()

# ----------------------------
# FLAG
# ----------------------------
class Flag:
    def __init__(self, x, y, animations):
        self.actor = Actor(animations[0], (x, y))
        self.animations = animations
        self.frame = 0
        self.frame_timer = 0
        self.frame_delay = 8
        self.reached = False
        self.actor.bottom = y

    def animate(self):
        if not self.reached:
            self.frame_timer += 1
            if self.frame_timer >= self.frame_delay:
                self.frame_timer = 0
                self.frame = (self.frame + 1) % len(self.animations)
                self.actor.image = self.animations[self.frame]

    def check_reach(self, player):
        if self.actor.colliderect(player.actor):
            self.reached = True
            return True
        return False

# ----------------------------
# ANIMAÇÕES
# ----------------------------
player_animations = {
    "idle_right": ["player_idle_1","player_idle_2","player_idle_3","player_idle_4"],
    "idle_left": ["player_idle_left_1","player_idle_left_2","player_idle_left_3","player_idle_left_4"],
    "walk_right": ["player_walk_1","player_walk_2","player_walk_3","player_walk_4","player_walk_5","player_walk_6"],
    "walk_left": ["player_walk_left_1","player_walk_left_2","player_walk_left_3","player_walk_left_4","player_walk_left_5","player_walk_left_6","player_walk_left_7","player_walk_left_8"],
    "jump_right": ["player_jump"],
    "jump_left": ["player_jump_left"]
}
enemy1_animations = {
    "walk_right":["enemy1_walk_1","enemy1_walk_2","enemy1_walk_3","enemy1_walk_4"],
    "walk_left":["enemy1_walk_left_1","enemy1_walk_left_2","enemy1_walk_left_3","enemy1_walk_left_4"]
}
enemy2_animations = {
    "walk_right":["enemy2_walk_1","enemy2_walk_2"],
    "walk_left":["enemy2_walk_left_1","enemy2_walk_left_2"]
}
flag_animations = ["flag_1","flag_2","flag_3","flag_4"]

# ----------------------------
# SPAWN
# ----------------------------
player = Player(2*TILE_SIZE,5*TILE_SIZE,player_animations)
enemies = [
    Enemy(20*TILE_SIZE,10*TILE_SIZE,enemy1_animations,1.5),
    Enemy(10*TILE_SIZE,5*TILE_SIZE,enemy1_animations,1.5),
    Enemy(15*TILE_SIZE,5*TILE_SIZE,enemy2_animations,1.0)
]
flag = Flag(18*TILE_SIZE,7*TILE_SIZE,flag_animations)

game_won = False

# ----------------------------
# LOOP PRINCIPAL
# ----------------------------
def update():
    global game_won, menu_active, game_active
    if menu_active:
        return
    if game_active and not game_won:
        player.update()
        for e in enemies:
            e.update()
        flag.animate()
        for e in enemies:
            if player.actor.colliderect(e.actor):
                if sounds_on:
                    sounds.hurt.play()
                player.respawn()
        if flag.check_reach(player):
            game_won = True
            if sounds_on:
                sounds.win.play()

def draw():
    screen.clear()
    if menu_active:
        screen.fill("black")
        screen.draw.text("MY PLATFORMER GAME", center=(WIDTH//2,HEIGHT//2-120), fontsize=64, color="white")
        # Start
        screen.draw.filled_rect(start_button,"green")
        screen.draw.text("START GAME",center=start_button.center,fontsize=36,color="white")
        # Exit
        screen.draw.filled_rect(exit_button,"red")
        screen.draw.text("EXIT GAME",center=exit_button.center,fontsize=36,color="white")
        # Music toggle
        screen.draw.filled_rect(music_button,"blue" if music_on else "grey")
        screen.draw.text("MUSIC "+("ON" if music_on else "OFF"),center=music_button.center,fontsize=30,color="white")
        # Sounds toggle
        screen.draw.filled_rect(sounds_button,"orange" if sounds_on else "grey")
        screen.draw.text("SOUNDS "+("ON" if sounds_on else "OFF"),center=sounds_button.center,fontsize=30,color="white")
    elif game_active:
        screen.fill("skyblue")
        for y,row in enumerate(level_map):
            for x,tile in enumerate(row):
                if tile!="0" and tile in tile_images:
                    px = x*TILE_SIZE
                    py = y*TILE_SIZE
                    screen.blit(tile_images[tile],(px,py))
        player.actor.draw()
        for e in enemies:
            e.actor.draw()
        flag.actor.draw()
        if game_won:
            screen.draw.text("WIN!", center=(WIDTH//2, HEIGHT//2 + 10), fontsize=64, color="yellow")

# ----------------------------
# CLIQUE
# ----------------------------
def on_mouse_down(pos):
    global menu_active, game_active, music_on, sounds_on

    if menu_active:
        if start_button.collidepoint(pos):
            menu_active = False
            game_active = True
            if music_on:
                music.stop()
                music.play("game")
                music.set_volume(0.5)
            if sounds_on:
                sounds.start.play()
        elif exit_button.collidepoint(pos):
            exit()
        elif music_button.collidepoint(pos):
            music_on = not music_on
            if music_on:
                music.play("menu")
                music.set_volume(0.5)
            else:
                music.stop()
        elif sounds_button.collidepoint(pos):
            sounds_on = not sounds_on
