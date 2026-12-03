from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18

import math
import time


# ============================================================
# WINDOW
# ============================================================

WIDTH = 1000
HEIGHT = 800

fovY = 90
GRID_LENGTH = 600
rand_var = 423


# ============================================================
# PLAYER
# ============================================================

playerX = 0.0
playerY = -420.0
playerZ = 25.0

playerVelocityZ = 0.0
onGround = True

PLAYER_RADIUS = 18

MOVE_DISTANCE = 20.0

GRAVITY = -700.0
JUMP_SPEED = 330.0


# ------------------------------------------------------------
# DASH
# ------------------------------------------------------------

playerStamina = 100.0
MAX_STAMINA = 100.0

DASH_COST = 35.0
DASH_MULTIPLIER = 2.6
DASH_DURATION = 0.18
DASH_COOLDOWN_TIME = 1.4
STAMINA_REGEN_RATE = 22.0

dashTimeLeft = 0.0
dashCooldown = 0.0


# ------------------------------------------------------------
# MELEE ATTACK
# ------------------------------------------------------------

attackCooldown = 0.0
ATTACK_COOLDOWN_TIME = 0.55
ATTACK_RANGE = 65.0
ATTACK_DAMAGE = 35

attackEffectTimer = 0.0


# ============================================================
# GAME STATE
# ============================================================

gameState = "PLAYING"

paused = False

playerHealth = 100

score = 0

TOTAL_TIME = 180.0

gameTime = TOTAL_TIME

damageCooldown = 0.0


# ------------------------------------------------------------
# HEALTH REGEN
# ------------------------------------------------------------

regenTimer = 0.0
REGEN_DELAY = 6.0
REGEN_RATE = 5.0


# ------------------------------------------------------------
# COMBO SCORING
# ------------------------------------------------------------

comboCount = 0
comboTimer = 0.0
COMBO_WINDOW = 4.0


# ------------------------------------------------------------
# WORLD CLOCK (used to animate sapphires etc.)
# ------------------------------------------------------------

worldTime = 0.0


# ============================================================
# SAPPHIRES
# ============================================================

sapphireCount = 0
totalSapphires = 5

sapphires = [

    {
        "x": -390.0,
        "y": -320.0,
        "z": 32.0,
        "collected": False
    },

    {
        "x": 390.0,
        "y": -320.0,
        "z": 32.0,
        "collected": False
    },

    {
        "x": -390.0,
        "y": 130.0,
        "z": 32.0,
        "collected": False
    },

    {
        "x": 390.0,
        "y": 130.0,
        "z": 32.0,
        "collected": False
    },

    {
        "x": 0.0,
        "y": 350.0,
        "z": 32.0,
        "collected": False
    }
]


# ============================================================
# CAMERA
#
# 0 = THIRD PERSON
# 1 = FIRST PERSON
# 2 = TOP DOWN
# ============================================================

cameraMode = 0
cameraAngle = 0.0


# ============================================================
# WALLS
#
# x, y, width, depth
#
# The map deliberately contains openings so all sapphires
# can be reached.
# ============================================================

walls = [

    # --------------------------------------------------------
    # OUTER WALLS
    # --------------------------------------------------------

    (-490, 0, 30, 1000),
    (490, 0, 30, 1000),

    (0, -490, 1000, 30),
    (0, 490, 1000, 30),


    # --------------------------------------------------------
    # LEFT SIDE - UPPER
    # --------------------------------------------------------

    (-250, 335, 30, 310),


    # --------------------------------------------------------
    # LEFT SIDE - LOWER
    # --------------------------------------------------------

    (-250, -355, 30, 170),


    # --------------------------------------------------------
    # RIGHT SIDE - UPPER
    # --------------------------------------------------------

    (250, 335, 30, 310),


    # --------------------------------------------------------
    # RIGHT SIDE - LOWER
    # --------------------------------------------------------

    (250, -355, 30, 170),


    # --------------------------------------------------------
    # UPPER SIDE WALLS
    # --------------------------------------------------------

    (-380, 230, 210, 30),
    (380, 230, 210, 30),


    # --------------------------------------------------------
    # LOWER SIDE WALLS
    # Leave central openings
    # --------------------------------------------------------

    (-385, -230, 150, 30),
    (385, -230, 150, 30),


    # --------------------------------------------------------
    # SMALL TEMPLE WALLS
    # --------------------------------------------------------

    (-120, 115, 30, 130),
    (120, 115, 30, 130)
]


# ============================================================
# FINAL DOOR
# ============================================================

finalDoorX = 0.0
finalDoorY = 455.0

finalDoorOpen = False
finalDoorProgress = 0.0


# ============================================================
# TRAPS
#
# Different trap types:
#
# SPIKE
# FIRE
# BLADE
# BOULDER
# PRESSURE
#
# ============================================================

traps = [

    # --------------------------------------------------------
    # SPIKE PIT 1
    # --------------------------------------------------------

    {
        "type": "SPIKE",
        "x": -120.0,
        "y": -160.0,
        "timer": 0.0,
        "state": "SAFE",
        "period": 4.0
    },


    # --------------------------------------------------------
    # SPIKE PIT 2
    # --------------------------------------------------------

    {
        "type": "SPIKE",
        "x": 120.0,
        "y": -160.0,
        "timer": 1.5,
        "state": "SAFE",
        "period": 4.0
    },


    # --------------------------------------------------------
    # FIRE ALTAR
    # --------------------------------------------------------

    {
        "type": "FIRE",
        "x": 0.0,
        "y": -20.0,
        "timer": 0.0,
        "state": "SAFE",
        "period": 3.5
    },


    # --------------------------------------------------------
    # SWINGING BLADE
    # --------------------------------------------------------

    {
        "type": "BLADE",
        "x": -180.0,
        "y": 120.0,
        "timer": 0.0,
        "state": "ACTIVE",
        "period": 1.0
    },


    # --------------------------------------------------------
    # BOULDER
    # --------------------------------------------------------

    {
        "type": "BOULDER",
        "x": 0.0,
        "y": 245.0,
        "timer": 0.0,
        "state": "ACTIVE",
        "period": 1.0
    },


    # --------------------------------------------------------
    # PRESSURE PLATE LEFT
    # --------------------------------------------------------

    {
        "type": "PRESSURE",
        "x": -90.0,
        "y": 300.0,
        "timer": 0.0,
        "state": "SAFE",
        "period": 3.0
    },


    # --------------------------------------------------------
    # PRESSURE PLATE RIGHT
    # --------------------------------------------------------

    {
        "type": "PRESSURE",
        "x": 90.0,
        "y": 300.0,
        "timer": 1.0,
        "state": "SAFE",
        "period": 3.0
    }
]


bladeAngle = 0.0
boulderX = -200.0
boulderDirection = 1


# ============================================================
# ENEMIES
# ============================================================

enemies = [

    {
        "x": -390.0,
        "y": -20.0,
        "health": 100,
        "direction": 1,
        "patrolCenter": -390.0,
        "state": "PATROL",
        "attackTimer": 0.0
    },

    {
        "x": 390.0,
        "y": -20.0,
        "health": 100,
        "direction": -1,
        "patrolCenter": 390.0,
        "state": "PATROL",
        "attackTimer": 0.0
    },

    {
        "x": 0.0,
        "y": 390.0,
        "health": 100,
        "direction": 1,
        "patrolCenter": 0.0,
        "state": "PATROL",
        "attackTimer": 0.0
    }
]


# ------------------------------------------------------------
# ENEMY FIREBALLS
# ------------------------------------------------------------

enemyProjectiles = []

PROJECTILE_SPEED = 260.0
PROJECTILE_LIFETIME = 2.2
PROJECTILE_DAMAGE = 8


# ============================================================
# TIME
# ============================================================

lastTime = time.time()


# ============================================================
# TEXT
# ============================================================

def draw_text(
        x,
        y,
        text,
        font=GLUT_BITMAP_HELVETICA_18):

    glColor3f(1, 1, 1)

    glMatrixMode(GL_PROJECTION)

    glPushMatrix()

    glLoadIdentity()

    gluOrtho2D(
        0,
        WIDTH,
        0,
        HEIGHT
    )

    glMatrixMode(GL_MODELVIEW)

    glPushMatrix()

    glLoadIdentity()

    glRasterPos2f(
        x,
        y
    )

    for ch in text:

        glutBitmapCharacter(
            font,
            ord(ch)
        )

    glPopMatrix()

    glMatrixMode(GL_PROJECTION)

    glPopMatrix()

    glMatrixMode(GL_MODELVIEW)


# ============================================================
# DISTANCE
# ============================================================

def distance2D(
        x1,
        y1,
        x2,
        y2):

    dx = x2 - x1
    dy = y2 - y1

    return math.sqrt(
        dx * dx +
        dy * dy
    )


# ============================================================
# RECTANGLE COLLISION
# ============================================================

def circleRectangleCollision(
        px,
        py,
        radius,
        rx,
        ry,
        width,
        depth):

    closestX = max(
        rx - width / 2,
        min(
            px,
            rx + width / 2
        )
    )

    closestY = max(
        ry - depth / 2,
        min(
            py,
            ry + depth / 2
        )
    )

    dx = px - closestX
    dy = py - closestY

    return (
        dx * dx +
        dy * dy
        <
        radius * radius
    )


# ============================================================
# WALL COLLISION
# ============================================================

def collidesWithWalls(
        x,
        y):

    for wall in walls:

        if circleRectangleCollision(
                x,
                y,
                PLAYER_RADIUS,
                wall[0],
                wall[1],
                wall[2],
                wall[3]):

            return True

    return False


# ============================================================
# DOOR COLLISION
# ============================================================

def collidesWithFinalDoor(
        x,
        y):

    if finalDoorOpen:

        return False

    if distance2D(
            x,
            y,
            finalDoorX,
            finalDoorY) < 55:

        return True

    return False


# ============================================================
# MOVE PLAYER
# ============================================================

def movePlayer(
        dx,
        dy):

    global playerX
    global playerY

    boost = 1.0

    if dashTimeLeft > 0:

        boost = DASH_MULTIPLIER

    dx *= boost
    dy *= boost

    newX = playerX + dx

    if -465 <= newX <= 465:

        if not collidesWithWalls(
                newX,
                playerY):

            if not collidesWithFinalDoor(
                    newX,
                    playerY):

                playerX = newX


    newY = playerY + dy

    if -465 <= newY <= 465:

        if not collidesWithWalls(
                playerX,
                newY):

            if not collidesWithFinalDoor(
                    playerX,
                    newY):

                playerY = newY


# ============================================================
# PLAYER PHYSICS
# ============================================================

def updatePlayerPhysics(
        dt):

    global playerZ
    global playerVelocityZ
    global onGround

    playerVelocityZ += (
        GRAVITY *
        dt
    )

    playerZ += (
        playerVelocityZ *
        dt
    )

    if playerZ <= 25:

        playerZ = 25

        playerVelocityZ = 0

        onGround = True

    else:

        onGround = False


# ============================================================
# JUMP
# ============================================================

def jumpPlayer():

    global playerVelocityZ
    global onGround

    if gameState != "PLAYING":
        return

    if paused:
        return

    if onGround:

        playerVelocityZ = JUMP_SPEED

        onGround = False


# ============================================================
# DASH
# ============================================================

def dashPlayer():

    global playerStamina
    global dashTimeLeft
    global dashCooldown

    if gameState != "PLAYING":
        return

    if paused:
        return

    if dashCooldown > 0:
        return

    if playerStamina < DASH_COST:
        return

    playerStamina -= DASH_COST

    dashTimeLeft = DASH_DURATION

    dashCooldown = DASH_COOLDOWN_TIME

    print("DASH!")


# ============================================================
# MELEE ATTACK
# ============================================================

def attackEnemies():

    global attackCooldown
    global attackEffectTimer
    global score

    if gameState != "PLAYING":
        return

    if paused:
        return

    if attackCooldown > 0:
        return

    attackCooldown = ATTACK_COOLDOWN_TIME

    attackEffectTimer = 0.25

    for enemy in enemies:

        if enemy["health"] <= 0:

            continue

        d = distance2D(
            playerX,
            playerY,
            enemy["x"],
            enemy["y"]
        )

        if d < ATTACK_RANGE:

            enemy["health"] -= ATTACK_DAMAGE

            print(
                "Guardian hit!",
                enemy["health"]
            )

            if enemy["health"] <= 0:

                enemy["health"] = 0

                score += 300

                print("GUARDIAN DEFEATED! +300")


# ============================================================
# SAPPHIRE COLLECTION
# ============================================================

def updateSapphires():

    global sapphireCount
    global score
    global comboCount
    global comboTimer

    for sapphire in sapphires:

        if sapphire["collected"]:

            continue

        d = distance2D(
            playerX,
            playerY,
            sapphire["x"],
            sapphire["y"]
        )

        if d < 55:

            sapphire["collected"] = True

            sapphireCount += 1

            if comboTimer > 0:

                comboCount += 1

            else:

                comboCount = 1

            comboTimer = COMBO_WINDOW

            bonus = 100 * comboCount

            score += bonus

            print(
                "Sapphire collected!",
                sapphireCount,
                "/",
                totalSapphires,
                " Combo x",
                comboCount,
                " +",
                bonus
            )

            if sapphireCount == totalSapphires:

                print()
                print("==============================")
                print("ALL SAPPHIRES COLLECTED!")
                print("FINAL DOOR UNLOCKED!")
                print("==============================")


# ============================================================
# FINAL DOOR
# ============================================================

def updateFinalDoor(
        dt):

    global finalDoorOpen
    global finalDoorProgress

    if sapphireCount < totalSapphires:

        finalDoorOpen = False

        return

    finalDoorOpen = True

    if finalDoorProgress < 1.0:

        finalDoorProgress += (
            dt *
            0.7
        )

        if finalDoorProgress > 1:

            finalDoorProgress = 1


# ============================================================
# DIFFICULTY
#
# The temple gets more dangerous the longer the run goes -
# traps cycle faster as the clock runs down.
# ============================================================

def getDifficultyFactor():

    elapsed = TOTAL_TIME - gameTime

    if elapsed < 0:

        elapsed = 0

    factor = 1.0 + (elapsed / TOTAL_TIME) * 0.6

    return factor


# ============================================================
# UPDATE TRAPS
# ============================================================

def updateTraps(
        dt):

    global bladeAngle
    global boulderX
    global boulderDirection

    difficulty = getDifficultyFactor()

    scaledDt = dt * difficulty

    # --------------------------------------------------------
    # SPIKE
    # --------------------------------------------------------

    for trap in traps:

        if trap["type"] == "SPIKE":

            trap["timer"] += scaledDt

            cycle = (
                trap["timer"] %
                trap["period"]
            )

            if cycle < 1.6:

                trap["state"] = "SAFE"

            elif cycle < 2.3:

                trap["state"] = "WARNING"

            else:

                trap["state"] = "ACTIVE"


        # ----------------------------------------------------
        # FIRE
        # ----------------------------------------------------

        elif trap["type"] == "FIRE":

            trap["timer"] += scaledDt

            cycle = (
                trap["timer"] %
                trap["period"]
            )

            if cycle < 1.0:

                trap["state"] = "SAFE"

            elif cycle < 1.7:

                trap["state"] = "WARNING"

            else:

                trap["state"] = "ACTIVE"


        # ----------------------------------------------------
        # BLADE
        # ----------------------------------------------------

        elif trap["type"] == "BLADE":

            bladeAngle += (
                130 *
                scaledDt
            )

            trap["state"] = "ACTIVE"


        # ----------------------------------------------------
        # BOULDER
        # ----------------------------------------------------

        elif trap["type"] == "BOULDER":

            boulderX += (
                boulderDirection *
                130 *
                scaledDt
            )

            if boulderX > 200:

                boulderDirection = -1

            if boulderX < -200:

                boulderDirection = 1

            trap["x"] = boulderX

            trap["state"] = "ACTIVE"


        # ----------------------------------------------------
        # PRESSURE PLATE
        # ----------------------------------------------------

        elif trap["type"] == "PRESSURE":

            trap["timer"] += scaledDt

            trap["state"] = "SAFE"


# ============================================================
# TRAP DAMAGE
# ============================================================

def checkTrapDamage():

    global playerHealth
    global damageCooldown
    global regenTimer

    if damageCooldown > 0:

        return


    for trap in traps:

        if trap["state"] != "ACTIVE":

            continue


        # ----------------------------------------------------
        # SPIKE
        # ----------------------------------------------------

        if trap["type"] == "SPIKE":

            d = distance2D(
                playerX,
                playerY,
                trap["x"],
                trap["y"]
            )

            if d < 38:

                playerHealth -= 15

                damageCooldown = 1.0

                regenTimer = 0.0

                print(
                    "SPIKE TRAP!",
                    playerHealth
                )

                return


        # ----------------------------------------------------
        # FIRE
        # ----------------------------------------------------

        elif trap["type"] == "FIRE":

            d = distance2D(
                playerX,
                playerY,
                trap["x"],
                trap["y"]
            )

            if d < 50:

                playerHealth -= 12

                damageCooldown = 1.0

                regenTimer = 0.0

                print(
                    "FIRE DAMAGE!",
                    playerHealth
                )

                return


        # ----------------------------------------------------
        # BLADE
        # ----------------------------------------------------

        elif trap["type"] == "BLADE":

            d = distance2D(
                playerX,
                playerY,
                trap["x"],
                trap["y"]
            )

            if d < 55:

                playerHealth -= 20

                damageCooldown = 1.0

                regenTimer = 0.0

                print(
                    "BLADE HIT!",
                    playerHealth
                )

                return


        # ----------------------------------------------------
        # BOULDER
        # ----------------------------------------------------

        elif trap["type"] == "BOULDER":

            d = distance2D(
                playerX,
                playerY,
                trap["x"],
                trap["y"]
            )

            if d < 45:

                playerHealth -= 25

                damageCooldown = 1.0

                regenTimer = 0.0

                print(
                    "BOULDER HIT!",
                    playerHealth
                )

                return


        # ----------------------------------------------------
        # PRESSURE PLATE
        # ----------------------------------------------------

        elif trap["type"] == "PRESSURE":

            d = distance2D(
                playerX,
                playerY,
                trap["x"],
                trap["y"]
            )

            if d < 35:

                playerHealth -= 10

                damageCooldown = 1.0

                regenTimer = 0.0

                print(
                    "PRESSURE TRAP!",
                    playerHealth
                )

                return


# ============================================================
# ENEMY AI
# ============================================================

def updateEnemies(
        dt):

    global playerHealth
    global damageCooldown
    global regenTimer

    for enemy in enemies:

        if enemy["health"] <= 0:

            continue


        if enemy["attackTimer"] > 0:

            enemy["attackTimer"] -= dt


        d = distance2D(
            playerX,
            playerY,
            enemy["x"],
            enemy["y"]
        )


        # ----------------------------------------------------
        # DETECT PLAYER
        # ----------------------------------------------------

        if d < 220:

            enemy["state"] = "CHASE"

        else:

            enemy["state"] = "PATROL"


        # ----------------------------------------------------
        # CHASE
        # ----------------------------------------------------

        if enemy["state"] == "CHASE":

            dx = playerX - enemy["x"]
            dy = playerY - enemy["y"]

            length = math.sqrt(
                dx * dx +
                dy * dy
            )

            if length > 0:

                dx /= length
                dy /= length

                newX = (
                    enemy["x"] +
                    dx *
                    50 *
                    dt
                )

                newY = (
                    enemy["y"] +
                    dy *
                    50 *
                    dt
                )

                if not collidesWithWalls(
                        newX,
                        newY):

                    enemy["x"] = newX
                    enemy["y"] = newY


            if d < 45:

                if enemy["attackTimer"] <= 0:

                    if damageCooldown <= 0:

                        playerHealth -= 10

                        damageCooldown = 1.0

                        regenTimer = 0.0

                        print(
                            "GUARDIAN ATTACK!",
                            playerHealth
                        )

                    enemy["attackTimer"] = 1.2

            elif d < 220:

                if enemy["attackTimer"] <= 0:

                    fdx = playerX - enemy["x"]
                    fdy = playerY - enemy["y"]

                    flen = math.sqrt(
                        fdx * fdx +
                        fdy * fdy
                    )

                    if flen > 0:

                        fdx /= flen
                        fdy /= flen

                        enemyProjectiles.append(
                            {
                                "x": enemy["x"],
                                "y": enemy["y"],
                                "dx": fdx,
                                "dy": fdy,
                                "life": PROJECTILE_LIFETIME
                            }
                        )

                    enemy["attackTimer"] = 1.8


        # ----------------------------------------------------
        # PATROL
        # ----------------------------------------------------

        else:

            enemy["x"] += (
                enemy["direction"] *
                35 *
                dt
            )

            if (
                enemy["x"] >
                enemy["patrolCenter"] +
                70
            ):

                enemy["direction"] = -1

            if (
                enemy["x"] <
                enemy["patrolCenter"] -
                70
            ):

                enemy["direction"] = 1


# ============================================================
# ENEMY PROJECTILES
# ============================================================

def updateEnemyProjectiles(
        dt):

    global playerHealth
    global damageCooldown
    global regenTimer

    for projectile in enemyProjectiles[:]:

        projectile["x"] += (
            projectile["dx"] *
            PROJECTILE_SPEED *
            dt
        )

        projectile["y"] += (
            projectile["dy"] *
            PROJECTILE_SPEED *
            dt
        )

        projectile["life"] -= dt

        d = distance2D(
            playerX,
            playerY,
            projectile["x"],
            projectile["y"]
        )

        if d < 20:

            if damageCooldown <= 0:

                playerHealth -= PROJECTILE_DAMAGE

                damageCooldown = 0.6

                regenTimer = 0.0

                print(
                    "HIT BY FIREBALL!",
                    playerHealth
                )

            enemyProjectiles.remove(projectile)

            continue

        if projectile["life"] <= 0:

            enemyProjectiles.remove(projectile)


# ============================================================
# HEALTH
# ============================================================

def updateHealth():

    global playerHealth
    global gameState

    if playerHealth <= 0:

        playerHealth = 0

        gameState = "GAME_OVER"

        print()
        print("==============================")
        print("GAME OVER")
        print("==============================")
        print(
            "Final Score:",
            score
        )


# ============================================================
# VICTORY
# ============================================================

def updateVictory():

    global gameState

    if not finalDoorOpen:

        return


    if (
        playerY >= 445 and
        abs(playerX) < 80
    ):

        gameState = "VICTORY"

        print()
        print("==============================")
        print("          YOU WIN!")
        print("==============================")
        print("All sapphires collected!")
        print("Final door entered!")
        print(
            "Final Score:",
            score
        )


# ============================================================
# TIMER
# ============================================================

def updateTimer(
        dt):

    global gameTime
    global gameState

    gameTime -= dt

    if gameTime <= 0:

        gameTime = 0

        gameState = "GAME_OVER"

        print()
        print("==============================")
        print("TIME RAN OUT!")
        print("==============================")


# ============================================================
# CAMERA
# ============================================================

def setupCamera():

    glMatrixMode(
        GL_PROJECTION
    )

    glLoadIdentity()

    gluPerspective(
        fovY,
        1.25,
        0.1,
        1500
    )

    glMatrixMode(
        GL_MODELVIEW
    )

    glLoadIdentity()


    # --------------------------------------------------------
    # THIRD PERSON
    # --------------------------------------------------------

    if cameraMode == 0:

        angle = math.radians(
            cameraAngle
        )

        distance = 500

        camX = (
            playerX -
            math.sin(angle) *
            distance
        )

        camY = (
            playerY -
            math.cos(angle) *
            distance
        )

        camZ = playerZ + 280

        gluLookAt(
            camX,
            camY,
            camZ,

            playerX,
            playerY,
            playerZ,

            0,
            0,
            1
        )


    # --------------------------------------------------------
    # FIRST PERSON
    # --------------------------------------------------------

    elif cameraMode == 1:

        angle = math.radians(
            cameraAngle
        )

        camX = playerX
        camY = playerY
        camZ = playerZ + 35

        lookX = (
            playerX +
            math.sin(angle) *
            100
        )

        lookY = (
            playerY +
            math.cos(angle) *
            100
        )

        gluLookAt(
            camX,
            camY,
            camZ,

            lookX,
            lookY,
            camZ,

            0,
            0,
            1
        )


    # --------------------------------------------------------
    # TOP DOWN
    # --------------------------------------------------------

    else:

        gluLookAt(
            playerX,
            playerY,
            850,

            playerX,
            playerY,
            0,

            0,
            1,
            0
        )


# ============================================================
# FLOOR
# ============================================================

def drawFloor():

    glColor3f(
        0.22,
        0.15,
        0.09
    )

    glBegin(
        GL_QUADS
    )

    glVertex3f(
        -500,
        -500,
        0
    )

    glVertex3f(
        500,
        -500,
        0
    )

    glVertex3f(
        500,
        500,
        0
    )

    glVertex3f(
        -500,
        500,
        0
    )

    glEnd()


# ============================================================
# WALL
# ============================================================

def drawWall(
        x,
        y,
        width,
        depth):

    glPushMatrix()

    glColor3f(
        0.35,
        0.21,
        0.11
    )

    glTranslatef(
        x,
        y,
        70
    )

    glScalef(
        width,
        depth,
        140
    )

    glutSolidCube(1)

    glPopMatrix()


# ============================================================
# WALLS
# ============================================================

def drawWalls():

    for wall in walls:

        drawWall(
            wall[0],
            wall[1],
            wall[2],
            wall[3]
        )


# ============================================================
# HUMAN PLAYER
# ============================================================

def drawPlayer():

    glPushMatrix()

    glTranslatef(
        playerX,
        playerY,
        playerZ
    )


    # ========================================================
    # LEGS
    # ========================================================

    glColor3f(
        0.05,
        0.05,
        0.15
    )

    # Left leg

    glPushMatrix()

    glTranslatef(
        -7,
        0,
        -15
    )

    gluCylinder(
        gluNewQuadric(),
        5,
        5,
        28,
        8,
        8
    )

    glPopMatrix()


    # Right leg

    glPushMatrix()

    glTranslatef(
        7,
        0,
        -15
    )

    gluCylinder(
        gluNewQuadric(),
        5,
        5,
        28,
        8,
        8
    )

    glPopMatrix()


    # ========================================================
    # BODY
    #
    # Flashes gold briefly while the dash is active, and
    # flashes white briefly right after a melee swing.
    # ========================================================

    glPushMatrix()

    if dashTimeLeft > 0:

        glColor3f(
            0.95,
            0.8,
            0.15
        )

    elif attackEffectTimer > 0:

        glColor3f(
            0.9,
            0.9,
            0.95
        )

    else:

        glColor3f(
            0.1,
            0.3,
            0.85
        )

    glTranslatef(
        0,
        0,
        25
    )

    glScalef(
        25,
        17,
        35
    )

    glutSolidCube(1)

    glPopMatrix()


    # ========================================================
    # LEFT ARM
    # ========================================================

    glPushMatrix()

    glColor3f(
        0.15,
        0.35,
        0.9
    )

    glTranslatef(
        -18,
        0,
        32
    )

    glRotatef(
        -15,
        0,
        1,
        0
    )

    gluCylinder(
        gluNewQuadric(),
        4,
        4,
        30,
        8,
        8
    )

    glPopMatrix()


    # ========================================================
    # RIGHT ARM
    # ========================================================

    glPushMatrix()

    glTranslatef(
        18,
        0,
        32
    )

    glRotatef(
        15,
        0,
        1,
        0
    )

    gluCylinder(
        gluNewQuadric(),
        4,
        4,
        30,
        8,
        8
    )

    glPopMatrix()


    # ========================================================
    # HEAD
    # ========================================================

    glPushMatrix()

    glColor3f(
        0.85,
        0.55,
        0.35
    )

    glTranslatef(
        0,
        0,
        62
    )

    gluSphere(
        gluNewQuadric(),
        14,
        12,
        12
    )

    glPopMatrix()


    # ========================================================
    # HEAD BAND / HAIR
    # ========================================================

    glPushMatrix()

    glColor3f(
        0.05,
        0.05,
        0.05
    )

    glTranslatef(
        0,
        0,
        70
    )

    glScalef(
        1.0,
        1.0,
        0.35
    )

    gluSphere(
        gluNewQuadric(),
        14,
        10,
        10
    )

    glPopMatrix()


    glPopMatrix()


# ============================================================
# MELEE ATTACK EFFECT
# ============================================================

def drawAttackEffect():

    if attackEffectTimer <= 0:

        return

    glPushMatrix()

    glTranslatef(
        playerX,
        playerY,
        35
    )

    glColor3f(
        1.0,
        1.0,
        0.2
    )

    glPointSize(6)

    glBegin(
        GL_POINTS
    )

    steps = 14

    for i in range(steps):

        angle = (
            2 *
            math.pi *
            i
        ) / steps

        px = math.cos(angle) * ATTACK_RANGE
        py = math.sin(angle) * ATTACK_RANGE

        glVertex3f(
            px,
            py,
            0
        )

    glEnd()

    glPopMatrix()


# ============================================================
# SAPPHIRES
# ============================================================

def drawSapphires():

    for sapphire in sapphires:

        if sapphire["collected"]:

            continue

        bobOffset = math.sin(
            worldTime *
            3.0 +
            sapphire["x"]
        ) * 6.0

        spin = (
            worldTime *
            90.0
        ) % 360

        glPushMatrix()

        glTranslatef(
            sapphire["x"],
            sapphire["y"],
            sapphire["z"] + bobOffset
        )

        glRotatef(
            spin,
            0,
            0,
            1
        )

        # Blue gem

        glColor3f(
            0.0,
            0.2,
            1.0
        )

        glScalef(
            0.7,
            0.7,
            1.3
        )

        gluSphere(
            gluNewQuadric(),
            22,
            8,
            8
        )

        glPopMatrix()


# ============================================================
# ENEMIES
# ============================================================

def drawEnemies():

    for enemy in enemies:

        if enemy["health"] <= 0:

            continue

        glPushMatrix()

        glTranslatef(
            enemy["x"],
            enemy["y"],
            25
        )


        # Body

        glColor3f(
            0.55,
            0.05,
            0.05
        )

        glScalef(
            1.0,
            0.7,
            1.4
        )

        glutSolidCube(30)


        # Head

        glTranslatef(
            0,
            0,
            28
        )

        glColor3f(
            0.8,
            0.15,
            0.1
        )

        gluSphere(
            gluNewQuadric(),
            12,
            10,
            10
        )

        glPopMatrix()


# ============================================================
# ENEMY FIREBALLS
# ============================================================

def drawEnemyProjectiles():

    for projectile in enemyProjectiles:

        glPushMatrix()

        glTranslatef(
            projectile["x"],
            projectile["y"],
            35
        )

        glColor3f(
            1.0,
            0.35,
            0.0
        )

        gluSphere(
            gluNewQuadric(),
            8,
            8,
            8
        )

        glPopMatrix()


# ============================================================
# SPIKE PIT
# ============================================================

def drawSpikeTrap(
        trap):

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        3
    )


    # Pit base

    glColor3f(
        0.08,
        0.06,
        0.05
    )

    glScalef(
        1.8,
        1.8,
        0.15
    )

    glutSolidCube(40)

    glPopMatrix()


    # Spikes

    if trap["state"] == "ACTIVE":

        for dx in [-20, 0, 20]:

            for dy in [-20, 0, 20]:

                glPushMatrix()

                glTranslatef(
                    trap["x"] + dx,
                    trap["y"] + dy,
                    5
                )

                glColor3f(
                    0.75,
                    0.75,
                    0.75
                )

                gluCylinder(
                    gluNewQuadric(),
                    9,
                    0,
                    55,
                    8,
                    8
                )

                glPopMatrix()

    elif trap["state"] == "WARNING":

        glPushMatrix()

        glTranslatef(
            trap["x"],
            trap["y"],
            5
        )

        glColor3f(
            0.9,
            0.55,
            0.0
        )

        glutSolidCube(50)

        glPopMatrix()


# ============================================================
# FIRE ALTAR
# ============================================================

def drawFireTrap(
        trap):

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        10
    )

    # Stone base

    glColor3f(
        0.3,
        0.25,
        0.2
    )

    glScalef(
        1.4,
        1.4,
        0.5
    )

    glutSolidCube(40)

    glPopMatrix()


    if trap["state"] == "ACTIVE":

        # Main flame

        glPushMatrix()

        glTranslatef(
            trap["x"],
            trap["y"],
            55
        )

        glColor3f(
            1.0,
            0.15,
            0.0
        )

        gluSphere(
            gluNewQuadric(),
            28,
            10,
            10
        )

        glPopMatrix()


        # Flame tip

        glPushMatrix()

        glTranslatef(
            trap["x"],
            trap["y"],
            82
        )

        glColor3f(
            1.0,
            0.75,
            0.0
        )

        gluSphere(
            gluNewQuadric(),
            15,
            8,
            8
        )

        glPopMatrix()


    elif trap["state"] == "WARNING":

        glPushMatrix()

        glTranslatef(
            trap["x"],
            trap["y"],
            30
        )

        glColor3f(
            1.0,
            0.5,
            0.0
        )

        gluSphere(
            gluNewQuadric(),
            18,
            8,
            8
        )

        glPopMatrix()


# ============================================================
# SWINGING BLADE
# ============================================================

def drawBladeTrap(
        trap):

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        120
    )


    # Ceiling support

    glColor3f(
        0.25,
        0.25,
        0.25
    )

    glScalef(
        1.2,
        1.2,
        0.4
    )

    glutSolidCube(40)

    glPopMatrix()


    # Chain

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        75
    )

    glColor3f(
        0.1,
        0.1,
        0.1
    )

    gluCylinder(
        gluNewQuadric(),
        4,
        4,
        80,
        8,
        8
    )

    glPopMatrix()


    # Blade

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        30
    )

    glRotatef(
        bladeAngle,
        0,
        0,
        1
    )

    glColor3f(
        0.7,
        0.7,
        0.75
    )

    glScalef(
        1.0,
        0.18,
        0.12
    )

    glutSolidCube(100)

    glPopMatrix()


# ============================================================
# BOULDER
# ============================================================

def drawBoulderTrap(
        trap):

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        45
    )

    glColor3f(
        0.25,
        0.23,
        0.20
    )

    gluSphere(
        gluNewQuadric(),
        42,
        12,
        12
    )

    glPopMatrix()


# ============================================================
# PRESSURE PLATE
# ============================================================

def drawPressureTrap(
        trap):

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        5
    )


    if trap["state"] == "ACTIVE":

        glColor3f(
            0.8,
            0.05,
            0.05
        )

    else:

        glColor3f(
            0.25,
            0.25,
            0.25
        )


    glScalef(
        1.4,
        1.4,
        0.15
    )

    glutSolidCube(40)

    glPopMatrix()


    # Decorative center

    glPushMatrix()

    glTranslatef(
        trap["x"],
        trap["y"],
        12
    )

    glColor3f(
        0.65,
        0.55,
        0.1
    )

    gluCylinder(
        gluNewQuadric(),
        12,
        12,
        5,
        10,
        5
    )

    glPopMatrix()


# ============================================================
# DRAW ALL TRAPS
# ============================================================

def drawTraps():

    for trap in traps:

        if trap["type"] == "SPIKE":

            drawSpikeTrap(trap)

        elif trap["type"] == "FIRE":

            drawFireTrap(trap)

        elif trap["type"] == "BLADE":

            drawBladeTrap(trap)

        elif trap["type"] == "BOULDER":

            drawBoulderTrap(trap)

        elif trap["type"] == "PRESSURE":

            drawPressureTrap(trap)


# ============================================================
# FINAL DOOR
# ============================================================

def drawFinalDoor():

    glPushMatrix()

    if finalDoorOpen:

        doorZ = (
            100 +
            finalDoorProgress *
            180
        )

    else:

        doorZ = 100


    glTranslatef(
        finalDoorX,
        finalDoorY,
        doorZ
    )


    if finalDoorOpen:

        glColor3f(
            0.0,
            0.75,
            0.9
        )

    else:

        glColor3f(
            0.35,
            0.18,
            0.08
        )


    glScalef(
        160,
        35,
        200
    )

    glutSolidCube(1)

    glPopMatrix()


    # Door frame

    glPushMatrix()

    glTranslatef(
        -90,
        finalDoorY,
        100
    )

    glColor3f(
        0.45,
        0.28,
        0.12
    )

    glScalef(
        25,
        50,
        230
    )

    glutSolidCube(1)

    glPopMatrix()


    glPushMatrix()

    glTranslatef(
        90,
        finalDoorY,
        100
    )

    glColor3f(
        0.45,
        0.28,
        0.12
    )

    glScalef(
        25,
        50,
        230
    )

    glutSolidCube(1)

    glPopMatrix()


# ============================================================
# TEMPLE DECORATIONS
# ============================================================

def drawDecorations():

    positions = [

        (-440, -440),
        (440, -440),

        (-440, 440),
        (440, 440)

    ]


    for x, y in positions:

        glPushMatrix()

        glTranslatef(
            x,
            y,
            80
        )

        glColor3f(
            0.42,
            0.27,
            0.13
        )

        gluCylinder(
            gluNewQuadric(),
            22,
            22,
            160,
            10,
            10
        )

        glPopMatrix()


# ============================================================
# HUD
# ============================================================

def drawHUD():

    draw_text(
        20,
        770,
        "TEMPLE ESCAPE"
    )

    draw_text(
        20,
        735,
        "Health: " +
        str(playerHealth)
    )

    draw_text(
        20,
        705,
        "Score: " +
        str(score)
    )

    draw_text(
        20,
        675,
        "Time: " +
        str(int(gameTime))
    )

    draw_text(
        20,
        645,
        "Sapphires: " +
        str(sapphireCount) +
        " / " +
        str(totalSapphires)
    )


    if finalDoorOpen:

        draw_text(
            20,
            615,
            "FINAL DOOR: UNLOCKED"
        )

    else:

        draw_text(
            20,
            615,
            "FINAL DOOR: LOCKED"
        )


    draw_text(
        20,
        585,
        "Stamina: " +
        str(int(playerStamina))
    )

    if dashCooldown > 0:

        draw_text(
            20,
            555,
            "Dash: cooling down"
        )

    else:

        draw_text(
            20,
            555,
            "Dash: ready"
        )

    if comboCount > 1:

        draw_text(
            20,
            525,
            "COMBO x" +
            str(comboCount) +
            "!"
        )


    draw_text(
        730,
        770,
        "W/A/S/D = Move"
    )

    draw_text(
        730,
        740,
        "SPACE = Jump"
    )

    draw_text(
        730,
        710,
        "Q = Dash"
    )

    draw_text(
        730,
        680,
        "F = Attack"
    )

    draw_text(
        730,
        650,
        "V = Camera"
    )

    draw_text(
        730,
        620,
        "LEFT/RIGHT = Camera"
    )

    draw_text(
        730,
        590,
        "P = Pause"
    )

    draw_text(
        730,
        560,
        "R = Restart"
    )


# ============================================================
# TRAP WARNING
# ============================================================

def drawTrapWarning():

    for trap in traps:

        if trap["state"] == "WARNING":

            d = distance2D(
                playerX,
                playerY,
                trap["x"],
                trap["y"]
            )

            if d < 130:

                draw_text(
                    350,
                    100,
                    "WARNING! TRAP ACTIVATING!"
                )

                return


# ============================================================
# PAUSE SCREEN
# ============================================================

def drawPauseScreen():

    if not paused:

        return

    draw_text(
        420,
        430,
        "GAME PAUSED"
    )

    draw_text(
        350,
        395,
        "Press P to continue"
    )


# ============================================================
# GAME OVER
# ============================================================

def drawGameOverScreen():

    if gameState != "GAME_OVER":

        return

    draw_text(
        410,
        440,
        "GAME OVER"
    )

    draw_text(
        390,
        405,
        "Score: " +
        str(score)
    )

    draw_text(
        340,
        370,
        "Press R to restart"
    )


# ============================================================
# VICTORY
# ============================================================

def drawVictoryScreen():

    if gameState != "VICTORY":

        return

    draw_text(
        425,
        450,
        "YOU WIN!"
    )

    draw_text(
        325,
        415,
        "TEMPLE ESCAPE SUCCESSFUL"
    )

    draw_text(
        390,
        380,
        "Score: " +
        str(score)
    )

    draw_text(
        320,
        345,
        "Press R to play again"
    )


# ============================================================
# KEYBOARD
# ============================================================

def keyboardListener(
        key,
        x,
        y):

    global paused
    global cameraMode


    # --------------------------------------------------------
    # ESC
    # --------------------------------------------------------

    if key == b'\x1b':

        raise SystemExit


    # --------------------------------------------------------
    # RESTART
    # --------------------------------------------------------

    if key == b'r':

        resetGame()

        return


    # --------------------------------------------------------
    # PAUSE
    # --------------------------------------------------------

    if key == b'p':

        if gameState == "PLAYING":

            paused = not paused

        return


    # --------------------------------------------------------
    # CAMERA
    # --------------------------------------------------------

    if key == b'v':

        cameraMode += 1

        if cameraMode > 2:

            cameraMode = 0

        return


    # --------------------------------------------------------
    # JUMP
    # --------------------------------------------------------

    if key == b' ':

        jumpPlayer()

        return


    # --------------------------------------------------------
    # DASH
    # --------------------------------------------------------

    if key == b'q':

        dashPlayer()

        return


    # --------------------------------------------------------
    # MELEE ATTACK
    # --------------------------------------------------------

    if key == b'f':

        attackEnemies()

        return


    if gameState != "PLAYING":

        return

    if paused:

        return


    # --------------------------------------------------------
    # W
    # --------------------------------------------------------

    if key == b'w':

        movePlayer(
            0,
            MOVE_DISTANCE
        )


    # --------------------------------------------------------
    # S
    # --------------------------------------------------------

    elif key == b's':

        movePlayer(
            0,
            -MOVE_DISTANCE
        )


    # --------------------------------------------------------
    # A
    # --------------------------------------------------------

    elif key == b'a':

        movePlayer(
            -MOVE_DISTANCE,
            0
        )


    # --------------------------------------------------------
    # D
    # --------------------------------------------------------

    elif key == b'd':

        movePlayer(
            MOVE_DISTANCE,
            0
        )


# ============================================================
# SPECIAL KEYBOARD
# ============================================================

def specialKeyListener(
        key,
        x,
        y):

    global cameraAngle

    if key == GLUT_KEY_LEFT:

        cameraAngle -= 5

    elif key == GLUT_KEY_RIGHT:

        cameraAngle += 5


# ============================================================
# MOUSE
# ============================================================

def mouseListener(
        button,
        state,
        x,
        y):

    if (
        button ==
        GLUT_LEFT_BUTTON
        and
        state ==
        GLUT_DOWN
    ):

        attackEnemies()


    elif (
        button ==
        GLUT_RIGHT_BUTTON
        and
        state ==
        GLUT_DOWN
    ):

        dashPlayer()


# ============================================================
# GAME UPDATE
# ============================================================

def updateGame(
        dt):

    global damageCooldown
    global worldTime
    global playerStamina
    global dashTimeLeft
    global dashCooldown
    global attackCooldown
    global attackEffectTimer
    global comboTimer
    global comboCount
    global regenTimer
    global playerHealth


    if gameState != "PLAYING":

        return

    if paused:

        return


    # --------------------------------------------------------
    # World clock (drives sapphire animation)
    # --------------------------------------------------------

    worldTime += dt


    # --------------------------------------------------------
    # Damage cooldown
    # --------------------------------------------------------

    if damageCooldown > 0:

        damageCooldown -= dt

        if damageCooldown < 0:

            damageCooldown = 0


    # --------------------------------------------------------
    # Dash / stamina
    # --------------------------------------------------------

    if dashTimeLeft > 0:

        dashTimeLeft -= dt

        if dashTimeLeft < 0:

            dashTimeLeft = 0

    if dashCooldown > 0:

        dashCooldown -= dt

        if dashCooldown < 0:

            dashCooldown = 0

    if playerStamina < MAX_STAMINA:

        playerStamina += (
            STAMINA_REGEN_RATE *
            dt
        )

        if playerStamina > MAX_STAMINA:

            playerStamina = MAX_STAMINA


    # --------------------------------------------------------
    # Melee attack timers
    # --------------------------------------------------------

    if attackCooldown > 0:

        attackCooldown -= dt

        if attackCooldown < 0:

            attackCooldown = 0

    if attackEffectTimer > 0:

        attackEffectTimer -= dt

        if attackEffectTimer < 0:

            attackEffectTimer = 0


    # --------------------------------------------------------
    # Combo timer
    # --------------------------------------------------------

    if comboTimer > 0:

        comboTimer -= dt

        if comboTimer <= 0:

            comboTimer = 0

            comboCount = 0


    # --------------------------------------------------------
    # Player physics
    # --------------------------------------------------------

    updatePlayerPhysics(dt)


    # --------------------------------------------------------
    # Sapphires
    # --------------------------------------------------------

    updateSapphires()


    # --------------------------------------------------------
    # Door
    # --------------------------------------------------------

    updateFinalDoor(dt)


    # --------------------------------------------------------
    # Traps
    # --------------------------------------------------------

    updateTraps(dt)

    checkTrapDamage()


    # --------------------------------------------------------
    # Enemies
    # --------------------------------------------------------

    updateEnemies(dt)

    updateEnemyProjectiles(dt)


    # --------------------------------------------------------
    # Health regeneration (only kicks in a few seconds
    # after the last hit taken)
    # --------------------------------------------------------

    if damageCooldown <= 0 and 0 < playerHealth < 100:

        regenTimer += dt

        if regenTimer > REGEN_DELAY:

            playerHealth += (
                REGEN_RATE *
                dt
            )

            if playerHealth > 100:

                playerHealth = 100

    else:

        if damageCooldown > 0:

            regenTimer = 0.0


    # --------------------------------------------------------
    # Health
    # --------------------------------------------------------

    updateHealth()


    if gameState != "PLAYING":

        return


    # --------------------------------------------------------
    # Victory
    # --------------------------------------------------------

    updateVictory()


    if gameState != "PLAYING":

        return


    # --------------------------------------------------------
    # Timer
    # --------------------------------------------------------

    updateTimer(dt)


# ============================================================
# IDLE
# ============================================================

def idle():

    global lastTime

    currentTime = time.time()

    dt = (
        currentTime -
        lastTime
    )

    lastTime = currentTime


    if dt > 0.05:

        dt = 0.05


    updateGame(dt)

    glutPostRedisplay()


# ============================================================
# RESET GAME
# ============================================================

def resetGame():

    global playerX
    global playerY
    global playerZ

    global playerVelocityZ
    global onGround

    global playerHealth

    global sapphireCount
    global score

    global gameState
    global paused

    global gameTime

    global damageCooldown

    global finalDoorOpen
    global finalDoorProgress

    global cameraMode
    global cameraAngle

    global bladeAngle
    global boulderX
    global boulderDirection

    global playerStamina
    global dashTimeLeft
    global dashCooldown

    global attackCooldown
    global attackEffectTimer

    global comboCount
    global comboTimer

    global regenTimer

    global worldTime


    # --------------------------------------------------------
    # Player
    # --------------------------------------------------------

    playerX = 0
    playerY = -420
    playerZ = 25

    playerVelocityZ = 0

    onGround = True


    # --------------------------------------------------------
    # Game
    # --------------------------------------------------------

    playerHealth = 100

    sapphireCount = 0

    score = 0

    gameState = "PLAYING"

    paused = False

    gameTime = TOTAL_TIME


    # --------------------------------------------------------
    # Door
    # --------------------------------------------------------

    finalDoorOpen = False

    finalDoorProgress = 0


    # --------------------------------------------------------
    # Damage
    # --------------------------------------------------------

    damageCooldown = 0


    # --------------------------------------------------------
    # Camera
    # --------------------------------------------------------

    cameraMode = 0
    cameraAngle = 0


    # --------------------------------------------------------
    # Dash / stamina
    # --------------------------------------------------------

    playerStamina = MAX_STAMINA
    dashTimeLeft = 0.0
    dashCooldown = 0.0


    # --------------------------------------------------------
    # Melee attack
    # --------------------------------------------------------

    attackCooldown = 0.0
    attackEffectTimer = 0.0


    # --------------------------------------------------------
    # Combo
    # --------------------------------------------------------

    comboCount = 0
    comboTimer = 0.0


    # --------------------------------------------------------
    # Regen / world clock
    # --------------------------------------------------------

    regenTimer = 0.0
    worldTime = 0.0


    # --------------------------------------------------------
    # Sapphires
    # --------------------------------------------------------

    for sapphire in sapphires:

        sapphire["collected"] = False


    # --------------------------------------------------------
    # Traps
    # --------------------------------------------------------

    traps[0]["timer"] = 0
    traps[1]["timer"] = 1.5
    traps[2]["timer"] = 0
    traps[3]["timer"] = 0
    traps[4]["timer"] = 0
    traps[5]["timer"] = 0
    traps[6]["timer"] = 1


    traps[4]["x"] = 0


    bladeAngle = 0

    boulderX = -200

    boulderDirection = 1


    # --------------------------------------------------------
    # Enemy projectiles
    # --------------------------------------------------------

    enemyProjectiles.clear()


    # --------------------------------------------------------
    # Enemies
    # --------------------------------------------------------

    enemies[0]["x"] = -390
    enemies[0]["y"] = -20
    enemies[0]["health"] = 100
    enemies[0]["direction"] = 1
    enemies[0]["state"] = "PATROL"
    enemies[0]["attackTimer"] = 0


    enemies[1]["x"] = 390
    enemies[1]["y"] = -20
    enemies[1]["health"] = 100
    enemies[1]["direction"] = -1
    enemies[1]["state"] = "PATROL"
    enemies[1]["attackTimer"] = 0


    enemies[2]["x"] = 0
    enemies[2]["y"] = 390
    enemies[2]["health"] = 100
    enemies[2]["direction"] = 1
    enemies[2]["state"] = "PATROL"
    enemies[2]["attackTimer"] = 0


    print()
    print("====================================")
    print("          TEMPLE ESCAPE")
    print("====================================")
    print("Collect all 5 sapphires.")
    print("Avoid the temple traps - they speed")
    print("up the longer you take.")
    print("Fight back with F, or dash away")
    print("with Q when things get hot.")
    print("Chain sapphire pickups for combo")
    print("score bonuses.")
    print("Unlock the final door.")
    print("Enter the door to win!")
    print("====================================")


# ============================================================
# DRAW EVERYTHING
# ============================================================

def draw_shapes():

    drawFloor()

    drawWalls()

    drawDecorations()

    drawTraps()

    drawSapphires()

    drawEnemies()

    drawEnemyProjectiles()

    drawFinalDoor()

    drawPlayer()

    drawAttackEffect()


# ============================================================
# DISPLAY
# ============================================================

def showScreen():

    glClear(
        GL_COLOR_BUFFER_BIT |
        GL_DEPTH_BUFFER_BIT
    )

    glLoadIdentity()

    glViewport(
        0,
        0,
        WIDTH,
        HEIGHT
    )


    setupCamera()


    # --------------------------------------------------------
    # Original template point
    # --------------------------------------------------------

    glPointSize(20)

    glBegin(GL_POINTS)

    glVertex3f(
        -GRID_LENGTH,
        GRID_LENGTH,
        0
    )

    glEnd()


    # --------------------------------------------------------
    # Scene
    # --------------------------------------------------------

    draw_shapes()


    # --------------------------------------------------------
    # HUD
    # --------------------------------------------------------

    drawHUD()

    drawTrapWarning()

    drawPauseScreen()

    drawGameOverScreen()

    drawVictoryScreen()


    glutSwapBuffers()


# ============================================================
# MAIN
# ============================================================

def main():

    glutInit()

    glutInitDisplayMode(
        GLUT_DOUBLE |
        GLUT_RGB |
        GLUT_DEPTH
    )

    glutInitWindowSize(
        WIDTH,
        HEIGHT
    )

    glutInitWindowPosition(
        0,
        0
    )

    wind = glutCreateWindow(
        b"Temple Escape"
    )


    glutDisplayFunc(
        showScreen
    )

    glutKeyboardFunc(
        keyboardListener
    )

    glutSpecialFunc(
        specialKeyListener
    )

    glutMouseFunc(
        mouseListener
    )

    glutIdleFunc(
        idle
    )


    resetGame()

    glutMainLoop()


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    main()