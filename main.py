from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GL import *

from Objeto3D import *
from Morpher import build_vertex_map_nearest

# --------- Globais ---------
objA: Objeto3D = None
objB: Objeto3D = None

trisA_idx = []   # [(i0,i1,i2), ...]
vertex_map_A_to_B = []  # len = len(objA.vertices); para cada i de A, alvo j em B

winLeft = None
winRight = None
winMorph = None

nFrames = 120
curFrame = 0
playing = False

eye = [0.0, 0.3, 2.2]
center = [0.0, 0.0, 0.0]
up = [0.0, 1.0, 0.0]

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    ambient  = [0.2, 0.2, 0.2, 1.0]
    diffuse  = [0.8, 0.8, 0.8, 1.0]
    specular = [0.2, 0.2, 0.2, 1.0]
    position = [2.0, 4.0, 2.0, 1.0]
    glLightfv(GL_LIGHT0, GL_AMBIENT,  ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE,  diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, specular)
    glLightfv(GL_LIGHT0, GL_POSITION, position)

    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [0.1,0.1,0.1,1.0])
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 16.0)

def draw_floor():
    glDisable(GL_LIGHTING)
    glColor3f(0.85, 0.85, 0.9)
    glBegin(GL_QUADS)
    s = 1.5
    glVertex3f(-s, -0.7, -s)
    glVertex3f( s, -0.7, -s)
    glVertex3f( s, -0.7,  s)
    glVertex3f(-s, -0.7,  s)
    glEnd()
    glEnable(GL_LIGHTING)

def set_camera(w, h):
    if h == 0: h = 1
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60.0, float(w)/float(h), 0.05, 50.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(eye[0], eye[1], eye[2], center[0], center[1], center[2], up[0], up[1], up[2])

def init_common():
    glClearColor(0.5, 0.5, 0.9, 1.0)
    glClearDepth(1.0)
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LESS)
    glShadeModel(GL_SMOOTH)
    setup_lighting()

# ---------- Preparação do Morph ----------
def preprocess_morph():
    global trisA_idx, vertex_map_A_to_B
    trisA_idx = objA.triangulated_faces()
    # Mapa de vértice: para cada vértice de A, alvo mais próximo em B
    vertex_map_A_to_B = build_vertex_map_nearest(objA.vertices, objB.vertices)

# ---------- Displays ----------
def display_left():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    draw_floor()
    glColor3f(0.7, 0.7, 0.75)
    objA.Desenha()
    glutSwapBuffers()

def display_right():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    draw_floor()
    glColor3f(0.7, 0.7, 0.75)
    objB.Desenha()
    glutSwapBuffers()

def display_morph():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    draw_floor()

    # t em [0,1]
    tf = 0.0 if nFrames < 2 else float(curFrame) / float(nFrames-1)

    glColor3f(0.34, 0.34, 0.34)
    glBegin(GL_TRIANGLES)
    for (i0,i1,i2) in trisA_idx:
        # Vértices origem (A)
        a0 = objA.vertices[i0]
        a1 = objA.vertices[i1]
        a2 = objA.vertices[i2]
        # Alvos (B) por mapa de vértices
        j0 = vertex_map_A_to_B[i0]
        j1 = vertex_map_A_to_B[i1]
        j2 = vertex_map_A_to_B[i2]
        b0 = objB.vertices[j0]
        b1 = objB.vertices[j1]
        b2 = objB.vertices[j2]
        # Interpola cada vértice individualmente: (1-t)A + tB
        v0 = Ponto((1-tf)*a0.x + tf*b0.x, (1-tf)*a0.y + tf*b0.y, (1-tf)*a0.z + tf*b0.z)
        v1 = Ponto((1-tf)*a1.x + tf*b1.x, (1-tf)*a1.y + tf*b1.y, (1-tf)*a1.z + tf*b1.z)
        v2 = Ponto((1-tf)*a2.x + tf*b2.x, (1-tf)*a2.y + tf*b2.y, (1-tf)*a2.z + tf*b2.z)
        glVertex3f(v0.x, v0.y, v0.z)
        glVertex3f(v1.x, v1.y, v1.z)
        glVertex3f(v2.x, v2.y, v2.z)
    glEnd()

    glutSwapBuffers()

# ---------- Reshape / Keyboard ----------
def reshape_common(w, h):
    set_camera(w, h)

def keyboard_common(key, x, y):
    global playing, curFrame, nFrames
    if isinstance(key, bytes):
        key = key.decode('utf-8', errors='ignore')
    if key == ' ':
        playing = not playing
        glutIdleFunc(idle if playing else None)
    elif key in ('r','R'):
        curFrame = 0
        glutPostRedisplay()
    elif key == '+':
        nFrames = max(2, nFrames + 10)
        curFrame = min(curFrame, nFrames-1)
        glutPostRedisplay()
    elif key == '-':
        nFrames = max(2, nFrames - 10)
        curFrame = min(curFrame, nFrames-1)
        glutPostRedisplay()
    elif key == '\x1b':
        sys.exit(0)

# ---------- Idle ----------
def idle():
    global curFrame, playing
    curFrame += 1
    if curFrame >= nFrames:
        curFrame = nFrames - 1   # fixa no último frame
        playing = False
        glutIdleFunc(None)       # pausa automático
    glutSetWindow(winMorph)
    glutPostRedisplay()

# ---------- Init / Main ----------
def init_and_load():
    global objA, objB
    objA = Objeto3D()
    objB = Objeto3D()
    objA.LoadFile("Human_Head.obj")
    objB.LoadFile("easy1.obj")
    objA.normalize_unit_and_center()
    objB.normalize_unit_and_center()
    objA.rotation = (0, 1, 0, 0)
    objB.rotation = (0, 1, 0, 0)
    preprocess_morph()

def create_windows():
    global winLeft, winRight, winMorph

    glutInitWindowSize(480, 480)
    glutInitWindowPosition(20, 40)
    winLeft = glutCreateWindow(b"Objeto A")
    init_common()
    glutDisplayFunc(display_left)
    glutReshapeFunc(reshape_common)
    glutKeyboardFunc(keyboard_common)

    glutInitWindowSize(480, 480)
    glutInitWindowPosition(520, 40)
    winRight = glutCreateWindow(b"Objeto B")
    init_common()
    glutDisplayFunc(display_right)
    glutReshapeFunc(reshape_common)
    glutKeyboardFunc(keyboard_common)

    glutInitWindowSize(500, 520)
    glutInitWindowPosition(260, 560)
    winMorph = glutCreateWindow(b"Morph")
    init_common()
    glutDisplayFunc(display_morph)
    glutReshapeFunc(reshape_common)
    glutKeyboardFunc(keyboard_common)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA | GLUT_DEPTH)
    init_and_load()
    create_windows()
    glutMainLoop()

if __name__ == "__main__":
    main()