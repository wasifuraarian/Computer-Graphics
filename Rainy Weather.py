#task 1
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

x, y = 500, 250
NUM_RAIN = 30
rain_dir = 0
col = 0

rain = []
for i in range(NUM_RAIN):
    rain.append([random.randint(0, 1000), random.randint(0, 500)])

def draw_tree(x, y):
    glBegin(GL_TRIANGLES)
    glColor3f(0.0, 0.7, 0.0)
    glVertex2f(x, y + 60)
    glVertex2f(x - 30, y)
    glVertex2f(x + 30, y)
    glEnd()

def draw_rain():
    glColor3f(0.6, 0.8, 0.9)
    glBegin(GL_LINES)

    for x, y in rain:
        glVertex2f(x, y)
        rain_angle = x + rain_dir
        rain_size = y - 40
        glVertex2f(rain_angle, rain_size)

    glEnd()

def draw_points(x, y):
    # SKY
    global col
    glBegin(GL_TRIANGLES)
    glColor3f(col, col, col)
    glVertex2f(1000, 500)
    glVertex2f(0, 500)
    glVertex2f(0, 300)
    glVertex2f(1000, 500)
    glVertex2f(0, 300)
    glVertex2f(1000, 300)
    glEnd()

    # GROUND
    glBegin(GL_TRIANGLES)
    glColor3f(0.5, 0.4, 0.1)
    glVertex2f(0, 0)
    glVertex2f(0, 370)
    glVertex2f(1000, 370)
    glVertex2f(1000, 370)
    glVertex2f(1000, 0)
    glVertex2f(0, 0)
    glEnd()

    # TREES
    for i in range(0, 1050, 60):
     draw_tree(i, 300)

    # ROOF
    glBegin(GL_TRIANGLES)
    glColor3f(0.0, 0.0, 0.55)
    glVertex2f(300, 300)
    glVertex2f(650, 300)
    glVertex2f(470, 400)
    glEnd()

    # HOUSE
    glBegin(GL_TRIANGLES)
    glColor3f(1.0, 0.99, 0.82)
    glVertex2f(330, 300)
    glVertex2f(330, 200)
    glVertex2f(605, 200)
    glVertex2f(330, 300)
    glVertex2f(605, 200)
    glVertex2f(605, 300)
    glEnd()

    # WINDOWS
    glBegin(GL_TRIANGLES)
    glColor3f(0.2, 0.6, 1.0)
    glVertex2f(360, 290)
    glVertex2f(360, 240)
    glVertex2f(410, 240)
    glVertex2f(360, 290)
    glVertex2f(410, 240)
    glVertex2f(410, 290)
    glVertex2f(525, 290)
    glVertex2f(525, 240)
    glVertex2f(575, 240)
    glVertex2f(525, 290)
    glVertex2f(575, 240)
    glVertex2f(575, 290)
    glEnd()

    # DOOR
    glBegin(GL_TRIANGLES)
    glColor3f(0.2, 0.5, 0.9)
    glVertex2f(445, 280)
    glVertex2f(445, 200)
    glVertex2f(495, 200)
    glVertex2f(445, 280)
    glVertex2f(495, 200)
    glVertex2f(495, 280)
    glEnd()

    # WINDOW LINES
    glBegin(GL_LINES)
    glColor3f(0, 0, 0)
    glVertex2f(385, 240)
    glVertex2f(385, 290)
    glVertex2f(360, 265)
    glVertex2f(410, 265)
    glVertex2f(550, 240)
    glVertex2f(550, 290)
    glVertex2f(525, 265)
    glVertex2f(575, 265)
    glEnd()

    # DOOR LOCK
    glPointSize(5)
    glBegin(GL_POINTS)
    glColor3f(0, 0, 0)
    glVertex2f(485, 240)
    glEnd()
    draw_rain()

def setup_projection():
    glViewport(0, 0, 1000, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, 1000, 0, 500, 0, 1)
    glMatrixMode(GL_MODELVIEW)

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    draw_points(x, y)
    glutSwapBuffers()

def animate():
    for drop in rain:
        drop[0] = random.randint(0,1000)
        drop[1] = (drop[1]-6) % 500

    glutPostRedisplay()
    
def special_key_listener(key, x, y):
    global rain_dir

    if key == GLUT_KEY_LEFT:
        rain_dir = max(-40, rain_dir - 5)

    elif key == GLUT_KEY_RIGHT:
        rain_dir = min(40, rain_dir + 5)

    glutPostRedisplay()
                       
def keyboard_listener(key, x, y):
    global col
    if key == b'd':
        col = min(1.0, col + 0.05)
        
    elif key == b'n':
        col = max(0.0, col - 0.05)

    glutPostRedisplay()
        
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(1000, 500)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Rainy Weather")
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutSpecialFunc(special_key_listener)
    glutKeyboardFunc(keyboard_listener)
    glutMainLoop()

if __name__ == "__main__":
    main()
    