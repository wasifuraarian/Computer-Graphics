from OpenGL.GL import * 
from OpenGL.GLUT import * 
from OpenGL.GLU import * 
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18
import math 
import random 

hero_x,hero_y,hero_z = 0,0,0
gun_angle = 0
hero_speed = 10
gun_rotation_speed = 5
bullet_x,bullet_y,bullet_z = [],[],[]
bullet_dx = []
bullet_dy = []
bullet_speed = 5
camera_rotation = 0
camera_height = 400
camera_radius = 400
first_person = False
life = 5
score = 0
missed_bullets = 0
game_over = False
villain_x = [250, -250, 300, -300, 0]
villain_y = [250, 250, -250, -250, 300]
villain_z = [0, 0, 0, 0, 0]
villain_scale = 1
villain_scale_change = 0.01
cheat_mode = False
auto_follow = False
cheat_fire_timer = 0
camera_gun_angle = 0
 
def main(): 
    glutInit() 
    glutInitDisplayMode(GLUT_DOUBLE |GLUT_RGB |GLUT_DEPTH) 
    glutInitWindowSize(1500, 1000) 
    glutInitWindowPosition(0, 0) 
    glutCreateWindow(b"kill em all!") 
    glEnable(GL_DEPTH_TEST) 
    glClearColor(0, 0, 0, 1) 
    glutDisplayFunc(display) 
    glutKeyboardFunc(keyboardListener)
    glutMouseFunc(mouseListener)
    glutSpecialFunc(specialKeyListener)
    glutIdleFunc(idle) 
    glutMainLoop() 
    
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1500, 0, 1000)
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
 
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(120, 1.5, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person == True:
        if cheat_mode == True and auto_follow == True:
            view_angle = gun_angle          
        elif cheat_mode == True:
            view_angle = camera_gun_angle 
        else:
             view_angle = gun_angle    
    
        angle = math.radians(view_angle)
        direction_x = math.sin(angle)
        direction_y = -math.cos(angle)

        camera_x = hero_x - direction_x * 10
        camera_y = hero_y - direction_y * 10
        camera_z = hero_z + 130

        look_x = camera_x + direction_x * 300
        look_y = camera_y + direction_y * 300
        look_z = camera_z

        gluLookAt(
            camera_x, camera_y, camera_z,
            look_x, look_y, look_z,
            0, 0, 1
        )
    else:
        camera_x = math.sin(math.radians(camera_rotation)) * camera_radius
        camera_y = math.cos(math.radians(camera_rotation)) * camera_radius
        camera_z = camera_height
        
        gluLookAt(
            camera_x, camera_y, camera_z,
            0, 0, 50,
            0, 0, 1
        )
        
def specialKeyListener(key, x, y):
    global camera_rotation, camera_height

    if key == GLUT_KEY_UP:
        camera_height += 20
        if camera_height > 1000:
            camera_height = 1000

    if key == GLUT_KEY_DOWN:
        camera_height -= 20
        if camera_height < 100:
            camera_height = 100

    if key == GLUT_KEY_LEFT:
        camera_rotation += 5

    if key == GLUT_KEY_RIGHT:
        camera_rotation -= 5
    
def idle():
    global bullet_x, bullet_y, bullet_z, bullet_dx, bullet_dy,missed_bullets, score, life, game_over
    global villain_x, villain_y, villain_scale, villain_scale_change, gun_angle, cheat_mode, cheat_fire_timer, auto_follow, camera_gun_angle

    if game_over == True:
        glutPostRedisplay()
        return

    # CHEAT MODE
    if cheat_mode == True:
        gun_angle += 2
        cheat_fire_timer += 1

        if cheat_fire_timer >= 8:
            #direction of gun
            direction_x = math.sin(math.radians(gun_angle))
            direction_y = -math.cos(math.radians(gun_angle))

            for j in range(5):
                enemy_x = villain_x[j] - hero_x
                enemy_y = villain_y[j] - hero_y
                distance = math.sqrt(enemy_x * enemy_x +enemy_y * enemy_y) 

                if distance > 0:
                    enemy_direction_x = enemy_x / distance
                    enemy_direction_y = enemy_y / distance
                    dot_product = (direction_x * enemy_direction_x +direction_y * enemy_direction_y) #-1 to 1

                    if dot_product > 0.998:
                        #bullet starts 100 units in front of the hero.
                        start_x = hero_x + direction_x * 100
                        start_y = hero_y + direction_y * 100
                        start_z = 90
                        bullet_x.append(start_x)
                        bullet_y.append(start_y)
                        bullet_z.append(start_z)
                        bullet_dx.append(direction_x)
                        bullet_dy.append(direction_y)
                        cheat_fire_timer = 0
                        print("Player Bullet Fired!")
                        break

    i = 0
    while i < len(bullet_x):
        #Move bullet
        bullet_x[i] += bullet_dx[i] * bullet_speed
        bullet_y[i] += bullet_dy[i] * bullet_speed
        hit_enemy = False

        # BULLET HITS ENEMY
        for j in range(5):
            distance_x = bullet_x[i] - villain_x[j]
            distance_y = bullet_y[i] - villain_y[j]
            distance = math.sqrt(distance_x * distance_x +distance_y * distance_y)

            if distance <= 50:
                score += 1
                villain_x[j] = random.randint(-500, 500)
                villain_y[j] = random.randint(-500, 500)
                bullet_x.pop(i)
                bullet_y.pop(i)
                bullet_z.pop(i)
                bullet_dx.pop(i)
                bullet_dy.pop(i)
                hit_enemy = True
                break

        if hit_enemy == True:
            continue
        
        if (bullet_x[i] > 650 or bullet_x[i] < -650 or bullet_y[i] > 650 or bullet_y[i] < -650):
            missed_bullets += 1
            print(f"Bullet missed: {missed_bullets}")
            bullet_x.pop(i)
            bullet_y.pop(i)
            bullet_z.pop(i)
            bullet_dx.pop(i)
            bullet_dy.pop(i)

            if missed_bullets >= 10:
                game_over = True

            continue

        i += 1 
        
    villain_scale += villain_scale_change

    if villain_scale >= 1.3:
        villain_scale_change = -0.01

    if villain_scale <= 0.7:
        villain_scale_change = 0.01

    # ENEMIES MOVE TOWARD PLAYER
    for i in range(5):
        enemy_x = hero_x - villain_x[i]
        enemy_y = hero_y - villain_y[i]
        distance = math.sqrt(enemy_x * enemy_x +enemy_y * enemy_y)

        if distance > 0:
            villain_x[i] += (enemy_x / distance) * 0.25
            villain_y[i] += (enemy_y / distance) * 0.25

        # ENEMY TOUCHES PLAYER
        if distance <= 70:
            life -= 1
            print(f"Remaining Player Life: {life}")  
            villain_x[i] = random.randint(-500, 500)
            villain_y[i] = random.randint(-500, 500)

            if life <= 0:
                life = 0
                game_over = True

    glutPostRedisplay()
    
def keyboardListener(key, x, y):
    global hero_x, hero_y, gun_angle,life, score, missed_bullets, game_over,bullet_x, bullet_y, bullet_z
    global bullet_dx, bullet_dy, cheat_mode,auto_follow

    if key == b'r':
        if game_over == True:
            hero_x = 0
            hero_y = 0
            gun_angle = 0
            life = 5
            score = 0
            missed_bullets = 0
            cheat_mode = False
            game_over = False
            bullet_x = []
            bullet_y = []
            bullet_z = []
            bullet_dx = []
            bullet_dy = []
        return

    if game_over == True:
        return

    # CHEAT MODE
    if key == b'c':
        if cheat_mode == False:
            cheat_mode = True
        else:
            cheat_mode = False

    if key == b'w':

        new_x = hero_x + math.sin(math.radians(gun_angle)) * hero_speed
        new_y = hero_y - math.cos(math.radians(gun_angle)) * hero_speed

        if -520 <= new_x <= 520 and -520 <= new_y <= 520:
            hero_x = new_x
            hero_y = new_y

    if key == b's':

        new_x = hero_x - math.sin(math.radians(gun_angle)) * hero_speed
        new_y = hero_y + math.cos(math.radians(gun_angle)) * hero_speed

        if -520 <= new_x <= 520 and -520 <= new_y <= 520:
            hero_x = new_x
            hero_y = new_y

    if key == b'a':
        gun_angle += gun_rotation_speed

    if key == b'd':
        gun_angle -= gun_rotation_speed
        
    if key == b'v':
        if cheat_mode == True and first_person == True:
            auto_follow = not auto_follow
        
def mouseListener(button, state, x, y):
    global bullet_x, bullet_y, bullet_z,bullet_dx, bullet_dy,first_person

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if game_over == True:
            return

        direction_x = math.sin(math.radians(gun_angle))
        direction_y = -math.cos(math.radians(gun_angle))
        start_x = hero_x + direction_x * 100
        start_y = hero_y + direction_y * 100
        start_z = 90
        bullet_x.append(start_x)
        bullet_y.append(start_y)
        bullet_z.append(start_z)
        bullet_dx.append(direction_x)
        bullet_dy.append(direction_y)
        print("Player Bullet Fired!")

    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if first_person == False:
            first_person = True
        else:
            first_person = False
 
def display(): 
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT) 
    glLoadIdentity()
    glViewport(0, 0, 1500, 1000) 
    setupCamera() 
    drawScene() 
    
    if game_over == True:
        draw_text(40, 940, f"Game is Over. Your Score is {score}.")
        draw_text(40, 910, f"Press 'R' to RESTART the Game.")
        
    if game_over == False:
        draw_text(40, 940, f"Player Life Remaining: {life}")
        draw_text(40, 910, f"Game Score: {score}")
        draw_text(40, 880, f"Player Bullet Missed: {missed_bullets}")
        
    glutSwapBuffers() 
 
def drawScene():
    glPushMatrix()
    tile = 50
    for row in range(24):
        for col in range(24):
            x = -600 + col * tile
            y = -600 + row * tile
            if (row + col) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.65, 0.45, 0.95)

            glBegin(GL_QUADS)
            glVertex3f(x, y, 0)
            glVertex3f(x + tile, y, 0)
            glVertex3f(x + tile, y + tile, 0)
            glVertex3f(x, y + tile, 0)
            glEnd()

    glColor3f(0, 1, 0)
    glBegin(GL_QUADS)
    glVertex3f(-600, -600, 0)
    glVertex3f(-600, 600, 0)
    glVertex3f(-600, 600, 100)
    glVertex3f(-600, -600, 100)
    glEnd()
    glColor3f(0, 0, 1)
    glBegin(GL_QUADS)
    glVertex3f(600, -600, 0)
    glVertex3f(600, 600, 0)
    glVertex3f(600, 600, 100)
    glVertex3f(600, -600, 100)
    glEnd()
    glColor3f(0, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-600, -600, 0)
    glVertex3f(600, -600, 0)
    glVertex3f(600, -600, 100)
    glVertex3f(-600, -600, 100)
    glEnd()
    glColor3f(1, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-600, 600, 0)
    glVertex3f(600, 600, 0)
    glVertex3f(600, 600, 100)
    glVertex3f(-600, 600, 100)
    glEnd()
    glPopMatrix()
    
    # HERO
    glPushMatrix()
    glTranslatef(hero_x, hero_y, hero_z)

    if game_over == True:
        glRotatef(-90, 1, 0, 0)
    else:
        glRotatef(gun_angle, 0, 0, 1)

    glScalef(0.8, 0.8, 0.8)
    glColor3f(0, 0, 1)
    glPushMatrix()
    glTranslatef(20, 0, 0)
    gluCylinder(gluNewQuadric(), 9, 15, 60, 4, 100)
    glPopMatrix()
    glColor3f(0, 0, 1)
    glPushMatrix()
    glTranslatef(-20, 0, 0)
    gluCylinder(gluNewQuadric(), 9, 15, 60, 4, 100)
    glPopMatrix()
    glColor3f(0.4, 0.5, 0.25)
    glPushMatrix()
    glTranslatef(0, 0, 50)
    glutSolidCube(50)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, 80)
    glutSolidCube(50)
    glPopMatrix()
    glColor3f(0.76, 0.73, 0.72) 
    glPushMatrix() 
    glTranslatef(0, 0, 90) 
    glRotatef(90, 1, 0, 0) 
    gluCylinder(gluNewQuadric(), 15, 1, 150, 100, 800) 
    glPopMatrix() 
    glColor3f(1, 0.92, 0.83) 
    glPushMatrix() 
    glTranslatef(-30, -10, 90) 
    glRotatef(90, 1, 0, 0) 
    gluCylinder(gluNewQuadric(), 15, 5, 80, 50, 50) 
    glPopMatrix() 
    glColor3f(1, 0.92, 0.83) 
    glPushMatrix() 
    glTranslatef(30, -10, 90) 
    glRotatef(90, 1, 0, 0) 
    gluCylinder(gluNewQuadric(), 15, 5, 80, 50, 50) 
    glPopMatrix() 
    glColor3f(0, 0, 0) 
    glPushMatrix() 
    glTranslatef(0, 0, 120) 
    gluSphere(gluNewQuadric(), 20, 50, 50) 
    glPopMatrix()
    glPopMatrix()
    
    # VILLAINS
    for i in range(5):
        glPushMatrix()
        glTranslatef(villain_x[i], villain_y[i], villain_z[i])
        glScalef(villain_scale, villain_scale, villain_scale)
        glColor3f(1, 0, 0)
        glPushMatrix()
        glTranslatef(0, 0, 45)
        gluSphere(gluNewQuadric(), 25, 50, 50)
        glPopMatrix()
        glColor3f(0, 0, 0)
        glPushMatrix()
        glTranslatef(0, 0, 75)
        gluSphere(gluNewQuadric(), 10, 50, 50)
        glPopMatrix()
        glPopMatrix()
    
    # BULLETS
    glColor3f(1, 0, 0)
    for i in range(len(bullet_x)):
        glPushMatrix()
        glTranslatef(bullet_x[i], bullet_y[i],bullet_z[i])
        glutSolidCube(8)
        glPopMatrix()
 
if __name__ == "__main__": 
    main()