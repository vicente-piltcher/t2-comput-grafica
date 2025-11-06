from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GL import *
from math import sin, cos, radians

from Objeto3D import *
from Morpher import pair_faces_by_centroid, interpolate_triangles

# --------- Globais do app ---------
# Objetos
objA: Objeto3D = None
objB: Objeto3D = None

# Triângulos (índices) e como pontos
trisA_idx = []   # [(i0,i1,i2), ...]
trisB_idx = []   # [(i0,i1,i2), ...]

trisA_pts = []   # [ (Ponto,Ponto,Ponto), ... ]
trisB_pts = []   # [ (Ponto,Ponto,Ponto), ... ]

# Associação de faces (por centróide)
pairAB = []      # pairAB[i] = j (tri i de A corresponde a tri j de B)

# Janela
winLeft = None
winRight = None
winMorph = None

# Animação
nFrames = 120
curFrame = 0
playing = False

# Câmera simples
eye = [0.0, 0.3, 2.2]
center = [0.0, 0.0, 0.0]
up = [0.0, 1.0, 0.0]

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    # Luz branca suave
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
    # Piso simples quadriculado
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
    gluLookAt(eye[0], eye[1], eye[2],
              center[0], center[1], center[2],
              up[0], up[1], up[2])

def init_common():
    glClearColor(0.5, 0.5, 0.9, 1.0)
    glClearDepth(1.0)
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LESS)
    glShadeModel(GL_SMOOTH)
    setup_lighting()

# ---------- Preparação do Morph ----------
def build_tri_points(obj, tris_idx):
    pts = []
    for i0,i1,i2 in tris_idx:
        a = obj.vertices[i0]
        b = obj.vertices[i1]
        c = obj.vertices[i2]
        pts.append( (a, b, c) )
    return pts

def preprocess_morph():
    global trisA_idx, trisB_idx, trisA_pts, trisB_pts, pairAB
    # Triângulos indexados
    trisA_idx = objA.triangulated_faces()
    trisB_idx = objB.triangulated_faces()
    # Como pontos
    trisA_pts = build_tri_points(objA, trisA_idx)
    trisB_pts = build_tri_points(objB, trisB_idx)
    # Associação por centróide
    pairAB = pair_faces_by_centroid(trisA_pts, trisB_pts)

# ---------- Displays ----------
def display_left():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glPushMatrix()
    draw_floor()
    glColor3f(0.7, 0.7, 0.75)
    objA.Desenha()
    glPopMatrix()
    glutSwapBuffers()

def display_right():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glPushMatrix()
    draw_floor()
    glColor3f(0.7, 0.7, 0.75)
    objB.Desenha()
    glPopMatrix()
    glutSwapBuffers()

def display_morph():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glPushMatrix()
    draw_floor()

    # t no intervalo [0,1]
    if nFrames < 2:
        tf = 0.0
    else:
        tf = float(curFrame) / float(nFrames-1)

    # Render GL_TRIANGLES com vértices interpolados
    glColor3f(0.34, 0.34, 0.34)
    glBegin(GL_TRIANGLES)
    for i, triA in enumerate(trisA_pts):
        j = pairAB[i]
        triB = trisB_pts[j]
        triInterp = interpolate_triangles(triA, triB, tf)
        a,b,c = triInterp
        glVertex3f(a.x, a.y, a.z)
        glVertex3f(b.x, b.y, b.z)
        glVertex3f(c.x, c.y, c.z)
    glEnd()

    glPopMatrix()
    glutSwapBuffers()

# ---------- Reshape ----------
def reshape_common(w, h):
    set_camera(w, h)

# ---------- Teclado ----------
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
    elif key == '\x1b': # ESC
        sys.exit(0)

# ---------- Idle da animação ----------
def idle():
    global curFrame, playing
    curFrame += 1
    if curFrame >= nFrames:
        curFrame = nFrames - 1   # fixa no último frame
        playing = False           # pausa automaticamente
        glutIdleFunc(None)        # desliga o loop
    glutSetWindow(winMorph)
    glutPostRedisplay()


# ---------- Init / Main ----------
def init_and_load():
    global objA, objB
    objA = Objeto3D()
    objB = Objeto3D()
    # Carrega arquivos (mantendo os nomes passados)
    objA.LoadFile("Human_Head.obj")
    objB.LoadFile("easy1.obj")

    # Normaliza e alinha
    objA.normalize_unit_and_center()
    objB.normalize_unit_and_center()

    # Pequena rotação default (mantém atributo rotation existente)
    objA.rotation = (0, 1, 0, 0)  # eixo Y, ângulo 0
    objB.rotation = (0, 1, 0, 0)

    preprocess_morph()

def create_windows():
    global winLeft, winRight, winMorph

    # Esquerda
    glutInitWindowSize(480, 480)
    glutInitWindowPosition(20, 40)
    winLeft = glutCreateWindow(b"Objeto A")
    init_common()
    glutDisplayFunc(display_left)
    glutReshapeFunc(reshape_common)
    glutKeyboardFunc(keyboard_common)

    # Direita
    glutInitWindowSize(480, 480)
    glutInitWindowPosition(520, 40)
    winRight = glutCreateWindow(b"Objeto B")
    init_common()
    glutDisplayFunc(display_right)
    glutReshapeFunc(reshape_common)
    glutKeyboardFunc(keyboard_common)

    # Morph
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