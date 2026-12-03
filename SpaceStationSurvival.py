"""CONTROLS:
  W / S        : Move forward / backward
  A / D        : Rotate left / right
  UP / DOWN    : Elevate camera (3rd-Person) / Pitch look (1st-Person)
  LEFT / RIGHT : Orbit camera around player (3rd-Person)
  Z            : Zoom IN
  O            : Zoom OUT
  Left Click   : Fire Plasma Blaster
  Right Click  : Reload Blaster
  SPACE        : Emergency Force Shield (8s invulnerability)
  V            : Toggle 1st-Person ; 3rd-Person 
  M            : Toggle Fullscreen 
  P            : Pause / Resume game
  R            : Restart game
  ENTER        : Submit security door passcode
  BACKSPACE    : Delete passcode digit
  ESC          : Cancel passcode input
"""
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
import time

WIN_W = 1280
WIN_H = 720
base_fovy = 68.0
cur_fovy = 68.0
TILE_SIZE = 60
STATION_W = 680.0
CEILING_H = 260.0
SEC1_MIN, SEC1_MAX = -1350.0, -450.0
SEC2_MIN, SEC2_MAX = -450.0,   450.0
SEC3_MIN, SEC3_MAX =  450.0,  1350.0
GATE1_Y = -450.0
GATE2_Y =  450.0
SHUTTLE_POS = (0.0, 1180.0)
CAM_WALL_MARGIN = 50.0
player_x, player_y, player_angle = 0.0, -1180.0, 0.0
player_pitch = 0.0
base_speed = 9.0
player_speed = base_speed
walk_phase = 0.0
walk_speed_factor = 0.0
slash_anim_time = 0.0
last_damage_time = 0.0
first_person = False  
cam_angle = 0.0       
cam_height = 200.0    
cam_radius = 320.0    
is_fullscreen = True  
health = 100.0
max_health = 100.0
oxygen = 100.0
max_oxygen = 100.0
level = 1
score = 0
ammo = 20
MAX_AMMO = 20
reloading = False
reload_end = 0.0
RELOAD_DURATION = 1.0
combo_count = 0
combo_last_kill = 0.0
shield_available = True
shield_active = False
shield_end = 0.0
SHIELD_DURATION = 8.0
speed_boost_active = False
speed_boost_end = 0.0
paused = False
game_over = False
game_over_reason = ""
victory = False
start_time = time.time()
survival_time = 0.0
bullets = []
enemy_bullets = []
enemies = []
power_cells = []
crew = []
repair_stations = []
powerups = []
notifications = []
consoles = []
beams = []
power_cells_collected = 0
kills_total = 0
crew_rescued_count = 0
power_restored = False
kills_target_hit = False
rescue_ready = False
bay_entered = False
bay_cleared = False
airlock_locked = True
rescue_exit_locked = True
mission_index = 1
mission_names = {
    1: "Engine Deck: Collect 4 Plasma Cores",
    2: "Engine Deck: Slay 5 Alien Invaders",
    3: "Bio-Lab: Rescue 3 Trapped Crewmates",
    4: "Launch Hangar: Defeat Sentinel Boss",
    5: "Board the Starfighter & Escape!",
}
quiz_active = False
quiz_target = None
quiz_a = 0
quiz_b = 0
quiz_op = "+"
quiz_answer = 0
quiz_input = ""
quiz_message = ""
last_door_hint_time = 0.0
reinforcement_waves_spawned = 0
MAX_REINFORCEMENT_WAVES = 2
last_reinforcement_time = 0.0
last_zone1_spawn_time = 0.0
next_powerup_spawn = 0.0
next_enemy_id = 1
last_frame_time = time.time()
BULLET_DAMAGE = 28
ENEMY_BULLET_SPEED = 8.5
PLAYER_BULLET_SPEED = 18.0
ENEMY_STATS = {
    "hound": dict(hp=18, speed=60.0, dmg=6, score=25, color=(0.85, 0.45, 0.15)),       # Alien Attack Hound
    "normal": dict(hp=30, speed=40.0, dmg=5, score=20, color=(0.15, 0.85, 0.45)),      # Alien Drone
    "brute": dict(hp=65, speed=26.0, dmg=10, score=45, color=(0.85, 0.20, 0.25)),      # Heavy Bio-Titan
    "ranged": dict(hp=26, speed=32.0, dmg=5, score=35, color=(0.75, 0.25, 0.95)),      # Psionic Shooter
    "boss": dict(hp=190, speed=22.0, dmg=12, score=300, color=(0.95, 0.35, 0.05)),     # Sentinel Overlord
}

def forward_vec(angle):
    rad = math.radians(angle)
    return -math.sin(rad), math.cos(rad)

def dist(x1, y1, x2, y2):
    return math.hypot(x1 - x2, y1 - y2)

def clamp(value, lo, hi):
    return max(lo, min(hi, value))

def toggle_fullscreen():
    global is_fullscreen
    if is_fullscreen:
        glutReshapeWindow(1280, 720)
        glutPositionWindow(50, 50)
        is_fullscreen = False
    else:
        is_fullscreen = True

def add_notification(text):
    notifications.append({"text": text, "expire": time.time() + 3.2})
    if len(notifications) > 5:
        del notifications[0]

def add_score(amount):
    global score
    score += amount
    check_level_up()

def check_level_up():
    global level, health, base_speed
    needed = level * 250
    while score >= needed:
        level += 1
        base_speed = min(base_speed * 1.05, 11.5)
        add_notification(f" LEVEL UP! Clearance Lv.{level} (Full Heal) ")
        needed = level * 250

def which_sector(y):
    if y < GATE1_Y:
        return 1
    elif y < GATE2_Y:
        return 2
    else:
        return 3

def gen_next_id():
    global next_enemy_id
    next_enemy_id += 1
    return next_enemy_id

#Every shape is drawn with this
def draw_voxel_block(x, y, z, sx, sy, sz, color, top_color = None):
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    r, g, b = color
    if top_color:
        tr, tg, tb = top_color
    else:
        tr, tg, tb = r, g, b

    glBegin(GL_QUADS)
    # Top Face 
    glColor3f(tr, tg, tb)
    glVertex3f(x - hx, y - hy, z + hz)
    glVertex3f(x + hx, y - hy, z + hz)
    glVertex3f(x + hx, y + hy, z + hz)
    glVertex3f(x - hx, y + hy, z + hz)

    # South Face 
    glColor3f(r * 0.85, g * 0.85, b * 0.85)
    glVertex3f(x - hx, y - hy, z - hz)
    glVertex3f(x + hx, y - hy, z - hz)
    glVertex3f(x + hx, y - hy, z + hz)
    glVertex3f(x - hx, y - hy, z + hz)

    # North Face 
    glColor3f(r * 0.70, g * 0.70, b * 0.70)
    glVertex3f(x - hx, y + hy, z - hz)
    glVertex3f(x - hx, y + hy, z + hz)
    glVertex3f(x + hx, y + hy, z + hz)
    glVertex3f(x + hx, y + hy, z - hz)

    # East Face 
    glColor3f(r * 0.78, g * 0.78, b * 0.78)
    glVertex3f(x + hx, y - hy, z - hz)
    glVertex3f(x + hx, y + hy, z - hz)
    glVertex3f(x + hx, y + hy, z + hz)
    glVertex3f(x + hx, y - hy, z + hz)

    # West Face 
    glColor3f(r * 0.78, g * 0.78, b * 0.78)
    glVertex3f(x - hx, y - hy, z - hz)
    glVertex3f(x - hx, y - hy, z + hz)
    glVertex3f(x - hx, y + hy, z + hz)
    glVertex3f(x - hx, y + hy, z - hz)

    # Bottom Face 
    glColor3f(r * 0.50, g * 0.50, b * 0.50)
    glVertex3f(x - hx, y - hy, z - hz)
    glVertex3f(x + hx, y - hy, z - hz)
    glVertex3f(x + hx, y + hy, z - hz)
    glVertex3f(x - hx, y + hy, z - hz)
    glEnd()

def init_spaceship():
    global consoles, beams
    beams = []
    for y in range(int(SEC1_MIN) + 150, int(SEC3_MAX), 300):
        beams.append(y)
    consoles = [
        (-420, -1000, 0), (420, -1000, 0),
        (-420, -650, 0),  (420, -650, 0),
        (-420, -150, 0),  (420, -150, 0),
        (-420,  200, 0),  (420,  200, 0),
        (-420,  850, 0),  (420,  850, 0)
    ]

def reset_game():
    global player_x, player_y, player_angle, player_pitch, player_speed, base_speed,walk_phase, walk_speed_factor, health, max_health, oxygen, max_oxygen, level, score
    global ammo, reloading, reload_end,combo_count, combo_last_kill,shield_available, shield_active, shield_end
    global speed_boost_active, speed_boost_end,paused, game_over, game_over_reason, victory,start_time, survival_time
    global bullets, enemy_bullets, enemies, power_cells, crew,repair_stations, powerups, notifications
    global power_cells_collected, kills_total, crew_rescued_count,power_restored, kills_target_hit, rescue_ready, bay_entered, bay_cleared
    global airlock_locked, rescue_exit_locked, mission_index,quiz_active, quiz_target, quiz_input, quiz_message
    global reinforcement_waves_spawned, last_reinforcement_time, last_zone1_spawn_time,next_powerup_spawn, next_enemy_id
    global cam_angle, cam_height, cam_radius, cur_fovy
    player_x, player_y, player_angle = 0.0, -1180.0, 0.0
    player_pitch = 0.0
    cam_angle = 0.0
    cam_height = 200.0
    cam_radius = 320.0
    cur_fovy = base_fovy
    base_speed = 9.0
    player_speed = base_speed
    walk_phase = 0.0
    walk_speed_factor = 0.0
    health = 100.0
    max_health = 100.0
    oxygen = 100.0
    max_oxygen = 100.0
    level = 1
    score = 0
    ammo = MAX_AMMO
    reloading = False
    reload_end = 0.0
    combo_count = 0
    combo_last_kill = 0.0
    shield_available = True
    shield_active = False
    shield_end = 0.0
    speed_boost_active = False
    speed_boost_end = 0.0
    paused = False
    game_over = False
    game_over_reason = ""
    victory = False
    start_time = time.time()
    survival_time = 0.0
    bullets = []
    enemy_bullets = []
    enemies = []
    powerups = []
    notifications = []
    power_cells_collected = 0
    kills_total = 0
    crew_rescued_count = 0
    power_restored = False
    kills_target_hit = False
    rescue_ready = False
    bay_entered = False
    bay_cleared = False
    airlock_locked = True
    rescue_exit_locked = True
    mission_index = 1
    quiz_active = False
    quiz_target = None
    quiz_input = ""
    quiz_message = ""
    reinforcement_waves_spawned = 0
    last_reinforcement_time = 0.0
    last_zone1_spawn_time = 0.0
    next_powerup_spawn = time.time() + 4.0
    next_enemy_id = 1
    init_spaceship()
    power_cells = [
        {"x": -450.0, "y": -1100.0}, {"x": 450.0, "y": -1100.0},
        {"x": -450.0, "y": -650.0},  {"x": 450.0, "y": -650.0}
    ]
    crew = [
        {"name": "Commander Sarah", "x": -420.0, "y": -220.0, "rescued": False, "guard_id": None, "suit": (0.2, 0.6, 0.95), "hair": (0.3, 0.2, 0.1)},
        {"name": "Dr. Marcus", "x": 420.0, "y": 0.0, "rescued": False, "guard_id": None, "suit": (0.95, 0.95, 0.95), "hair": (0.2, 0.2, 0.2)},
        {"name": "Officer Elena", "x": -420.0, "y": 240.0, "rescued": False, "guard_id": None, "suit": (0.95, 0.75, 0.2), "hair": (0.6, 0.3, 0.1)}
    ]
    repair_stations = [
        {"x": 0.0, "y": -880.0},
        {"x": 0.0, "y": 0.0},
        {"x": 0.0, "y": 850.0},
    ]
    spawn_enemy("hound", 1, at=(-380.0, -780.0))
    spawn_enemy("normal", 1, at=( 380.0, -780.0))
    spawn_enemy("hound", 1, at=(-320.0, -1000.0))
    spawn_enemy("normal", 1, at=( 320.0, -1000.0))
    
    # Sector 2 Crew Guards
    for i, c in enumerate(crew):
        etype = "brute" if i == 0 else ("ranged" if i == 1 else "hound")
        e = spawn_enemy(etype, 2, at=(c["x"] + (85 if c["x"] < 0 else -85), c["y"]))
        e["is_guard"] = True
        e["leash_x"], e["leash_y"] = c["x"] + (85 if c["x"] < 0 else -85), c["y"]
        c["guard_id"] = e["id"]


def spawn_enemy(etype, sector, at=None):
    if at:
        x, y = at
    else:
        if sector == 1:
            ymin, ymax = SEC1_MIN + 250, SEC1_MAX - 80
        elif sector == 2:
            ymin, ymax = SEC2_MIN + 80, SEC2_MAX - 80
        else:
            ymin, ymax = SEC3_MIN + 80, SEC3_MAX - 120

        x = random.choice([-1, 1]) * random.uniform(220, STATION_W - 120)
        y = random.uniform(ymin, ymax)

    stats = ENEMY_STATS[etype]
    e = {
        "id": gen_next_id(),
        "type": etype,
        "x": float(x), "y": float(y),
        "hp": float(stats["hp"]), "maxhp": float(stats["hp"]),
        "phase": random.uniform(0, 6.28),
        "zone": sector,
        "is_guard": False,
        "leash_x": None, "leash_y": None,
        "last_shot": 0.0,
    }
    enemies.append(e)
    return e

# PASSCODE SYSTEM
def start_quiz(target):
    global quiz_active, quiz_target, quiz_a, quiz_b, quiz_op, quiz_answer, quiz_input, quiz_message
    quiz_active = True
    quiz_target = target
    quiz_op = random.choice(["+", "-", "*"])
    if quiz_op == "+":
        quiz_a = random.randint(4, 15)
        quiz_b = random.randint(3, 12)
        quiz_answer = quiz_a + quiz_b
    elif quiz_op == "-":
        quiz_a = random.randint(12, 25)
        quiz_b = random.randint(2, 9)
        quiz_answer = quiz_a - quiz_b
    else:
        quiz_a = random.randint(2, 6)
        quiz_b = random.randint(2, 5)
        quiz_answer = quiz_a * quiz_b
    quiz_input = ""
    quiz_message = ""

def submit_quiz():
    global quiz_active, quiz_message, quiz_input, airlock_locked, rescue_exit_locked, mission_index
    if not quiz_input:
        quiz_message = "ENTER PASSCODE"
        return
    try:
        val = int(quiz_input)
    except ValueError:
        quiz_message = "NUMBERS ONLY"
        quiz_input = ""
        return

    if val == quiz_answer:
        if quiz_target == "airlock":
            airlock_locked = False
            mission_index = 3
            add_notification("✓ BULKHEAD OPEN! ACCESSING BIO-LAB")
            add_score(200)
        elif quiz_target == "rescue_exit":
            rescue_exit_locked = False
            mission_index = 4
            add_notification("✓ HANGAR BAY DOOR OPEN! ACCESSING LAUNCHPAD")
            add_score(200)
        quiz_active = False
        quiz_input = ""
    else:
        quiz_message = "ACCESS DENIED - RETRY"
        quiz_input = ""

def cancel_quiz():
    global quiz_active, quiz_input, quiz_message
    quiz_active = False
    quiz_input = ""
    quiz_message = ""

# COLLISION & MOVEMENT
def try_move(nx, ny):
    if abs(nx) > STATION_W - 35:
        return False

    if ny < SEC1_MIN + 35 or ny > SEC3_MAX - 35:
        return False

    # Gate 1
    if (player_y < GATE1_Y <= ny) or (ny < GATE1_Y <= player_y):
        if airlock_locked:
            return False

        if abs(nx) > 136:
            return False

    # Gate 2
    if (player_y < GATE2_Y <= ny) or (ny < GATE2_Y <= player_y):
        # Gate is locked
        if rescue_exit_locked:
            return False

        # can cross ONLY through the central opening
        if abs(nx) > 136:
            return False

    # Console collision
    for (cx, cy, _) in consoles:
        if abs(nx - cx) < 36 and abs(ny - cy) < 36:
            return False

    return True

def update_door_hints():
    global last_door_hint_time
    now = time.time()

    if now - last_door_hint_time < 2.2:
        return

    GATE_OPENING_X = 130

    # Gate 1
    if (which_sector(player_y) == 1 and airlock_locked and abs(player_y - GATE1_Y) < 110 and abs(player_x) < GATE_OPENING_X):
        if power_restored and kills_target_hit:
            start_quiz("airlock")
        else:
            reqs = []
            if not power_restored:
                reqs.append(f"{power_cells_collected}/4 Cores")

            if not kills_target_hit:
                reqs.append(f"{kills_total}/5 Invaders")

            add_notification(
                "BULKHEAD LOCKED: Requires " + " & ".join(reqs)
            )

        last_door_hint_time = now

    # Gate 2 
    elif (which_sector(player_y) == 2 and rescue_exit_locked and abs(player_y - GATE2_Y) < 110 and abs(player_x) < GATE_OPENING_X):
        if rescue_ready:
            start_quiz("rescue_exit")
        else:
            add_notification(
                f"HANGAR GATE LOCKED: Free 3 Crewmates "
                f"({crew_rescued_count}/3 saved)!"
            )
        last_door_hint_time = now

# COMBAT & MOB DAMAGE
def update_enemies(dtime):
    global health, game_over, game_over_reason, last_damage_time
    if shield_active:
        return

    sector = which_sector(player_y)
    for e in enemies:
        if e["zone"] != sector:
            continue
        stats = ENEMY_STATS[e["type"]]
        e["phase"] += dtime * 4.0

        target_x, target_y = player_x, player_y
        
        if e["is_guard"] and e["leash_x"] is not None:
            
            d_leash = dist(e["x"], e["y"], e["leash_x"], e["leash_y"]) #leash -> back to guard position
            d_player = dist(e["x"], e["y"], player_x, player_y)
            
            if d_player > 320 and d_leash > 15:
                target_x, target_y = e["leash_x"], e["leash_y"]   #back to assigned position

        dx, dy = target_x - e["x"], target_y - e["y"]
        d = math.hypot(dx, dy)

        if e["type"] in ("ranged", "boss"):
            if d > 240 and d > 1:
                e["x"] += stats["speed"] * dtime * dx / d
                e["y"] += stats["speed"] * dtime * dy / d
            elif d < 140 and d > 1:
                e["x"] -= stats["speed"] * dtime * dx / d
                e["y"] -= stats["speed"] * dtime * dy / d

            now = time.time()
            cooldown = 1.3 if e["type"] == "ranged" else 1.0
            if d < 650 and (now - e["last_shot"] > cooldown):
                e["last_shot"] = now
                ang = math.degrees(math.atan2(-dx, dy)) % 360
                enemy_bullets.append({"x": e["x"], "y": e["y"], "angle": ang})
        else:
            if d > 1:
                e["x"] += stats["speed"] * dtime * dx / d
                e["y"] += stats["speed"] * dtime * dy / d

        # Melee Attack
        hit_radius = 52 if e["type"] == "hound" else 45
        if dist(e["x"], e["y"], player_x, player_y) < hit_radius:
            health -= stats["dmg"] * dtime * 1.8
            last_damage_time = time.time()
            push = 50.0
            ang = math.atan2(e["y"] - player_y, e["x"] - player_x)
            e["x"] += math.cos(ang) * push
            e["y"] += math.sin(ang) * push
            if health <= 0:
                health = 0
                game_over = True
                game_over_reason = f"KILLED BY {e['type'].upper()} ATTACK"

def update_enemy_bullets():
    global enemy_bullets, health, game_over, game_over_reason, last_damage_time
    remaining = []
    for b in enemy_bullets:
        fx, fy = forward_vec(b["angle"])
        b["x"] += fx * ENEMY_BULLET_SPEED
        b["y"] += fy * ENEMY_BULLET_SPEED
        if abs(b["x"]) > STATION_W or b["y"] < SEC1_MIN or b["y"] > SEC3_MAX:
            continue
        if dist(b["x"], b["y"], player_x, player_y) < 30 and not shield_active:
            health -= 10
            last_damage_time = time.time()
            if health <= 0:
                health = 0
                game_over = True
                game_over_reason = "TERMINATED BY ALIEN PLASMA"
            continue
        remaining.append(b)
    enemy_bullets = remaining

def update_bullets():
    global bullets, kills_total, combo_count, combo_last_kill, kills_target_hit
    remaining = []
    sector = which_sector(player_y)
    for b in bullets:
        fx, fy = forward_vec(b["angle"])
        b["x"] += fx * PLAYER_BULLET_SPEED
        b["y"] += fy * PLAYER_BULLET_SPEED
        if abs(b["x"]) > STATION_W or b["y"] < SEC1_MIN or b["y"] > SEC3_MAX:
            continue

        hit = False
        for e in enemies:
            if e["zone"] != sector:
                continue
            hitbox = 44 if e["type"] != "boss" else 70
            if dist(b["x"], b["y"], e["x"], e["y"]) < hitbox:
                e["hp"] -= BULLET_DAMAGE
                hit = True
                combo_last_kill = time.time()
                if e["hp"] <= 0:
                    stats = ENEMY_STATS[e["type"]]
                    combo_count += 1
                    gained = stats["score"]
                    add_score(gained)
                    kills_total += 1
                    add_notification(f"★ {e['type'].upper()} NEUTRALIZED (+{gained} pts)")
                    if e["is_guard"]:
                        for c in crew:
                            if c["guard_id"] == e["id"]:
                                c["guard_id"] = -1
                    enemies.remove(e)
                    if sector == 1 and kills_total >= 5 and not kills_target_hit:
                        kills_target_hit = True
                        add_score(250)
                        add_notification("✓ MISSION 2 COMPLETE: ENGINE DECK SECURED! (+250 pts)")
                break
        if not hit:
            remaining.append(b)
    bullets = remaining

def fire_bullet():
    global ammo, slash_anim_time
    if paused or game_over or victory or quiz_active:
        return
    if reloading:
        return
    if ammo <= 0:
        add_notification("ENERGY CELL EMPTY - PRESS [F] OR RIGHT CLICK TO RELOAD")
        return
    fx, fy = forward_vec(player_angle)
    bullets.append({"x": player_x + fx * 38, "y": player_y + fy * 38, "angle": player_angle})
    ammo -= 1
    slash_anim_time = time.time()

def start_reload():
    global reloading, reload_end
    if reloading or ammo == MAX_AMMO or paused or game_over or victory or quiz_active:
        return
    reloading = True
    reload_end = time.time() + RELOAD_DURATION
    add_notification("Reloading Plasma Coils...")

def update_reload():
    global reloading, ammo
    if reloading and time.time() >= reload_end:
        reloading = False
        ammo = MAX_AMMO
        add_notification("✓ PLASMA CELLS CHARGED (20/20)")

def update_oxygen(dtime):
    global oxygen, game_over, game_over_reason
    oxygen -= dtime * (100.0 / 160.0)
    if oxygen <= 0:
        oxygen = 0
        game_over = True
        game_over_reason = "OXYGEN DEPLETED - SUFFOCATION"

def update_shield_and_boost():
    global shield_active, speed_boost_active, player_speed
    now = time.time()
    if shield_active and now >= shield_end:
        shield_active = False
        add_notification("Force Shield Depleted")
    if speed_boost_active and now >= speed_boost_end:
        speed_boost_active = False
        player_speed = base_speed

def check_power_cell_pickup():
    global power_cells_collected, power_restored
    for c in power_cells[:]:
        if dist(player_x, player_y, c["x"], c["y"]) < 50:
            power_cells.remove(c)
            power_cells_collected += 1
            add_score(60)
            add_notification(f"PLASMA CORE CHARGED ({power_cells_collected}/4)")
            if power_cells_collected >= 4 and not power_restored:
                power_restored = True
                add_score(250)
                add_notification(" MISSION 1 COMPLETE: REACTOR POWER RESTORED! (+250 pts)")

def check_crew_rescue():
    global crew_rescued_count, rescue_ready
    for c in crew:
        if c["rescued"]:
            continue
        guard_alive = False
        for e in enemies:
            if e["id"] == c["guard_id"] and e["hp"] > 0:
                guard_alive = True
                break
        if not guard_alive and dist(player_x, player_y, c["x"], c["y"]) < 65:
            c["rescued"] = True
            crew_rescued_count += 1
            add_score(150)
            add_notification(f" CREWMATE FREED: {c['name']} (+150 pts)!")
            if crew_rescued_count >= 3:
                rescue_ready = True
                add_score(250)
                add_notification(" MISSION 3 COMPLETE: ALL CREWMATES RESCUED! (+250 pts)")

def check_repair_stations(dtime):
    global health, oxygen
    sector = which_sector(player_y)
    idx = sector - 1
    if 0 <= idx < len(repair_stations):
        st = repair_stations[idx]
        if dist(player_x, player_y, st["x"], st["y"]) < 75:
            health = min(max_health, health + dtime * 35)
            oxygen = min(max_oxygen, oxygen + dtime * 65)

def update_powerups():
    global next_powerup_spawn, ammo, health, speed_boost_active, speed_boost_end, player_speed
    now = time.time()
    if now >= next_powerup_spawn and len(powerups) < 3:
        sector = which_sector(player_y)
        if sector == 1:
            ymin, ymax = SEC1_MIN + 120, SEC1_MAX - 120
        elif sector == 2:
            ymin, ymax = SEC2_MIN + 100, SEC2_MAX - 100
        else:
            ymin, ymax = SEC3_MIN + 100, SEC3_MAX - 150
        ptype = random.choice(["speed", "health", "ammo"])
        powerups.append({
            "type": ptype,
            "x": random.uniform(-STATION_W + 120, STATION_W - 120),
            "y": random.uniform(ymin, ymax),
            "spawn": now,
        })
        next_powerup_spawn = now + 8.0

    for p in powerups[:]:
        if dist(player_x, player_y, p["x"], p["y"]) < 45:
            if p["type"] == "speed":
                speed_boost_active = True
                speed_boost_end = time.time() + 7.0
                player_speed = base_speed * 1.55
                add_notification("⚡ OVERDRIVE: SPEED BOOST! (7s)")
            elif p["type"] == "health":
                health = min(max_health, health + 40)
                add_notification("♥ NANO-MEDIC: HEALTH +40 HP")
            elif p["type"] == "ammo":
                ammo = MAX_AMMO
                add_notification("♦ AMMO CELLS REFILLED")
            powerups.remove(p)
        elif now - p["spawn"] > 16.0:
            powerups.remove(p)

def update_shuttle_bay():
    global bay_entered, bay_cleared, reinforcement_waves_spawned, last_reinforcement_time, mission_index
    sector = which_sector(player_y)
    if sector != 3:
        return
    if not bay_entered:
        bay_entered = True
        spawn_enemy("boss", 3, at=(0.0, 1000.0))
        spawn_enemy("hound", 3, at=(-250.0, 850.0))
        spawn_enemy("ranged", 3, at=( 250.0, 850.0))
        add_notification(" SENTINEL OVERLORD ENGAGED! SECURE THE HANGAR! ⚠")
        last_reinforcement_time = time.time()

    zone3_alive = [e for e in enemies if e["zone"] == 3]
    now = time.time()
    if (not zone3_alive) and reinforcement_waves_spawned < MAX_REINFORCEMENT_WAVES:
        if now - last_reinforcement_time > 4.0:
            reinforcement_waves_spawned += 1
            spawn_enemy("normal", 3, at=(-220.0, 900.0))
            spawn_enemy("hound", 3, at=( 220.0, 900.0))
            add_notification(f"⚠ REINFORCEMENTS INCOMING (Wave {reinforcement_waves_spawned}/{MAX_REINFORCEMENT_WAVES})")
            last_reinforcement_time = now

    zone3_alive = [e for e in enemies if e["zone"] == 3]
    if (not zone3_alive) and reinforcement_waves_spawned >= MAX_REINFORCEMENT_WAVES and not bay_cleared:
        bay_cleared = True
        mission_index = 5
        add_score(300)
        add_notification("✓ MISSION 4 COMPLETE: HANGAR BAY CLEARED! (+300 pts)")
        add_notification("➜ BOARD THE STARFIGHTER ESCAPE CRAFT!")

def check_victory():
    global victory
    if bay_cleared and dist(player_x, player_y, SHUTTLE_POS[0], SHUTTLE_POS[1]) < 105:
        victory = True
        add_score(300)

def update_zone1_spawns():
    global last_zone1_spawn_time
    zone1_alive = [e for e in enemies if e["zone"] == 1]
    now = time.time()
    if len(zone1_alive) < 3 and kills_total < 5 and now - last_zone1_spawn_time > 2.5:
        spawn_enemy(random.choice(["normal", "hound"]), 1)
        last_zone1_spawn_time = now

def keyboardListener(key, x, y):
    global player_x, player_y, player_angle, paused, quiz_input, first_person
    global shield_active, shield_end, shield_available, walk_speed_factor
    global cam_radius, cur_fovy

    if key == b'r':
        reset_game()
        return

    if key == b'm':
        toggle_fullscreen()
        return

    if quiz_active:
        if key == b'\r':
            submit_quiz()
        elif key == b'\x08':
            quiz_input = quiz_input[:-1]
        elif key == b'\x1b':
            cancel_quiz()
        elif key in b'0123456789':
            if len(quiz_input) < 5:
                quiz_input += key.decode()
        return

    if key == b'p' and not game_over and not victory:
        paused = not paused
        return

    if paused or game_over or victory:
        return

    if key == b'z':
        if first_person:
            cur_fovy = max(32.0, cur_fovy - 5.0)
        else:
            cam_radius = max(90.0, cam_radius - 28.0)
    elif key in (b'o', b'O'):
        if first_person:
            cur_fovy = min(85.0, cur_fovy + 5.0)
        else:
            cam_radius = min(680.0, cam_radius + 28.0)

    fx, fy = forward_vec(player_angle)

    if key == b'w':
        nx, ny = player_x + fx * player_speed, player_y + fy * player_speed
        if try_move(nx, ny):
            player_x, player_y = nx, ny
            walk_speed_factor = 1.0
    elif key == b's':
        nx, ny = player_x - fx * player_speed, player_y - fy * player_speed
        if try_move(nx, ny):
            player_x, player_y = nx, ny
            walk_speed_factor = 1.0
    elif key == b'a':
        player_angle = (player_angle + 5.5) % 360
    elif key == b'd':
        player_angle = (player_angle - 5.5) % 360
    elif key == b' ':
        if shield_available and not shield_active:
            shield_active = True
            shield_available = False
            shield_end = time.time() + SHIELD_DURATION
            add_notification("🛡 FORCE SHIELD ACTIVATED (8s)")
    elif key == b'v':
        first_person = not first_person

def specialKeyListener(key, x, y):
    global player_pitch, cam_angle, cam_height
    # Arrow keys directly rotate and elevate 3rd-person camera as in Assignment 3
    if key == GLUT_KEY_LEFT:
        cam_angle = (cam_angle - 5.0) % 360
    elif key == GLUT_KEY_RIGHT:
        cam_angle = (cam_angle + 5.0) % 360
    elif key == GLUT_KEY_UP:
        if first_person:
            player_pitch = min(45.0, player_pitch + 4.0)
        else:
            cam_height = min(CEILING_H - 25.0, cam_height + 15.0)
    elif key == GLUT_KEY_DOWN:
        if first_person:
            player_pitch = max(-45.0, player_pitch - 4.0)
        else:
            cam_height = max(40.0, cam_height - 15.0)

def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        fire_bullet()
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        start_reload()

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    fov = cur_fovy if first_person else base_fovy
    gluPerspective(fov, float(WIN_W) / float(WIN_H), 1.5, 4500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        fx, fy = forward_vec(player_angle)
        bob = math.sin(walk_phase) * 1.8 * walk_speed_factor
        eye_x, eye_y, eye_z = player_x, player_y, 58.0 + bob
        pitch_rad = math.radians(player_pitch)
        look_x = eye_x + fx * 160 * math.cos(pitch_rad)
        look_y = eye_y + fy * 160 * math.cos(pitch_rad)
        look_z = eye_z + 160 * math.sin(pitch_rad)
        gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 0, 1)
    else:
        rad = math.radians(cam_angle)
        cx = player_x + cam_radius * math.sin(rad)
        cy = player_y - cam_radius * math.cos(rad)
        cz = cam_height
        cx = clamp(cx, -STATION_W + CAM_WALL_MARGIN, STATION_W - CAM_WALL_MARGIN)
        cy = clamp(cy, SEC1_MIN + CAM_WALL_MARGIN, SEC3_MAX - CAM_WALL_MARGIN)
        gluLookAt(cx, cy, cz, player_x, player_y, 40.0, 0, 0, 1)

def draw_spaceship_interior():
    # Floor Plating
    glBegin(GL_QUADS)
    for x in range(int(-STATION_W), int(STATION_W), TILE_SIZE):
        for y in range(int(SEC1_MIN), int(SEC3_MAX), TILE_SIZE):
            sec = which_sector(y)
            parity = ((x // TILE_SIZE) + (y // TILE_SIZE)) % 2
            if sec == 1:
                glColor3f(0.24, 0.28, 0.35) if parity == 0 else glColor3f(0.15, 0.18, 0.24)
            elif sec == 2:
                glColor3f(0.18, 0.30, 0.26) if parity == 0 else glColor3f(0.10, 0.18, 0.16)
            else:
                glColor3f(0.35, 0.24, 0.16) if parity == 0 else glColor3f(0.20, 0.14, 0.10)
            glVertex3f(x, y, 0); glVertex3f(x + TILE_SIZE, y, 0)
            glVertex3f(x + TILE_SIZE, y + TILE_SIZE, 0); glVertex3f(x, y + TILE_SIZE, 0)
    glEnd()

    # Hull Walls
    wall_col = (0.20, 0.24, 0.30)
    draw_voxel_block(-STATION_W, 0, CEILING_H/2, 28, (SEC3_MAX - SEC1_MIN), CEILING_H, wall_col, (0.28, 0.32, 0.40))
    draw_voxel_block( STATION_W, 0, CEILING_H/2, 28, (SEC3_MAX - SEC1_MIN), CEILING_H, wall_col, (0.28, 0.32, 0.40))
    draw_voxel_block(0, SEC1_MIN, CEILING_H/2, STATION_W * 2, 28, CEILING_H, wall_col, (0.28, 0.32, 0.40))
    draw_voxel_block(0, SEC3_MAX, CEILING_H/2, STATION_W * 2, 28, CEILING_H, wall_col, (0.28, 0.32, 0.40))

    # Overhead Ceiling Girders
    for by in beams:
        draw_voxel_block(0, by, CEILING_H - 12, STATION_W * 2, 24, 24, (0.16, 0.18, 0.22), (0.12, 0.85, 0.95))

    for (cx, cy, _) in consoles:
        draw_voxel_block(cx, cy, 22, 44, 44, 44, (0.18, 0.20, 0.26), (0.1, 0.85, 0.95))
        draw_voxel_block(cx, cy, 48, 28, 8, 22, (0.2, 0.9, 1.0))

def draw_biomes_gates():
    t = time.time()
    glow = 0.5 + 0.5 * math.sin(t * 5.0)

    # Gate 1 
    draw_voxel_block(-160, GATE1_Y, 90, 48, 48, 180, (0.24, 0.28, 0.35), (0.15, 0.85, 0.95))
    draw_voxel_block( 160, GATE1_Y, 90, 48, 48, 180, (0.24, 0.28, 0.35), (0.15, 0.85, 0.95))
    draw_voxel_block(0, GATE1_Y, 170, 320, 48, 32, (0.24, 0.28, 0.35))

    if airlock_locked:
        for bx in range(-120, 130, 26):
            draw_voxel_block(bx, GATE1_Y, 75, 8, 8, 150, (0.22, 0.22, 0.25))
        draw_voxel_block(0, GATE1_Y, 75, 260, 10, 16, (0.95, 0.15 * glow, 0.15 * glow))

    # Gate 2 
    draw_voxel_block(-160, GATE2_Y, 90, 48, 48, 180, (0.35, 0.22, 0.15), (1.0, 0.7, 0.1))
    draw_voxel_block( 160, GATE2_Y, 90, 48, 48, 180, (0.35, 0.22, 0.15), (1.0, 0.7, 0.1))
    draw_voxel_block(0, GATE2_Y, 170, 320, 48, 32, (0.35, 0.22, 0.15))

    if rescue_exit_locked:
        draw_voxel_block(0, GATE2_Y, 75, 260, 16, 150, (0.95 * glow, 0.2, 0.2))

def draw_power_cells():
    t = time.time()
    for c in power_cells:
        bob = math.sin(t * 3.5 + c["x"]) * 6
        rot = (t * 60) % 360
        glPushMatrix()
        glTranslatef(c["x"], c["y"], 32 + bob)
        glRotatef(rot, 0, 0, 1)
        glRotatef(35, 1, 1, 0)
        draw_voxel_block(0, 0, 0, 24, 24, 24, (0.1, 0.85, 0.95), (1, 1, 1))
        draw_voxel_block(0, 0, 0, 14, 14, 14, (1, 1, 1))
        glPopMatrix()

def draw_crew():
    t = time.time()
    for c in crew:
        if c["rescued"]:
            continue
        cx, cy = c["x"], c["y"]
        suit_col = c["suit"]
        hair_col = c["hair"]
        skin_col = (0.92, 0.74, 0.60)
        wave_ang = math.sin(t * 8.0 + cx) * 25.0

        # Human Body
        draw_voxel_block(cx, cy, 38, 20, 12, 24, suit_col)

        # Human Head & Hair
        draw_voxel_block(cx, cy, 58, 16, 16, 16, skin_col)
        draw_voxel_block(cx, cy, 64, 17, 17, 8, hair_col)
        draw_voxel_block(cx - 4, cy - 8, 58, 3, 2, 4, (0.1, 0.1, 0.1))
        draw_voxel_block(cx + 4, cy - 8, 58, 3, 2, 4, (0.1, 0.1, 0.1))

        # Legs & Boots
        draw_voxel_block(cx - 5, cy, 12, 8, 10, 24, (0.2, 0.2, 0.25))
        draw_voxel_block(cx + 5, cy, 12, 8, 10, 24, (0.2, 0.2, 0.25))

        # Left Arm
        draw_voxel_block(cx - 13, cy, 36, 6, 8, 20, suit_col)

        # Right Arm (Waving!)
        glPushMatrix()
        glTranslatef(cx + 13, cy, 44)
        glRotatef(130 + wave_ang, 0, 1, 0)
        draw_voxel_block(0, 0, -10, 6, 8, 20, suit_col)
        draw_voxel_block(0, 0, -21, 5, 6, 6, skin_col)
        glPopMatrix()

        # SOS Diamond
        bob = math.sin(t * 4.0 + cx) * 5
        draw_voxel_block(cx, cy, 80 + bob, 10, 10, 10, (1.0, 0.9, 0.2))

def draw_repair_stations():
    t = time.time()
    rot = (t * 45) % 360
    for st in repair_stations:
        draw_voxel_block(st["x"], st["y"], 6, 60, 60, 12, (0.2, 0.25, 0.3), (0.15, 0.85, 0.4))
        glPushMatrix()
        glTranslatef(st["x"], st["y"], 42 + math.sin(t * 2.5) * 5)
        glRotatef(rot, 0, 0, 1)
        draw_voxel_block(0, 0, 0, 20, 20, 20, (0.9, 0.95, 1.0))
        glPopMatrix()

def draw_shuttle():
    sx, sy = SHUTTLE_POS
    draw_voxel_block(sx, sy, 55, 110, 160, 60, (0.85, 0.88, 0.92), (0.2, 0.75, 0.95))
    draw_voxel_block(sx, sy + 50, 72, 75, 50, 28, (0.2, 0.75, 0.95))
    draw_voxel_block(sx - 90, sy - 15, 32, 75, 90, 14, (0.35, 0.40, 0.48))
    draw_voxel_block(sx + 90, sy - 15, 32, 75, 90, 14, (0.35, 0.40, 0.48))
    t = time.time()
    flicker = 0.8 + 0.2 * math.sin(t * 12.0)
    draw_voxel_block(sx - 35, sy - 100, 48, 20, 20, 20, (0.2 * flicker, 0.7 * flicker, 1.0 * flicker))
    draw_voxel_block(sx + 35, sy - 100, 48, 20, 20, 20, (0.2 * flicker, 0.7 * flicker, 1.0 * flicker))

def draw_player():
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)
    glRotatef(player_angle, 0, 0, 1)

    if game_over:
        glRotatef(90, 1, 0, 0)

    leg_swing = math.sin(walk_phase) * 26.0 * walk_speed_factor

    if not first_person:
        suit_col = (0.25, 0.32, 0.42) if not shield_active else (0.2, 0.95, 0.95)
        armor_col = (0.85, 0.88, 0.95)
        visor_col = (0.15, 0.85, 0.95)

        draw_voxel_block(0, 0, 38, 22, 14, 26, suit_col)
        draw_voxel_block(0, 2, 40, 20, 10, 20, armor_col)

        # Jetpack 
        draw_voxel_block(0, -11, 42, 16, 8, 22, (0.2, 0.22, 0.28), (0.95, 0.55, 0.15))
        draw_voxel_block(-5, -11, 28, 5, 5, 8, (0.2, 0.85, 1.0))
        draw_voxel_block( 5, -11, 28, 5, 5, 8, (0.2, 0.85, 1.0))

        # Space Helmet & Cyber Visor
        draw_voxel_block(0, 0, 64, 18, 18, 18, armor_col)
        draw_voxel_block(0, 8, 64, 14, 4, 10, visor_col)

        # Armored Legs
        glPushMatrix()
        glTranslatef(-6, 0, 24)
        glRotatef(leg_swing, 1, 0, 0)
        draw_voxel_block(0, 0, -12, 9, 11, 24, (0.2, 0.22, 0.28))
        glPopMatrix()

        glPushMatrix()
        glTranslatef(6, 0, 24)
        glRotatef(-leg_swing, 1, 0, 0)
        draw_voxel_block(0, 0, -12, 9, 11, 24, (0.2, 0.22, 0.28))
        glPopMatrix()

        # Arms
        glPushMatrix()
        glTranslatef(-15, 0, 44)
        glRotatef(-leg_swing, 1, 0, 0)
        draw_voxel_block(0, 0, -10, 8, 9, 22, suit_col)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(15, 6, 42)
        glRotatef(75, 1, 0, 0)
        draw_voxel_block(0, 0, -10, 8, 9, 20, suit_col)
        glPopMatrix()
        draw_voxel_block(14, 18, 42, 6, 24, 8, (0.2, 0.22, 0.28))
        draw_voxel_block(14, 28, 44, 4, 12, 4, (0.2, 0.9, 1.0))
    else:
        # 1st-Person POV Weapon
        glPushMatrix()
        recoil = 0.0
        if time.time() - slash_anim_time < 0.12:
            recoil = math.sin((time.time() - slash_anim_time) / 0.12 * math.pi) * 4.0

        glTranslatef(14, 34 - recoil, 42)
        glRotatef(8, 0, 1, 0)
        draw_voxel_block(0, 0, -6, 7, 16, 7, (0.25, 0.32, 0.42))
        draw_voxel_block(0, 16, 0, 5, 24, 7, (0.18, 0.20, 0.25))
        draw_voxel_block(0, 24, 2, 4, 12, 4, (0.15, 0.85, 1.0))
        glPopMatrix()
        
    glPopMatrix()

def draw_enemy(e):
    stats = ENEMY_STATS[e["type"]]
    r, g, b = stats["color"]
    wob = math.sin(e["phase"]) * 4.0
    glPushMatrix()
    glTranslatef(e["x"], e["y"], 0)
    etype = e["type"]
    if etype == "hound":
        # 4-Legged Beast
        leg_rot = math.sin(e["phase"] * 3.0) * 30.0
        draw_voxel_block(0, 0, 24 + abs(wob), 22, 36, 16, (r, g, b))
        draw_voxel_block(0, 20, 32 + abs(wob), 16, 18, 14, (r * 0.8, g * 0.8, b * 0.8))
        draw_voxel_block(-4, 28, 34 + abs(wob), 3, 3, 3, (1.0, 0.1, 0.1))
        draw_voxel_block( 4, 28, 34 + abs(wob), 3, 3, 3, (1.0, 0.1, 0.1))
        draw_voxel_block(0, 28, 28 + abs(wob), 10, 8, 8, (0.15, 0.15, 0.15))

        for lx in (-10, 10):
            glPushMatrix()
            glTranslatef(lx, 10, 16)
            glRotatef(leg_rot if lx < 0 else -leg_rot, 1, 0, 0)
            draw_voxel_block(0, 0, -8, 6, 6, 16, (0.18, 0.18, 0.2))
            glPopMatrix()

            glPushMatrix()
            glTranslatef(lx, -10, 16)
            glRotatef(-leg_rot if lx < 0 else leg_rot, 1, 0, 0)
            draw_voxel_block(0, 0, -8, 6, 6, 16, (0.18, 0.18, 0.2))
            glPopMatrix()

    elif etype == "brute":
        draw_voxel_block(0, 0, 48, 38, 26, 42, (r, g, b))
        draw_voxel_block(0, 0, 78, 22, 22, 22, (0.15, 0.15, 0.18))
        draw_voxel_block(0, 10, 78, 14, 4, 6, (1.0, 0.8, 0.1))
        draw_voxel_block(-25, 6, 46 + wob, 12, 16, 40, (0.35, 0.1, 0.1))
        draw_voxel_block( 25, 6, 46 - wob, 12, 16, 40, (0.35, 0.1, 0.1))
        draw_voxel_block(-12, 0, 14, 14, 16, 28, (0.2, 0.2, 0.2))
        draw_voxel_block( 12, 0, 14, 14, 16, 28, (0.2, 0.2, 0.2))

    elif etype == "ranged":
        float_z = 38 + wob
        draw_voxel_block(0, 0, float_z, 20, 20, 24, (r, g, b))
        draw_voxel_block(0, 0, float_z + 18, 16, 16, 16, (0.9, 0.1, 0.9))
        rot = (time.time() * 90) % 360
        glPushMatrix()
        glTranslatef(0, 0, float_z)
        glRotatef(rot, 0, 0, 1)
        draw_voxel_block(16, 0, 0, 5, 5, 20, (1.0, 0.5, 0.1))
        draw_voxel_block(-16, 0, 0, 5, 5, 20, (1.0, 0.5, 0.1))
        glPopMatrix()

    elif etype == "boss":
        float_z = 55 + wob * 1.5
        draw_voxel_block(0, 0, float_z, 52, 52, 52, (0.2, 0.22, 0.28), (1.0, 0.4, 0.05))
        rot = (time.time() * 50) % 360
        glPushMatrix()
        glTranslatef(0, 0, float_z)
        glRotatef(rot, 0, 0, 1)
        for ang in (0, 90, 180, 270):
            glPushMatrix()
            glRotatef(ang, 0, 0, 1)
            glTranslatef(40, 0, 0)
            draw_voxel_block(0, 0, 0, 12, 24, 32, (0.85, 0.15, 0.15))
            glPopMatrix()
        glPopMatrix()

    else:
        draw_voxel_block(0, 0, 36 + wob, 20, 14, 28, (r, g, b))
        draw_voxel_block(0, 0, 56 + wob, 18, 18, 18, (0.1, 0.5, 0.2))
        draw_voxel_block(-12, 10, 42 + wob, 6, 18, 6, (r, g, b))
        draw_voxel_block( 12, 10, 42 + wob, 6, 18, 6, (r, g, b))
        draw_voxel_block(-6, 0, 10, 8, 9, 20, (0.15, 0.25, 0.45))
        draw_voxel_block( 6, 0, 10, 8, 9, 20, (0.15, 0.25, 0.45))

    if e["is_guard"]:
        draw_voxel_block(0, 0, 84 + wob, 10, 10, 10, (1.0, 0.9, 0.1))

    if e["hp"] < e["maxhp"]:
        hp_pct = max(0.0, e["hp"] / e["maxhp"])
        draw_voxel_block(0, 0, 92 + wob, 30, 4, 4, (0.2, 0.2, 0.2))
        draw_voxel_block(-15 * (1.0 - hp_pct), 0, 92 + wob, 30 * hp_pct, 5, 5, (0.9, 0.15, 0.15))
    glPopMatrix()

def draw_enemies():
    sector = which_sector(player_y)
    for e in enemies:
        if e["zone"] == sector:
            draw_enemy(e)

def draw_bullets():
    for b in bullets:
        draw_voxel_block(b["x"], b["y"], 44, 7, 7, 7, (0.2, 0.95, 1.0))

def draw_enemy_bullets():
    for b in enemy_bullets:
        draw_voxel_block(b["x"], b["y"], 42, 8, 8, 8, (1.0, 0.35, 0.1))

def draw_powerups():
    t = time.time()
    colors = {"speed": (0.1, 0.95, 0.95), "health": (0.95, 0.2, 0.3), "ammo": (0.25, 0.5, 1.0)}
    for p in powerups:
        glPushMatrix()
        glTranslatef(p["x"], p["y"], 30 + math.sin(t * 4.0 + p["spawn"]) * 6)
        glRotatef((t * 90) % 360, 0, 0, 1)
        draw_voxel_block(0, 0, 0, 16, 16, 16, colors[p["type"]], (1, 1, 1))
        glPopMatrix()

def draw_shield_dome():
    if not shield_active:
        return
    t = time.time()
    rot = (t * 40) % 360
    glPushMatrix()
    glTranslatef(player_x, player_y, 35)
    glRotatef(rot, 0, 0, 1)
    draw_voxel_block(0, 0, 0, 65, 65, 65, (0.2, 0.85, 1.0))
    glPopMatrix()

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_ui_rect(x1, y1, x2, y2, r, g, b, border=True):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    if border:
        glColor3f(0.08, 0.08, 0.12)
        glBegin(GL_QUADS)
        glVertex3f(x1 - 3, y1 - 3, 0); glVertex3f(x2 + 3, y1 - 3, 0)
        glVertex3f(x2 + 3, y2 + 3, 0); glVertex3f(x1 - 3, y2 + 3, 0)
        glEnd()

    glColor3f(r, g, b)
    glBegin(GL_QUADS)
    glVertex3f(x1, y1, 0); glVertex3f(x2, y1, 0)
    glVertex3f(x2, y2, 0); glVertex3f(x1, y2, 0)
    glEnd()
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_crosshair():
    if not first_person or paused or game_over or victory or quiz_active:
        return
    cx, cy = WIN_W / 2, WIN_H / 2
    draw_ui_rect(cx - 8, cy - 2, cx + 8, cy + 2, 0.2, 0.9, 1.0, border=False)
    draw_ui_rect(cx - 2, cy - 8, cx + 2, cy + 8, 0.2, 0.9, 1.0, border=False)

def draw_hud():
    sector = which_sector(player_y)
    sector_names = {1: "Deck 1: Reactor Core", 2: "Deck 2: Bio-Lab Quarters", 3: "Deck 3: Launch Hangar"}

    if time.time() - last_damage_time < 0.2:
        draw_ui_rect(0, 0, WIN_W, 12, 0.9, 0.1, 0.1, border=False)
        draw_ui_rect(0, WIN_H - 12, WIN_W, WIN_H, 0.9, 0.1, 0.1, border=False)
        draw_ui_rect(0, 0, 12, WIN_H, 0.9, 0.1, 0.1, border=False)
        draw_ui_rect(WIN_W - 12, 0, WIN_W, WIN_H, 0.9, 0.1, 0.1, border=False)

    # Top Status Bar
    draw_ui_rect(10, WIN_H - 120, 560, WIN_H - 10, 0.10, 0.14, 0.20)
    draw_text(20, WIN_H - 35, f"LOCATION: {sector_names[sector]}")
    draw_text(20, WIN_H - 60, f"OBJECTIVE: {mission_names[mission_index]}")
    draw_text(20, WIN_H - 85, f"LEVEL: {level}   SCORE: {score}   TIME: {int(survival_time)}s")
    cam_mode_str = "1ST-PERSON (EYES)" if first_person else "3RD-PERSON (ORBIT)"
    draw_text(20, WIN_H - 110, f"VIEW: {cam_mode_str} [V] | ZOOM: [Z / O] | ORBIT: ARROWS | WINDOW: [M]")

    # Bottom Left Health & Oxygen
    draw_ui_rect(10, 10, 360, 95, 0.10, 0.14, 0.20)
    hp_pct = max(0.0, min(1.0, health / max_health))
    draw_ui_rect(90, 60, 340, 80, 0.22, 0.22, 0.26, border=False)
    draw_ui_rect(90, 60, 90 + 250 * hp_pct, 80, 0.90, 0.18, 0.22, border=False)
    draw_text(20, 63, f"HP: {int(health)}/{int(max_health)}")

    oxy_pct = max(0.0, min(1.0, oxygen / max_oxygen))
    draw_ui_rect(90, 25, 340, 45, 0.22, 0.22, 0.26, border=False)
    draw_ui_rect(90, 25, 90 + 250 * oxy_pct, 45, 0.15, 0.80, 0.95, border=False)
    draw_text(20, 28, f"O2: {int(oxygen)}%")

    # Bottom Right Weapon & Ammo
    draw_ui_rect(WIN_W - 270, 10, WIN_W - 10, 95, 0.10, 0.14, 0.20)
    draw_text(WIN_W - 255, 65, "WEAPON: PLASMA BLASTER")
    if reloading:
        draw_text(WIN_W - 255, 35, "STATUS: RECHARGING...")
    else:
        draw_text(WIN_W - 255, 35, f"AMMO: {ammo} / {MAX_AMMO}  [F / R-Click]")

    # Objective Info (Top Right)
    draw_ui_rect(WIN_W - 380, WIN_H - 90, WIN_W - 10, WIN_H - 10, 0.10, 0.14, 0.20)
    if sector == 1:
        draw_text(WIN_W - 365, WIN_H - 35, f"Plasma Cores: {power_cells_collected}/4 | Kills: {kills_total}/5")
        draw_text(WIN_W - 365, WIN_H - 65, "Bulkhead: " + ("LOCKED" if airlock_locked else "OPEN ✓ (Head North)"))
    elif sector == 2:
        draw_text(WIN_W - 365, WIN_H - 35, f"Crewmates Freed: {crew_rescued_count}/3")
        draw_text(WIN_W - 365, WIN_H - 65, "Hangar Gate: " + ("LOCKED" if rescue_exit_locked else "OPEN ✓ (Head North)"))
    else:
        hostiles = len([e for e in enemies if e["zone"] == 3])
        draw_text(WIN_W - 365, WIN_H - 35, f"Hostiles: {hostiles}")
        draw_text(WIN_W - 365, WIN_H - 65, "Starfighter: " + ("BOARD TO ESCAPE!" if bay_cleared else "ELIMINATE BOSS"))

    for i, n in enumerate(notifications):
        row = len(notifications) - i - 1
        draw_text(WIN_W - 520, 120 + row * 24, n["text"])

def draw_quiz():
    if not quiz_active:
        return
    cx, cy = WIN_W / 2, WIN_H / 2
    draw_ui_rect(cx - 280, cy - 110, cx + 280, cy + 110, 0.08, 0.12, 0.18)
    draw_text(cx - 130, cy + 70, " SECURITY BULKHEAD LOCKED")
    draw_text(cx - 200, cy + 30, f"ENTER OVERRIDE:  {quiz_a} {quiz_op} {quiz_b} = ?")
    draw_text(cx - 120, cy - 10, f"YOUR INPUT: [ {quiz_input} ]")
    if quiz_message:
        draw_text(cx - 150, cy - 45, quiz_message)
    draw_text(cx - 240, cy - 85, "ENTER: Submit | BACKSPACE: Delete | ESC: Cancel")

def draw_pause_screen():
    if not paused:
        return
    cx, cy = WIN_W / 2, WIN_H / 2
    draw_ui_rect(cx - 240, cy - 65, cx + 240, cy + 65, 0.08, 0.12, 0.18)
    draw_text(cx - 60, cy + 20, "GAME PAUSED")
    draw_text(cx - 180, cy - 20, "Press [P] to Resume | Press [R] to Restart")

def draw_gameover_screen():
    if not game_over:
        return
    cx, cy = WIN_W / 2, WIN_H / 2
    draw_ui_rect(cx - 280, cy - 130, cx + 280, cy + 130, 0.25, 0.05, 0.05)
    draw_text(cx - 75, cy + 85, "MISSION FAILED")
    draw_text(cx - 170, cy + 50, f"Cause: {game_over_reason}")
    draw_text(cx - 90, cy + 10, f"Final Score: {score}")
    draw_text(cx - 90, cy - 20, f"Level Reached: {level}")
    draw_text(cx - 120, cy - 50, f"Survival Time: {int(survival_time)}s")
    draw_text(cx - 130, cy - 95, "Press [R] to Restart Mission")

def draw_victory_screen():
    if not victory:
        return
    cx, cy = WIN_W / 2, WIN_H / 2
    draw_ui_rect(cx - 300, cy - 130, cx + 300, cy + 130, 0.05, 0.22, 0.08)
    draw_text(cx - 100, cy + 85, "MISSION ACCOMPLISHED!")
    draw_text(cx - 210, cy + 50, "ALL CREW RESCUED & ESCAPED VIA STARFIGHTER!")
    draw_text(cx - 90, cy + 10, f"Final Score: {score}")
    draw_text(cx - 90, cy - 20, f"Level Reached: {level}")
    draw_text(cx - 120, cy - 50, f"Survival Time: {int(survival_time)}s")
    draw_text(cx - 130, cy - 95, "Press [R] to Play Again")

def reshape(w, h):
    global WIN_W, WIN_H
    WIN_W = max(w, 1)
    WIN_H = max(h, 1)
    glViewport(0, 0, WIN_W, WIN_H)

def idle():
    global last_frame_time, survival_time, walk_phase, walk_speed_factor
    now = time.time()
    dtime = min(now - last_frame_time, 0.07)
    last_frame_time = now

    if walk_speed_factor > 0.01:
        walk_phase += dtime * 12.0
        walk_speed_factor = max(0.0, walk_speed_factor - dtime * 2.8)

    if not paused and not game_over and not victory and not quiz_active:
        survival_time = now - start_time

        update_zone1_spawns()
        update_enemies(dtime)
        update_enemy_bullets()
        update_bullets()
        update_reload()
        update_oxygen(dtime)
        update_shield_and_boost()
        check_power_cell_pickup()
        check_crew_rescue()
        check_repair_stations(dtime)
        update_powerups()
        update_shuttle_bay()
        update_door_hints()
        check_victory()

    notifications[:] = [n for n in notifications if n["expire"] > now]
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WIN_W, WIN_H)
    setupCamera()
    # 3D Scene
    draw_spaceship_interior()
    draw_biomes_gates()
    draw_power_cells()
    draw_repair_stations()
    draw_crew()
    draw_shuttle()
    draw_powerups()
    draw_enemies()
    draw_bullets()
    draw_enemy_bullets()
    draw_player()
    draw_shield_dome()
    # 2D Interface
    glDisable(GL_DEPTH_TEST)
    draw_crosshair()
    draw_hud()
    draw_quiz()
    draw_pause_screen()
    draw_gameover_screen()
    draw_victory_screen()
    glEnable(GL_DEPTH_TEST)
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Spaceship Interior Survival - Template Orbit Camera")
    glEnable(GL_DEPTH_TEST)
    reset_game()
    glutDisplayFunc(showScreen)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()