import sys
import time
import random

"""
CONSTANTS
"""
IA_WALK_LEFT = 0
IA_WALK_RIGHT = 1

TILE_SIZE = 64
TILES_WIDE = 20
TILES_HIGH = 10
WIDTH = TILE_SIZE * TILES_WIDE
HEIGHT = TILE_SIZE * TILES_HIGH
TITLE = "Zombie Hero"
# --- Tile Map Data ---
MAP_SHEET = [
    [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
    [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
    [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
    [-1, -1, -1, -1, -1, -1, -1, -1, -1,  0,  1,  1,  1,  1,  1,  1,  1,  2, -1, -1],
    [-1, -1, -1, -1, -1, -1, -1,  3, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
    [-1,  0,  1,  1,  1,  2, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1,  0,  1,  2],
    [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
    [-1, -1, -1, -1, -1, -1, -1,  0,  1,  1,  1,  2, -1, -1,  4,  5,  5,  5,  5,  6],
    [-1, -1, -1, -1, -1,  3, -1, -1, -1, -1, -1, -1,  7, -1,  9,  8,  9,  9,  8,  9],
    [ 4,  5,  5,  6, -1, -1, -1, -1, -1, -1, -1, -1,  9, -1,  9,  9,  9,  9,  9,  9]
]

sound = True
score = 0
status_end_game = -1

def play_sound(obj):
    global sound
    if sound:
        obj.play()

class Char(Actor):
    GRAVITY = 0.5
    JUMP_HEIGHT = -12  # Negative value moves actor up
    WALK_SOUND_LIST = [
        sounds.walk_000,
        sounds.walk_001,
    ]

    def __init__(self, img_identifier, left_direction=False, **kwargs):
        super().__init__(f"{img_identifier}_idle_0", **kwargs)
        self.img_identifier = img_identifier
        self.walk_frame = 0
        self.walk_sound = 0
        self.idle_frame = 0
        self.velocity_y = 0
        self.left_direction = left_direction
        self.is_jumping = False
        self.sound_on = True
        self.alive = True

    @property
    def complement(self):
        """
        String Complement based on character direction
        :return:
        """
        return "" if not self.left_direction else "_left"

    def idle(self):
        """
        Perform animation of idle
        """
        time.sleep(0.03)
        self.idle_frame += 1
        self.idle_frame = (self.idle_frame % 3)
        self.image = f"{self.img_identifier}_idle{self.complement}_{self.idle_frame}"

    def start_jump(self):
        """
        Perform animation of start of jump
        """
        self.is_jumping = True
        self.velocity_y = self.JUMP_HEIGHT
        self.y += self.velocity_y
        play_sound(sounds.jump)

    def jumping(self):
        """
        Keeps jumping animation and its events
        """
        self.velocity_y += self.GRAVITY
        self.y += self.velocity_y
        # Falling out
        if self.y > (HEIGHT + (self.height / 2)):
            self.alive = False
        self.image = f"{self.img_identifier}_jump{self.complement}"

    def attack(self, enemies: list):
        """
        Perform animation and events of attack
        :param enemies: List of enemies may be attacked
        """
        for i in range(3):
            time.sleep(0.03)
            self.image = f"{self.img_identifier}_attack{self.complement}{i}"

        _enemies = [
            enemy for enemy in enemies
            if enemy.alive and abs(enemy.x - self.x) < 100 and abs(enemy.y - self.y) < 12
               and (self.x < enemy.x and not self.left_direction
                    or self.x >= enemy.x and self.left_direction)
        ]
        if len(_enemies) > 0:
            for enemy in _enemies:
                enemy.hit()

        return _enemies

    def hit(self):
        """
        Perform animation of character receiving a hit
        """
        self.alive = False
        #time.sleep(0.1)
        self.image = f"{self.img_identifier}_hit{self.complement}"

    def end_jump(self):
        """
        Perform animation of end of jump
        """
        if self.is_jumping:
            self.is_jumping = False
            self.velocity_y = 0
            play_sound(sounds.felt)

    def play_walk(self):
        """
        Play walk sound
        """
        play_sound(self.WALK_SOUND_LIST[self.walk_sound])
        self.walk_sound += 1
        self.walk_sound = (self.walk_sound % len(self.WALK_SOUND_LIST))

    def animate_walk(self):
        """
        Make animation to character walks
        """
        increment = -1 if self.left_direction else 1
        self.x += (5 * increment)
        self.image = f"{self.img_identifier}_walk{self.complement}{self.walk_frame}"
        self.play_walk()
        self.walk_frame += increment
        self.walk_frame = (self.walk_frame % 7)

    def walk_right(self):
        """
        Perform animation to character walks to right
        """
        self.left_direction = False
        if not self.is_jumping:
            self.animate_walk()

    def walk_left(self):
        """
        Perform animation to character walks to left
        """
        self.left_direction = True
        if not self.is_jumping:
            self.animate_walk()

    def crouch(self):
        self.image = f"{self.img_identifier}_duck{self.complement}"

# Creating Menu elements
IN_GAME = False
toggle_sound_button = Actor("sound_on_btn", (WIDTH - 120, 50))
exit_button = Actor("exit_btn", (WIDTH - 50, 50))
start_button = Actor("start_btn", (WIDTH/2, HEIGHT/2))

# Creating main player
player = Char("character_zombie")
player.x = 50
player.y = HEIGHT - (2 * TILE_SIZE)
music.play("epic_heroic_adventure_music")


def creating_enemies():
    """
    Creating enemies
    :return: Enemies List
    """
    different_enemies = ["character_female_adventurer", "character_robot"]
    enemies = [
        Char(different_enemies[random.randint(0, len(different_enemies) - 1)], left_direction=True)
        for i in range(3)
    ]
    for enemy in enemies:
        placed = False
        while not placed:
            col = random.randint(0, TILES_WIDE - 1)
            row = random.randint(0, TILES_HIGH - 1)
            tile_type = MAP_SHEET[row][col]
            x = col * TILE_SIZE
            # Test if it will place at large place and far at the hero
            if 0 <= tile_type <= 2 or 4 <= tile_type <= 6 and abs(x - player.x) > 120:
                enemy.x = x
                enemy.y = (row * TILE_SIZE) - TILE_SIZE
                placed = True
    return enemies

enemies = creating_enemies()


def draw_gamescreen():
    """
    Draw the game screen
    """
    screen.fill("skyblue")
    player.draw()
    screen.draw.text(f"Score: {score}", (10, 10), color="white")
    draw_scenario()
    for enemy in enemies:
        enemy.draw()
    player.draw()


def draw_scenario():
    """
    Draw Tiles Scenario
    """
    for row in range(TILES_HIGH):
        for col in range(TILES_WIDE):
            tile_type = MAP_SHEET[row][col]
            x = col * TILE_SIZE
            y = row * TILE_SIZE
            # Draw the appropriate image based on the tile type
            if tile_type >= 0:
                screen.blit(f'tile_green_0{tile_type}', (x, y))


def draw_menu():
    """
    Draw the menu screen
    """
    player.alive = True
    screen.fill((128, 0, 0))
    screen.draw.text("Zombie Hero", ((WIDTH / 2) - 140, 100), fontsize=60, color="white")
    if status_end_game == 0:
        screen.draw.text("YOU LOSE!", ((WIDTH / 2) - 120, HEIGHT/3), fontsize=60, color="black")
    elif status_end_game == 1:
        screen.draw.text("YOU WIN!", ((WIDTH / 2) - 100, HEIGHT / 3), fontsize=60, color="black")
    start_button.draw()
    screen.draw.text("How to play: Move your Zombie Hero using keyboard arows and press \"space\" "
                     "to hit enemies!",
                     (200, HEIGHT - 200), fontsize=30, color="black")
    screen.draw.text("Hit all enemies to win the game. Don't fall of scenario and "
                     "take care with your enemies!",
                     (230, HEIGHT - 170), fontsize=30, color="black")
    player.x = 50
    player.y = HEIGHT - (2 * TILE_SIZE)

def draw():
    screen.clear()
    if not IN_GAME:
        draw_menu()
    else:
        draw_gamescreen()

    toggle_sound_button.draw()
    exit_button.draw()

def has_floor(char: Char):
    """
    Test it has floor where Character placed
    :param char: Character object
    :return: bool with status has floor or not
    """
    map_column = int(char.x / TILE_SIZE)
    map_row = int((char.y + TILE_SIZE) / TILE_SIZE)
    return (map_row < len(MAP_SHEET) and map_column < len(MAP_SHEET[map_row])
            and 0 <= MAP_SHEET[map_row][map_column] <= 7)

def enemy_ia(enemy):
    if not enemy.alive:
        return
    rand = random.randint(0, 5)
    if rand == IA_WALK_RIGHT:
        enemy.x += 5
        if has_floor(enemy):
            enemy.x -= 5
            enemy.walk_right()
        else:
            enemy.x -= 5
    elif rand == IA_WALK_LEFT:
        enemy.x -= 5
        if has_floor(enemy):
            enemy.x += 5
            enemy.walk_left()
        else:
            enemy.x += 5

def restart_game():
    global IN_GAME, enemies, score
    enemies = creating_enemies()
    IN_GAME = False
    score = 0

def update():
    global IN_GAME, enemies, score, status_end_game
    if IN_GAME:
        # Make actions of enemies (keeps idle or attack if near of hero)
        for enemy in enemies:
            if not enemy.alive:
                continue
            enemy.idle()
            if abs(player.x - enemy.x) < 20 and abs(player.y - enemy.y) < 12:
                enemy.left_direction = player.x <= enemy.x
                enemy.attack([player])

        # Check for floor collision
        if has_floor(player):
            player.end_jump()
            # Reset animation to idle when landing
            player.idle()
        else:
            player.is_jumping = True
            # Apply gravity
            player.jumping()
            if keyboard.right:
                player.x += 5
            elif keyboard.left:
                player.x -= 5
            else:
                rand_enemy = random.randint(0, len(enemies) - 1)
                enemy_ia(enemies[rand_enemy])

        if not player.is_jumping:
            if keyboard.space:
                _enemies = player.attack(enemies)
                score += len(_enemies)
                if score == len(enemies):
                    status_end_game = 1
                    restart_game()

            if keyboard.up:
                player.start_jump()
            elif keyboard.down:
                player.crouch()
            elif keyboard.right:
                if player.x < (WIDTH - (player.width / 2)):
                    player.walk_right()
            elif keyboard.left:
                if player.x > (player.width / 2):
                    player.walk_left()
            else:
                rand_enemy = random.randint(0, len(enemies) - 1)
                enemy_ia(enemies[rand_enemy])

        if not player.alive:
            status_end_game = 0
            restart_game()


def on_mouse_down(pos):
    """
    Handle mouse events
    :param pos: Position of mouse event
    """
    global IN_GAME, sound
    # Check if the start button was clicked in the menu mode
    if not IN_GAME and start_button.collidepoint(pos):
        IN_GAME = True  # Switch to game mode
        player.alive = True
    elif toggle_sound_button.collidepoint(pos):
        sound = not sound
        complement = "on" if sound else "off"
        toggle_sound_button.image = f"sound_{complement}_btn"
        if sound:
            music.unpause()
        else:
            music.pause()
    elif exit_button.collidepoint(pos):
        sys.exit()
