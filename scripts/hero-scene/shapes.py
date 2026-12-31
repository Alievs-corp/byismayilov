import json
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

STATE = {"zone": "reception"}
FONT = {}


def zone(name):
    STATE["zone"] = name


def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def register(mesh, name, mat, smooth=False, matrix=None):
    item = bpy.data.objects.new(name, mesh)
    collection = bpy.data.collections.get(STATE["zone"])
    if collection is None:
        collection = bpy.data.collections.new(STATE["zone"])
        bpy.context.scene.collection.children.link(collection)
    collection.objects.link(item)
    mesh.materials.clear()
    mesh.materials.append(material(mat))
    for polygon in mesh.polygons:
        polygon.use_smooth = smooth
        polygon.material_index = 0
    if matrix is not None:
        item.matrix_world = matrix
    return item


def from_bmesh(bm, name, mat, smooth=False, matrix=None):
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return register(mesh, name, mat, smooth, matrix)


def place(x=0.0, y=0.0, z=0.0, turn=0.0, pitch=0.0, roll=0.0, scale=1.0):
    return (
        Matrix.Translation((x, y, z))
        @ Matrix.Rotation(math.radians(turn), 4, "Z")
        @ Matrix.Rotation(math.radians(pitch), 4, "X")
        @ Matrix.Rotation(math.radians(roll), 4, "Y")
        @ Matrix.Scale(scale, 4)
    )


def span(low, high, mat, bevel=0.0, segments=2, matrix=None, name="box"):
    low, high = Vector(low), Vector(high)
    size, middle = high - low, (high + low) / 2
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.translate(bm, vec=middle, verts=bm.verts)
    if bevel:
        limit = min(bevel, min(size) * 0.49)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=limit, segments=segments, profile=0.5, affect="EDGES")
    return from_bmesh(bm, name, mat, bool(bevel) and segments > 1, matrix)


def box(center, size, mat, bevel=0.0, segments=2, matrix=None):
    half = Vector(size) / 2
    return span(Vector(center) - half, Vector(center) + half, mat, bevel, segments, matrix)


def quad(corners, mat, name="quad", matrix=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(corner) for corner in corners], [], [tuple(range(len(corners)))])
    return register(mesh, name, mat, False, matrix)


def lathe(profile, mat, steps=32, matrix=None, smooth=True, squash=1.0):
    vertices, faces = [], []
    for radius, height in profile:
        for index in range(steps):
            angle = 2 * math.pi * index / steps
            vertices.append((radius * math.cos(angle), radius * math.sin(angle) * squash, height))
    rows = len(profile)
    for row in range(rows - 1):
        for index in range(steps):
            after = (index + 1) % steps
            faces.append((row * steps + index, row * steps + after, (row + 1) * steps + after, (row + 1) * steps + index))
    if profile[0][0] > 1e-4:
        faces.append(tuple(reversed(range(steps))))
    if profile[-1][0] > 1e-4:
        faces.append(tuple((rows - 1) * steps + index for index in range(steps)))
    mesh = bpy.data.meshes.new("lathe")
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    item = from_bmesh(bm, "lathe", mat, smooth, matrix)
    if smooth:
        sharpen(item, 40)
    return item


def sharpen(item, degrees):
    limit = math.radians(degrees)
    bm = bmesh.new()
    bm.from_mesh(item.data)
    for edge in bm.edges:
        if len(edge.link_faces) == 2 and edge.calc_face_angle(0) > limit:
            edge.smooth = False
    bm.to_mesh(item.data)
    bm.free()


def rod(start, end, radius, mat, steps=10, matrix=None):
    return tube([start, end], radius, mat, steps, matrix)


def sphere(center, radius, mat, scale=(1, 1, 1), matrix=None, detail=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=detail, v_segments=detail // 2, radius=radius)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return from_bmesh(bm, "sphere", mat, True, matrix)


def rounded(points, radius, steps=5):
    result = [Vector(points[0])]
    for before, corner, after in zip(points, points[1:], points[2:]):
        before, corner, after = Vector(before), Vector(corner), Vector(after)
        first = corner + (before - corner).normalized() * min(radius, (before - corner).length / 2)
        last = corner + (after - corner).normalized() * min(radius, (after - corner).length / 2)
        for index in range(steps + 1):
            t = index / steps
            result.append(first * (1 - t) ** 2 + corner * 2 * t * (1 - t) + last * t**2)
    result.append(Vector(points[-1]))
    return result


def tube(points, radius, mat, steps=8, matrix=None, closed=False):
    points = [Vector(point) for point in points]
    count = len(points)
    vertices, faces = [], []
    normal = None
    for index, point in enumerate(points):
        before = points[index - 1] if index or closed else point
        after = points[(index + 1) % count] if index < count - 1 or closed else point
        direction = (after - before).normalized()
        if normal is None:
            helper = Vector((0, 0, 1)) if abs(direction.z) < 0.9 else Vector((1, 0, 0))
            normal = direction.cross(helper).normalized()
        normal = (normal - direction * normal.dot(direction)).normalized()
        side = direction.cross(normal)
        for step in range(steps):
            angle = 2 * math.pi * step / steps
            vertices.append(point + (normal * math.cos(angle) + side * math.sin(angle)) * radius)
    for index in range(count if closed else count - 1):
        following = (index + 1) % count
        for step in range(steps):
            after = (step + 1) % steps
            faces.append((index * steps + step, index * steps + after, following * steps + after, following * steps + step))
    if not closed:
        faces.append(tuple(reversed(range(steps))))
        faces.append(tuple((count - 1) * steps + step for step in range(steps)))
    mesh = bpy.data.meshes.new("tube")
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    item = from_bmesh(bm, "tube", mat, True, matrix)
    sharpen(item, 60)
    return item


def arch(width, height, steps=24, rise=None, bottom=0.0):
    half = width / 2
    rise = half if rise is None else rise
    spring = height - rise
    points = [(-half, bottom), (-half, spring)]
    for index in range(1, steps):
        angle = math.pi - math.pi * index / steps
        points.append((half * math.cos(angle), spring + rise * math.sin(angle)))
    points += [(half, spring), (half, bottom)]
    return points


def outline_wall(outer, holes, low, high, mat, matrix=None, name="wall"):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    curve.extrude = (high - low) / 2
    for loop in [outer, *holes]:
        spline = curve.splines.new("POLY")
        spline.points.add(len(loop) - 1)
        for point, (x, y) in zip(spline.points, loop):
            point.co = (x, y, 0, 1)
        spline.use_cyclic_u = True
    holder = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(holder)
    mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(holder)
    bpy.data.curves.remove(curve)
    upright = Matrix(((1, 0, 0, 0), (0, 0, -1, (low + high) / 2), (0, 1, 0, 0), (0, 0, 0, 1)))
    mesh.transform(upright)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    item = from_bmesh(bm, name, mat, True, matrix)
    sharpen(item, 30)
    return item


def arch_band(width, height, thickness, low, high, mat, matrix=None, steps=24, rise=None):
    outer = arch(width, height, steps, rise)
    inner_rise = None if rise is None else rise - thickness
    inner = arch(width - thickness * 2, height - thickness, steps, inner_rise)
    return outline_wall(outer + inner[::-1], [], low, high, mat, matrix, "arch")


def arch_line(width, height, y, radius, mat, matrix=None, steps=24, bottom=0.0, rise=None):
    return tube([(x, y, z) for x, z in arch(width, height, steps, rise, bottom)], radius, mat, 6, matrix)


def text(value, size, depth, mat, matrix, font="C:/Windows/Fonts/GOTHIC.TTF", weight=0.0):
    if font not in FONT:
        FONT[font] = bpy.data.fonts.load(font)
    curve = bpy.data.curves.new("text", "FONT")
    curve.body = value
    curve.font = FONT[font]
    curve.size = size
    curve.extrude = depth
    curve.offset = weight
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.resolution_u = 5
    holder = bpy.data.objects.new("text", curve)
    bpy.context.scene.collection.objects.link(holder)
    mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(holder)
    bpy.data.curves.remove(curve)
    return register(mesh, "text", mat, False, matrix)


def mask_shape(path, width, depth, mat, matrix):
    with open(path, encoding="utf-8") as file:
        loops = [[(x * width, y * width) for x, y in loop] for loop in json.load(file)]
    return outline_wall(loops[0], loops[1:], -depth / 2, depth / 2, mat, matrix, "neon")


def shell(section, mat, thickness, matrix=None, levels=2, offset=0.0):
    rows, columns = len(section), len(section[0])
    vertices = [point for row in section for point in row]
    faces = [
        (r * columns + c, r * columns + c + 1, (r + 1) * columns + c + 1, (r + 1) * columns + c)
        for r in range(rows - 1)
        for c in range(columns - 1)
    ]
    mesh = bpy.data.meshes.new("shell")
    mesh.from_pydata(vertices, [], faces)
    item = register(mesh, "shell", mat, True, matrix)
    solid = item.modifiers.new("solid", "SOLIDIFY")
    solid.thickness = thickness
    solid.offset = offset
    if levels:
        surface = item.modifiers.new("surface", "SUBSURF")
        surface.levels = levels
        surface.render_levels = levels
    return item


def tub(radius, seat, back, arm, mat, thickness, open_angle=95, lean=0.12, matrix=None, power=2.6, taper=0.8, steps=14, rows=5, bottom=0.0, levels=1):
    section = []
    for row in range(rows):
        t = row / (rows - 1)
        line = []
        for index in range(steps + 1):
            angle = math.radians(open_angle / 2 + (360 - open_angle) * index / steps)
            behind = 0.5 - 0.5 * math.cos(angle)
            smooth = behind * behind * (3 - 2 * behind)
            top = arm + (back - arm) * smooth
            z = bottom + (top - bottom) * t
            grow = taper + (1 - taper) * min(1.0, t * 1.4) + lean * smooth * t
            c, s = math.cos(angle), math.sin(angle)
            reach = radius * grow / (abs(c) ** power + abs(s) ** power) ** (1 / power)
            line.append((reach * s, -reach * c, z))
        section.append(line)
    return shell(section, mat, thickness, matrix, levels)


def cushion(size, mat, matrix, softness=0.35, levels=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    item = from_bmesh(bm, "cushion", mat, True, matrix)
    surface = item.modifiers.new("surface", "SUBSURF")
    surface.levels = levels
    surface.render_levels = levels
    return item


def facets(width, height, columns, rows, depth, mat, matrix, inside, seed=4):
    chance = random.Random(seed)
    bm = bmesh.new()
    grid = []
    for row in range(rows + 1):
        line = []
        for column in range(columns + 1):
            x = (column + (chance.uniform(-0.42, 0.42) if 0 < column < columns else 0)) / columns * width - width / 2
            z = (row + (chance.uniform(-0.42, 0.42) if 0 < row < rows else 0)) / rows * height
            line.append(bm.verts.new((x, -chance.random() * depth, z)))
        grid.append(line)
    for row in range(rows):
        for column in range(columns):
            a, b, c, d = grid[row][column], grid[row][column + 1], grid[row + 1][column + 1], grid[row + 1][column]
            triangles = ((a, b, c), (a, c, d)) if chance.random() > 0.5 else ((a, b, d), (b, c, d))
            for triangle in triangles:
                middle = sum((vertex.co for vertex in triangle), Vector()) / 3
                if inside(middle.x, middle.z):
                    bm.faces.new(triangle)
    loose = [vertex for vertex in bm.verts if not vertex.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    mesh = bpy.data.meshes.new("facets")
    bm.to_mesh(mesh)
    bm.free()
    return register(mesh, "facets", mat, False, matrix)


def sprig(matrix, mat, stem, seed, branches=9, height=0.34, leaf=0.034):
    chance = random.Random(seed)
    vertices, faces = [], []
    for _ in range(branches):
        angle = chance.uniform(0, 2 * math.pi)
        reach = chance.uniform(0.25, 0.75) * height
        top = chance.uniform(0.6, 1.0) * height
        points = [Vector((math.cos(angle) * reach * t**1.5, math.sin(angle) * reach * t**1.5, top * t)) for t in (0, 0.35, 0.7, 1)]
        tube(points, 0.0028, stem, 4, matrix)
        for index in range(9):
            t = 0.35 + 0.65 * index / 8
            base = Vector((math.cos(angle) * reach * t**1.5, math.sin(angle) * reach * t**1.5, top * t))
            way = Vector((chance.uniform(-1, 1), chance.uniform(-1, 1), chance.uniform(-0.2, 1))).normalized()
            side = way.cross(Vector((chance.uniform(-1, 1), chance.uniform(-1, 1), 1))).normalized()
            size = leaf * chance.uniform(0.7, 1.25)
            start = len(vertices)
            vertices += [base, base + way * size * 0.5 + side * size * 0.32, base + way * size, base + way * size * 0.5 - side * size * 0.32]
            faces.append((start, start + 1, start + 2, start + 3))
    mesh = bpy.data.meshes.new("leaves")
    mesh.from_pydata(vertices, [], faces)
    return register(mesh, "leaves", mat, False, matrix)
