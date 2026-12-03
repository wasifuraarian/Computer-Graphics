from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
WIDTH = 500
HEIGHT = 800
baskPos = 195
paused = False
diamondX = random.randint(20, WIDTH - 20)
diamondY = HEIGHT-40
diamondSpeed = 0.15
score = 0
gameOver = False
cheatMode = False
diamondColor = (random.random(),random.random(),random.random())

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(500, 700)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Diamond Collector")
    setup_projection()
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)
    glutKeyboardFunc(keyboard_listener)
    glutMainLoop()
    
def setup_projection():
    glViewport(0, 0, WIDTH, HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, WIDTH, 0, HEIGHT, 0, 1)
    glMatrixMode(GL_MODELVIEW)
    
def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()
    drawScene()
    glutSwapBuffers()
    
def drawScene():
    # Back Arrow 
    glColor3f(0.0, 1.0, 1.0)
    drawByMpl(30, 760, 70, 760)     
    drawByMpl(30, 760, 45, 775)     
    drawByMpl(30, 760, 45, 745)     

    # Pause Button 
    glColor3f(1.0, 1.0, 0.0)
    if paused:
        # Play icon
        drawByMpl(245, 740, 245, 780)
        drawByMpl(245, 780, 270, 760)
        drawByMpl(270, 760, 245, 740)
    else:
        # Pause icon
        drawByMpl(245, 740, 245, 780)
        drawByMpl(260, 740, 260, 780)

    # Close Button
    glColor3f(1.0, 0.0, 0.0)
    drawByMpl(440, 745, 470, 775)
    drawByMpl(440, 775, 470, 745)

    # Falling Diamond
    if not gameOver:
        glColor3f(diamondColor[0],diamondColor[1],diamondColor[2])
        drawByMpl(diamondX, diamondY+15, diamondX+10, diamondY)
        drawByMpl(diamondX+10, diamondY, diamondX, diamondY-15)
        drawByMpl(diamondX, diamondY-15, diamondX-10, diamondY)
        drawByMpl(diamondX-10, diamondY, diamondX, diamondY+15)

    # Basket
    if gameOver:
        glColor3f(1,0,0)
    else:
        glColor3f(1,1,1)
    drawByMpl(baskPos, 20, baskPos+ 110, 20)
    drawByMpl(baskPos + 15, 0, baskPos + 95, 0)
    drawByMpl(baskPos, 20, baskPos+ 15, 0)
    drawByMpl(baskPos + 110, 20, baskPos + 95, 0)      
    
def zoneFinder(x1,y1,x2,y2):
    dx = x2 - x1
    dy = y2 - y1
    
    if dx >= 0 and dy >= 0 :
        if abs(dx)>abs(dy):
            zone = 0 
        else:
            zone = 1
    elif dx >=0 and dy<=0:
        if abs(dx)>abs(dy):
            zone = 7 
        else:
            zone = 6
    elif dx <=0 and dy>=0:
        if abs(dx)>abs(dy):
            zone = 3 
        else:
            zone = 2
    elif dx <= 0 and dy<=0:
        if abs(dx)>abs(dy):
            zone = 4 
        else:
            zone = 5
                       
    return zone

def convertAnyToZero(prev_zone, x, y):
    axis=(
        (x, y),
        (y, x),
        (y, -x),
        (-x, y),
        (-x, -y),
        (-y, -x),
        (-y, x),
        (x, -y)
    )
    return axis[prev_zone]

def drawByMpl(x0, y0, x1, y1):
    
    zone = zoneFinder(x0, y0, x1, y1)
    x0, y0 = convertAnyToZero(zone, x0, y0)
    x1, y1 = convertAnyToZero(zone, x1, y1)

    dx = x1 - x0
    dy = y1 - y0
    d = 2*dy - dx
    dE = 2*dy
    dNE = 2*(dy - dx)

    glPointSize(2)
    glBegin(GL_POINTS)

    while x0 <= x1:
        x, y = zeroToOriginal(zone, x0, y0)
        glVertex2f(x, y)
        x0 += 1
        if d < 0:
            d += dE
        else:
            y0 += 1
            d += dNE
    glEnd()

def zeroToOriginal(new_zone, x, y):
    axis=(
        (x, y),
        (y, x),
        (-y, x),
        (-x, y),
        (-x, -y),
        (-y, -x),
        (y, -x),
        (x, -y)
    )
    return axis[new_zone]

def animate():
    global diamondX, diamondY, score, diamondColor, diamondSpeed, gameOver, baskPos, cheatMode
    
    if gameOver or paused:
        return

    # Cheat Mode
    if cheatMode:
        basketCenter = baskPos+ 55
        step = 4
        
        if basketCenter < diamondX:
            baskPos += min(step, diamondX - basketCenter)

        elif basketCenter > diamondX:
            baskPos -= min(step, basketCenter - diamondX)
        
        if baskPos < 0:
            baskPos = 0

        elif baskPos + 110 > WIDTH:
            baskPos = WIDTH - 110

    diamondY -= diamondSpeed

    # Checking if diamond reached basket ; diamond - 15 is diamond bottom
    if diamondY - 15 <= 20: #20 is basket top
        if (diamondX + 10 >= baskPos) and (diamondX - 10 <= baskPos + 110): #diamond width is 20
            score += 1
            print("Score:", score)
            diamondX = random.randint(20, WIDTH - 20)
            diamondY = HEIGHT - 40
            diamondColor = (random.random(), random.random(),random.random())
            diamondSpeed += 0.02
        else:
            gameOver = True
            print("Game Over")
            print("Final Score:", score)

    glutPostRedisplay()
    
def mouse_listener(button, state, x, y):
    global score, diamondSpeed, diamondX, diamondY,diamondColor,baskPos, gameOver, paused

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        y = HEIGHT - y
        if 20 <= x <= 70 and 740 <= y <= 780:
            print("Starting Over")
            score = 0
            diamondSpeed = 0.15
            gameOver = False
            baskPos = 195
            diamondX = random.randint(20, WIDTH - 20)
            diamondY = HEIGHT-40
            diamondColor = (random.random(),random.random(),random.random())
    
        elif 235 <= x <= 270 and 740 <= y <= 780:
            paused = not paused
            
        elif 440 <= x <= 470 and 745 <= y <= 775:
            print("Goodbye")
            print("Final Score:", score)
            glutLeaveMainLoop()

    glutPostRedisplay()

def keyboard_listener(key, x, y):
    global cheatMode
    if key == b'c':
        cheatMode = not cheatMode
        
def special_key_listener(key, x, y):
    global baskPos
    step = 20
    
    if gameOver or paused or cheatMode:
        return

    if key == GLUT_KEY_LEFT:
        baskPos -= step
        if baskPos < 0:
            baskPos= 0

    elif key == GLUT_KEY_RIGHT:
        baskPos += step
        if baskPos+ 110 > WIDTH:
            baskPos = WIDTH - 110

    glutPostRedisplay()

if __name__ == "__main__":
    main()