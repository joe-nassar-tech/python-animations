"""Off-screen OpenGL renderer for the snow globe. No external models or textures."""
import sys
from math import cos, sin
from pathlib import Path

import moderngl as gl
import numpy as np

from geometry import unit

WIDTH, HEIGHT = 1080, 1920
SHADERS = Path(__file__).with_name("shaders")


class Camera:
    """A perspective camera with a shifted lens to leave room for the terminal."""
    def __init__(self, target, zoom, yaw, pitch, center=814, focal=3330., shake=(0, 0, 0)):
        self.zoom, self.focal = zoom, focal
        self.x, self.y, self.angle = shake
        eye = np.array((sin(yaw)*cos(pitch), sin(pitch), cos(yaw)*cos(pitch)))
        self.pos = np.array(target)+eye*focal/zoom
        view = look(self.pos, eye)
        c, s = cos(self.angle), sin(self.angle)
        view[:2] = np.array(((c, -s), (s, c))) @ view[:2]
        projection = np.array(((2*focal/WIDTH, 0., -2*self.x/WIDTH, 0.),
                               (0., 2*focal/HEIGHT, 2*(center-self.y)/HEIGHT-1, 0.),
                               (0., 0., -101/99, -200/99), (0., 0., -1., 0.)))
        self.matrix = projection @ view

    def project(self, position):
        p = self.matrix @ (*position, 1.)
        return (p[:2]/p[3]+1)*(np.array([WIDTH, HEIGHT])*.5)


def look(pos, direction):
    x = unit(np.cross([0., 1., 0.], direction))
    view = np.eye(4)
    view[:3, :3] = (x, np.cross(direction, x), direction)
    view[:3, 3] = -view[:3, :3] @ pos
    return view


def noise_texture():
    """Tileable fractal noise from six octaves of interpolated random values."""
    rng = np.random.default_rng(846)
    f = np.zeros((1024, 1024))
    for k in range(6):
        size = 8 << k
        v = rng.normal(size=(size, size))
        x = np.arange(1024)*size/1024
        i = x.astype(int)
        a = x-i
        w = a*a*(3-2*a)
        for _ in range(2):
            v = (v[:, i]*(1-w)+v[:, (i+1) % size]*w).T
        f += v*(.62**k)
    return np.clip(f*37+115, 0, 255).astype("u1")


def context():
    try:
        if sys.platform.startswith("linux"):
            return gl.create_standalone_context(require=330, backend="egl")
        return gl.create_standalone_context(require=330)
    except Exception as exc:
        raise SystemExit(f"OpenGL 3.3 unavailable ({exc}). See SETUP.md for graphics drivers.") from exc


def upload(program, key, matrix):
    program[key].write(matrix.T.astype("f4").tobytes())


class Batch:
    def __init__(self, ctx, mesh, toy, depth, count):
        self.buffer = ctx.buffer(mesh.vertices)
        self.index = ctx.buffer(mesh.indices)
        self.models = ctx.buffer(reserve=68*count, dynamic=True)
        self.color = ctx.vertex_array(toy, [
            (self.buffer, "3f 3f", "pos", "norm"),
            (self.models, "4f 4f 4f 4f 1f /i", "row0", "row1", "row2", "paint", "strength"),
        ], self.index)
        self.shadow = ctx.vertex_array(depth, [
            (self.buffer, "3f 12x", "pos"),
            (self.models, "4f 4f 4f 20x /i", "row0", "row1", "row2"),
        ], self.index)

    def fill(self, data):
        block = np.asarray(data, "f4")
        if self.models.size < block.nbytes:
            self.models.orphan(block.nbytes*2)
        self.models.write(block)
        self.count = len(block)

    def close(self):
        for resource in (self.buffer, self.index, self.models, self.color, self.shadow):
            resource.release()


class Renderer:
    def __init__(self, quality=1.5):
        ctx = self.ctx = context()
        self.models = {}

        def program(fragment, vertex="full"):
            return ctx.program(vertex_shader=(SHADERS/f"{vertex}.vert").read_text(),
                               fragment_shader=(SHADERS/f"{fragment}.frag").read_text())

        self.depth = ctx.program(vertex_shader=(SHADERS/"mesh.vert").read_text(),
                                 fragment_shader="#version 330\nvoid main(){}")
        self.toy = program("toy", "mesh")
        self.spark = program("spark", "spark")
        self.points = ctx.buffer(reserve=40*16384, dynamic=True)
        self.sprites = ctx.vertex_array(self.spark, [
            (self.points, "4f 4f 2f /i", "mote", "tint", "style")])
        self.passes = {}
        self.quads = {}
        for name in ("sky", "lens", "blur", "finish"):
            shader = program(name)
            self.passes[name] = shader
            self.quads[name] = ctx.vertex_array(shader, [])
        self.noise = ctx.texture((1024, 1024), 1, noise_texture())
        self.shadow = ctx.depth_texture((2048, 2048))
        self.shadow.repeat_x = self.shadow.repeat_y = False
        self.shadow_fbo = ctx.framebuffer(depth_attachment=self.shadow)
        self.sun_dir = unit(np.array([-.51, 1., .63]))
        self.sun = np.diag([1/8., 1/8., -1/14., 1.]) @ look(
            np.array([0., 2., 0.]), self.sun_dir)
        upload(self.depth, "vp", self.sun)
        upload(self.toy, "sun", self.sun)
        self.toy["sunDir"].value = tuple(self.sun_dir)

        def target(size, depth=None, dtype="f2"):
            tex = ctx.texture(size, 4, dtype=dtype)
            tex.repeat_x = tex.repeat_y = False
            return ctx.framebuffer([tex], depth)

        size = round(WIDTH*quality), round(HEIGHT*quality)
        self.depths = ctx.depth_texture(size)
        self.depths.compare_func = ""
        self.depths.filter = gl.NEAREST, gl.NEAREST
        self.raw = target(size, self.depths)
        self.lens = target((WIDTH, HEIGHT))
        self.glow = [(target((WIDTH//k, HEIGHT//k)), target((WIDTH//k, HEIGHT//k)))
                     for k in (3, 10, 30)]
        self.final = target((WIDTH, HEIGHT), dtype="f1")

    def fullscreen(self, name, target, inputs, **uniforms):
        target.use()
        shader = self.passes[name]
        for i, (key, tex) in enumerate(inputs.items()):
            tex.use(i)
            shader[key].value = i
        for key, value in uniforms.items():
            shader[key].value = value
        self.quads[name].render(vertices=3)

    def draw(self, scene, camera, t, *, lit=0., star=(0., 0., 0.), lamp=0.,
             reveal=0., whiteout=0., flash=0., drift=(0., 0.)):
        ctx = self.ctx
        active = []
        for mesh, items in scene.groups.items():
            if mesh not in self.models:
                self.models[mesh] = Batch(ctx, mesh, self.toy, self.depth, len(items))
            model = self.models[mesh]
            model.fill(items)
            active.append(model)
        self.shadow_fbo.use()
        self.shadow_fbo.clear(depth=1.)
        ctx.enable_only(gl.DEPTH_TEST)
        for model in active:
            model.shadow.render(instances=model.count)
        ctx.enable_only(0)
        self.raw.clear(depth=1.)
        self.fullscreen("sky", self.raw, {"clouds": self.noise}, time=t, reveal=reveal, drift=drift)
        ctx.enable_only(gl.DEPTH_TEST)
        self.shadow.use(0)
        upload(self.toy, "vp", camera.matrix)
        self.toy["camera"].value = tuple(camera.pos)
        self.toy["lit"].value = lit
        self.toy["feet"].value = scene.feet or [(0., 100., 0.)]*2
        self.toy["star"].value = tuple(star)
        self.toy["time"].value = t
        self.toy["starLight"].value = lamp
        for model in active:
            model.color.render(instances=model.count)
        if scene.particles:
            block = np.asarray(scene.particles, "f4")
            if block.nbytes > self.points.size:
                self.points.orphan(block.nbytes*2)
            self.points.write(block)
            upload(self.spark, "vp", camera.matrix)
            self.spark["focal"].value = camera.focal
            ctx.enable(gl.BLEND)
            self.raw.depth_mask = False
            ctx.blend_func = gl.ONE, gl.ONE
            self.sprites.render(gl.TRIANGLE_STRIP, vertices=4, instances=len(block))
            self.raw.depth_mask = True
        ctx.enable_only(0)
        for mesh in scene.temporary:
            self.models.pop(mesh).close()
        self.post(camera, t, reveal, whiteout, flash)
        return self.final.read(components=3, alignment=1)

    def post(self, camera, t, reveal, whiteout, flash):
        center = camera.project((0., 2.55, 0.))
        radius = camera.zoom*5.6/(1-(camera.zoom*5.6/camera.focal)**2)**.5
        self.fullscreen("lens", self.lens,
                        {"picture": self.raw.color_attachments[0], "depths": self.depths},
                        globe=(*center, radius), tilt=(cos(camera.angle), sin(camera.angle)),
                        time=t, reveal=reveal, pxPerUnit=camera.zoom, baseY=-.632)
        picture = self.lens.color_attachments[0]
        source = picture
        for i, (a, b) in enumerate(self.glow):
            self.fullscreen("blur", a, {"src": source}, dir=(1/a.width, 0.), first=i == 0)
            self.fullscreen("blur", b, {"src": a.color_attachments[0]},
                            dir=(0., 1/b.height), first=False)
            source = b.color_attachments[0]
        self.fullscreen("finish", self.final, {
            "scene": picture,
            **{k: fbo.color_attachments[0] for k, (_, fbo) in
               zip(("small", "mediumGlow", "wide"), self.glow)}},
            whiteout=whiteout, flash=flash, impact=tuple(camera.project((0., .1, 0.))))
