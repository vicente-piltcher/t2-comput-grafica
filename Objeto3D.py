from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GL import *
from Ponto import *

class Objeto3D:
        
    def __init__(self):
        self.vertices = []
        self.faces    = []
        self.position = Ponto(0,0,0)
        self.rotation = (0,0,0,0)
        pass

    def LoadFile(self, file:str):
        f = open(file, "r", encoding="utf-8")

        # leitor de .obj baseado na descrição em https://en.wikipedia.org/wiki/Wavefront_.obj_file    
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            values = line.split()
            if not values:
                continue

            if values[0] == 'v': 
                # item é um vértice, os outros elementos da linha são a posição dele
                self.vertices.append(Ponto(float(values[1]),
                                           float(values[2]),
                                           float(values[3])))

            if values[0] == 'f':
                # item é uma face, os outros elementos da linha são dados sobre os vértices dela
                face_idx = []
                for fVertex in values[1:]:
                    # pode vir "i", "i/j", "i//k" ou "i/j/k"
                    fInfo = fVertex.split('/')
                    if fInfo[0] == '':
                        continue
                    face_idx.append(int(fInfo[0]) - 1) # primeiro elemento é índice do vértice da face (obj é 1-based)
                if len(face_idx) >= 3:
                    self.faces.append(face_idx)
                # ignoramos textura e normal
                
            # ignoramos outros tipos de items, no exercício não é necessário e vai só complicar mais
        f.close()
        pass

    # ---------- Métodos NOVOS (não alteram assinaturas existentes) ----------
    def compute_bbox(self):
        if not self.vertices:
            return Ponto(0,0,0), Ponto(0,0,0)
        xs = [v.x for v in self.vertices]
        ys = [v.y for v in self.vertices]
        zs = [v.z for v in self.vertices]
        mn = Ponto(min(xs), min(ys), min(zs))
        mx = Ponto(max(xs), max(ys), max(zs))
        return mn, mx

    def centroid(self):
        if not self.vertices:
            return Ponto(0,0,0)
        s = Ponto(0,0,0)
        for v in self.vertices:
            s = s + v
        return s / float(len(self.vertices))

    def normalize_unit_and_center(self):
        # centraliza e escala para bbox unitário
        mn, mx = self.compute_bbox()
        cx = 0.5*(mn.x+mx.x)
        cy = 0.5*(mn.y+mx.y)
        cz = 0.5*(mn.z+mx.z)
        ext_x = mx.x-mn.x
        ext_y = mx.y-mn.y
        ext_z = mx.z-mn.z
        max_ext = max(ext_x, ext_y, ext_z) if max(ext_x, ext_y, ext_z) > 0 else 1.0
        scale = 1.0/max_ext
        for v in self.vertices:
            v.x = (v.x - cx)*scale
            v.y = (v.y - cy)*scale
            v.z = (v.z - cz)*scale

    def triangulated_faces(self):
        """ Retorna lista de triângulos (cada tri é tupla de 3 índices) usando fan simples """
        tris = []
        for f in self.faces:
            if len(f) == 3:
                tris.append( (f[0], f[1], f[2]) )
            elif len(f) > 3:
                # triangulação por fan: (0, i, i+1)
                for i in range(1, len(f)-1):
                    tris.append( (f[0], f[i], f[i+1]) )
            # faces com <3 são ignoradas
        return tris
    # -----------------------------------------------------------------------

    def DesenhaVertices(self):
        glPushMatrix()
        glTranslatef(self.position.x, self.position.y, self.position.z)
        glRotatef(self.rotation[3], self.rotation[0], self.rotation[1], self.rotation[2])
        glColor3f(.1, .1, .8)
        glPointSize(8)

        glBegin(GL_POINTS)
        for v in self.vertices:
            glVertex3f(v.x, v.y, v.z)
        glEnd()
        
        glPopMatrix()
        pass

    def DesenhaWireframe(self):
        glPushMatrix()
        glTranslatef(self.position.x, self.position.y, self.position.z)
        glRotatef(self.rotation[3], self.rotation[0], self.rotation[1], self.rotation[2])
        glColor3f(0, 0, 0)
        glLineWidth(2)        
        
        for f in self.faces:            
            glBegin(GL_LINE_LOOP)
            for iv in f:
                v = self.vertices[iv]
                glVertex3f(v.x, v.y, v.z)
            glEnd()
        
        glPopMatrix()
        pass

    def Desenha(self):
        glPushMatrix()
        glTranslatef(self.position.x, self.position.y, self.position.z)
        glRotatef(self.rotation[3], self.rotation[0], self.rotation[1], self.rotation[2])
        glColor3f(0.34, .34, .34)
        glLineWidth(2)        
        
        for f in self.faces:            
            glBegin(GL_TRIANGLE_FAN)
            for iv in f:
                v = self.vertices[iv]
                glVertex3f(v.x, v.y, v.z)
            glEnd()
        
        glPopMatrix()
        pass