from Ponto import Ponto, dist

def tri_centroid(tri_pts):
    # tri_pts: (Ponto, Ponto, Ponto)
    a,b,c = tri_pts
    return Ponto( (a.x+b.x+c.x)/3.0, (a.y+b.y+c.y)/3.0, (a.z+b.z+c.z)/3.0 )

def pair_faces_by_centroid(trisA_pts, trisB_pts):
    """
    Recebe listas de triângulos como pontos já resolvidos:
      trisA_pts = [ (Pa0,Pa1,Pa2), ... ]
      trisB_pts = [ (Pb0,Pb1,Pb2), ... ]
    Retorna uma lista de índices 'match' tal que:
      match[i] = j  (triângulo i de A está associado ao triângulo j de B)
    Estratégia: para cada tri de A, acha tri de B cujo centróide está mais perto.
    """
    centB = [tri_centroid(t) for t in trisB_pts]
    match = []
    for ta in trisA_pts:
        ca = tri_centroid(ta)
        best_j = 0
        best_d = 1e18
        for j, cb in enumerate(centB):
            d = dist(ca, cb)
            if d < best_d:
                best_d = d
                best_j = j
        match.append(best_j)
    return match

def interpolate_triangles(triA_pts, triB_pts, t: float):
    """
    Interpola 3 pontos de triângulo: (1-t)*A + t*B
    """
    out = []
    for a, b in zip(triA_pts, triB_pts):
        out.append( Ponto(
            (1.0-t)*a.x + t*b.x,
            (1.0-t)*a.y + t*b.y,
            (1.0-t)*a.z + t*b.z
        ))
    return out  # [Ponto, Ponto, Ponto]