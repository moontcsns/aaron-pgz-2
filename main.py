import pgzrun
import random
import math

WIDTH = 1280
HEIGHT = 720
TITLE = "Kingdom RPG - FIXED"

# =========================
# GAME STATE
# =========================
state = "menu"

# =========================
# PLAYER (NO IMAGES)
# =========================
player = {
    "x": 640,
    "y": 360,
    "w": 40,
    "h": 40,
    "hp": 100,
    "max_hp": 100,
    "level": 1,
    "xp": 0,
    "xp_need": 50,
    "coins": 0,
    "speed": 4,
    "damage": 10
}

# =========================
# ENEMIES
# =========================
enemies = []

def spawn_enemy():
    enemies.append({
        "x": random.randint(100, 1180),
        "y": random.randint(100, 620),
        "hp": 30,
        "speed": 1.8
    })

for _ in range(8):
    spawn_enemy()

# =========================
# ATTACK SYSTEM
# =========================
attack_timer = 0
attack_cooldown = 20
attack_active = False
attack_range = 70

# =========================
# PLAYER RECT
# =========================
def player_rect():
    return Rect(
        player["x"] - player["w"]/2,
        player["y"] - player["h"]/2,
        player["w"],
        player["h"]
    )

# =========================
# LEVEL UP
# =========================
def level_up():
    player["level"] += 1
    player["max_hp"] += 20
    player["hp"] = player["max_hp"]
    player["xp_need"] = int(player["xp_need"] * 1.4)
    player["damage"] += 3

# =========================
# INPUT
# =========================
def on_key_down(key):
    global state, attack_timer, attack_active

    if key == keys.RETURN:
        state = "play"

    if key == keys.ESCAPE:
        state = "menu"

    if key == keys.SPACE and state == "play":
        if attack_timer <= 0:
            attack_timer = attack_cooldown
            attack_active = True

    # ✅ FIXED SHOP KEY (NO SHIFT BUG)
    if key == keys.TAB and state == "play":
        if player["coins"] >= 10:
            player["coins"] -= 10
            player["max_hp"] += 10
            player["hp"] = player["max_hp"]

# =========================
# MOVEMENT
# =========================
def move_player():
    if keyboard.w:
        player["y"] -= player["speed"]
    if keyboard.s:
        player["y"] += player["speed"]
    if keyboard.a:
        player["x"] -= player["speed"]
    if keyboard.d:
        player["x"] += player["speed"]

# =========================
# ATTACK
# =========================
def update_attack():
    global attack_timer, attack_active

    if attack_timer > 0:
        attack_timer -= 1
    else:
        attack_active = False

def hit_enemy(e):
    dx = abs(player["x"] - e["x"])
    dy = abs(player["y"] - e["y"])
    return dx < attack_range and dy < attack_range

# =========================
# ENEMY AI
# =========================
def update_enemies():
    for e in enemies[:]:
        dx = player["x"] - e["x"]
        dy = player["y"] - e["y"]
        dist = max(1, math.sqrt(dx*dx + dy*dy))

        e["x"] += (dx / dist) * e["speed"]
        e["y"] += (dy / dist) * e["speed"]

        # damage player
        if player_rect().collidepoint(e["x"], e["y"]):
            player["hp"] -= 0.4

        # attack
        if attack_active and hit_enemy(e):
            e["hp"] -= player["damage"]

        # death
        if e["hp"] <= 0:
            enemies.remove(e)

            player["coins"] += random.randint(1, 5)
            player["xp"] += 10

            spawn_enemy()

            if player["xp"] >= player["xp_need"]:
                player["xp"] -= player["xp_need"]
                level_up()

# =========================
# UPDATE LOOP
# =========================
def update():
    global state

    if state != "play":
        return

    move_player()
    update_enemies()
    update_attack()

    if player["hp"] <= 0:
        state = "gameover"

# =========================
# DRAW WORLD
# =========================
def draw_world():
    screen.fill((25, 25, 35))

    for x in range(0, WIDTH, 80):
        screen.draw.line((x, 0), (x, HEIGHT), (50, 50, 60))
    for y in range(0, HEIGHT, 80):
        screen.draw.line((0, y), (WIDTH, y), (50, 50, 60))

# =========================
# DRAW PLAYER
# =========================
def draw_player():
    screen.draw.filled_rect(
        Rect(
            player["x"] - player["w"]/2,
            player["y"] - player["h"]/2,
            player["w"],
            player["h"]
        ),
        (0, 200, 255)
    )

# =========================
# DRAW ENEMIES
# =========================
def draw_enemies():
    for e in enemies:
        screen.draw.filled_circle((e["x"], e["y"]), 18, (255, 80, 80))

# =========================
# ATTACK EFFECT
# =========================
def draw_attack():
    if attack_active:
        screen.draw.circle((player["x"], player["y"]), attack_range, (255, 255, 255))

# =========================
# UI
# =========================
def draw_ui():
    screen.draw.text(f"HP: {int(player['hp'])}", (20, 20), color="white", fontsize=40)
    screen.draw.text(f"Coins: {player['coins']}", (20, 60), color="yellow", fontsize=40)
    screen.draw.text(f"Level: {player['level']}", (20, 100), color="cyan", fontsize=40)
    screen.draw.text(f"XP: {player['xp']}/{player['xp_need']}", (20, 140), color="lightblue", fontsize=30)

    screen.draw.text("WASD move | SPACE attack | TAB shop", (20, 680), color="gray", fontsize=25)

# =========================
# DRAW MAIN
# =========================
def draw():
    if state == "menu":
        screen.fill("black")
        screen.draw.text("KINGDOM RPG", center=(640, 250), fontsize=80, color="white")
        screen.draw.text("Press ENTER", center=(640, 350), fontsize=50, color="gray")
        return

    if state == "gameover":
        screen.fill("black")
        screen.draw.text("GAME OVER", center=(640, 300), fontsize=100, color="red")
        return

    draw_world()
    draw_enemies()
    draw_player()
    draw_attack()
    draw_ui()

pgzrun.go()