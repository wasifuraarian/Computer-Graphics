from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

WINDOW_WIDTH = 1500
WINDOW_HEIGHT = 1000
flag = True
points = []
ball_speed = 0.5
blink = False
visibility = True
blink_count = 0


def convert_coordinate(x, y):
    a = x - WINDOW_WIDTH / 2
    b = WINDOW_HEIGHT / 2 - y
    return a, b


def draw_point(x, y):
    glPointSize(10)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()


def mouse_listener(button, state, x, y):
    global blink,visibility,blink_count

    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        x, y = convert_coordinate(x, y)
        
        x_axis = random.choice([1,-1])
        y_axis = random.choice([-1,1])
        r = random.random()
        g = random.random()
        b = random.random()

        points.append([r, g, b, x, y, x_axis, y_axis,])
        
    elif button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        blink = not blink
 
    glutPostRedisplay()


def setup_projection():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-750, 750, -500, 500, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    

def display():
    glClear(GL_COLOR_BUFFER_BIT)

    for p in points:
        if not blink or visibility:
            glColor3f(p[0], p[1], p[2])
            draw_point(p[3], p[4])

    glutSwapBuffers()


def animate():
    global blink_count, visibility
    
    if(flag):
     for j in points:
        x = j[3]
        y = j[4]
        dx = j[5]
        dy = j[6]

        x += dx * ball_speed
        y += dy * ball_speed

        if x >= 750 or x <= -750:
            dx = -dx

        if y >= 500 or y <= -500:
            dy = -dy

        j[3] = x
        j[4] = y
        j[5] = dx
        j[6] = dy
        
    if blink:
        blink_count += 1
        if blink_count >= 1000:
            visibility = not visibility
            blink_count = 0
          
    glutPostRedisplay()
    
def special_key_listener(key, x, y):
    global ball_speed
    if key == GLUT_KEY_UP:
        ball_speed = min(0.9,ball_speed*1.25) 
    elif key == GLUT_KEY_DOWN:
        ball_speed = max(0.01,ball_speed/1.25)
    glutPostRedisplay()
    
    
def keyboard_listener(key, x, y):
    global flag

    if key == b' ' and flag == True:
        flag = False

    elif key == b' ' and flag == False:
        flag = True

    glutPostRedisplay()
    

def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Magic Box")
    glClearColor(0, 0, 0, 1)
    setup_projection()
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutMouseFunc(mouse_listener)
    glutSpecialFunc(special_key_listener)
    glutKeyboardFunc(keyboard_listener)
    glutMainLoop()


if __name__ == "__main__":
    main()