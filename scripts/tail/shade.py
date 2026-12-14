"""Smooth the curved skin of the Rex in the original centimetre bind pose."""
import math


def smooth_rex_tail(mesh):
    # Find the skin from the tail tip. Do not cross disconnected straps, props,
    # stirrups or the rider, even in the joined MountedRex file.
    slot = next(i for i, m in enumerate(mesh.materials) if m.name == 'M_SaddleRex')
    neighbors = {}
    sides = {}
    for face in mesh.polygons:
        if face.material_index != slot:
            continue
        for k in face.loop_indices:
            idx = mesh.loops[k].edge_index
            sides.setdefault(idx, []).append(face.index)
            a, b = mesh.edges[idx].vertices
            neighbors.setdefault(a, set()).add(b)
            neighbors.setdefault(b, set()).add(a)

    tip = max(neighbors, key=lambda i: mesh.vertices[i].co.y)
    assert mesh.vertices[tip].co.y > 270, 'Expected the Rex bind pose in centimetres'
    skin = {tip}
    stack = [tip]
    while stack:
        for i in neighbors[stack.pop()]:
            if i not in skin:
                skin.add(i)
                stack.append(i)

    # Store normals before editing any flags so every test uses the same geometry.
    normals = [p.normal.copy() for p in mesh.polygons]
    changes = []
    for idx, faces in sides.items():
        edge = mesh.edges[idx]
        if len(faces) != 2 or not edge.use_edge_sharp:
            continue
        i, j = edge.vertices
        if i not in skin or j not in skin:
            continue
        a, b = faces
        if not mesh.polygons[a].use_smooth or not mesh.polygons[b].use_smooth:
            continue
        x, y, z = (mesh.vertices[i].co + mesh.vertices[j].co) * .5
        # The narrow tail tip has few sides and needs continuous shading around
        # the entire circumference. Preserve the deep folds under the hips.
        if y >= 55 and z > 105:
            degrees = 87
        elif y > -35 and z > 36 and not (y < 33 and z > 211):
            degrees = 46
        elif -53 < y <= -35 and 39 < z < 122:
            degrees = 36
        else:
            continue
        if normals[a].dot(normals[b]) >= math.cos(math.radians(degrees)):
            changes.append(idx)
    for idx in changes:
        mesh.edges[idx].use_edge_sharp = False
    mesh.update()
    return len(changes)
