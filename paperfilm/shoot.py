"""Builds paper cards in Blender, lights them and takes one picture for each pose. Runs inside Blender.

  python shoot.py job.json                                   with the `bpy` package
  blender -b --factory-startup -P shoot.py -- job.json       with the Blender app

job.json, written by camera.py:
  size     [width, height]          samples   light samples for each pixel
  threads  processor threads        paper     picture of paper fibre
  cards    {name: {rings: [[[x, y], ...], ...], colour: [r, g, b], thick, clear}}
  shots    [{file, cards: [[name, a, b, c, d, e, f, z, alpha], ...]}]

The frame is 9 wide and 16 tall with (0, 0) in the middle, and the camera stands 26 above the table, as in
fx/web/paper.js. Only bpy and what comes with Python is used, because the Blender app brings its own Python.
"""

import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

FAR = 26
LAMPS = [  # place, size, power, colour: a warm lamp at the top left, a weak cool one at the right
    ((-9, 12, 14), 3.0, 2950, (1, 0.94, 0.85)),
    ((12, -4, 16), 10, 650, (0.86, 0.88, 1)),
]


def graphics_card(cycles):
    """Use a graphics card when Blender finds one."""
    try:
        choice = bpy.context.preferences.addons['cycles'].preferences
    except KeyError:
        return False
    for kind in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try:
            choice.compute_device_type = kind
            choice.get_devices()
        except (TypeError, RuntimeError):
            continue
        found = [d for d in choice.devices if d.type == kind]
        if found:
            for d in choice.devices:
                d.use = d.type == kind
            cycles.device = 'GPU'
            return True
    return False


def studio(job):
    """An empty scene with the camera and the lamps."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    r, c = scene.render, scene.cycles
    r.engine = 'CYCLES'
    if job.get('gpu') is False or not graphics_card(c):
        c.device = 'CPU'
        r.threads_mode = 'FIXED'
        r.threads = job['threads']
    c.samples = job['samples']
    c.use_adaptive_sampling = False
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_prefilter = 'FAST'
    # light straight from the lamps and the room: twice as quick, and on matt paper nobody sees the difference
    c.max_bounces = c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 0
    c.use_light_tree = False
    c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = job['size']
    r.image_settings.file_format = 'JPEG'
    r.image_settings.quality = 95
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'

    world = scene.world = bpy.data.worlds.new('room')
    world.use_nodes = True
    back = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
    back.inputs[0].default_value = (0.80, 0.84, 1, 1)
    back.inputs[1].default_value = 0.55

    camera = bpy.data.cameras.new('camera')
    camera.sensor_fit = 'VERTICAL'
    camera.angle_y = 2 * math.atan(8 / FAR)
    camera.clip_end = 200
    stand = bpy.data.objects.new('camera', camera)
    stand.location = (0, 0, FAR)
    scene.collection.objects.link(stand)
    scene.camera = stand
    for i, (place, size, power, colour) in enumerate(LAMPS):
        light = bpy.data.lights.new(f'lamp {i}', 'AREA')
        light.size, light.energy, light.color = size, power, colour
        lamp = bpy.data.objects.new(f'lamp {i}', light)
        lamp.location = place
        lamp.rotation_euler = (-Vector(place)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(lamp)
    return scene


def card_stock(paper, clear):
    """The one material of all cards. Each card brings its own colour, so few materials have to be prepared."""
    m = bpy.data.materials.new('clear card' if clear else 'card')
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    nodes.clear()
    skin, out = nodes.new('ShaderNodeBsdfDiffuse'), nodes.new('ShaderNodeOutputMaterial')
    info, place = nodes.new('ShaderNodeObjectInfo'), nodes.new('ShaderNodeTexCoord')
    # every card is cut from another part of the sheet
    shift = nodes.new('ShaderNodeVectorMath')
    shift.operation = 'SCALE'
    shift.inputs[0].default_value = (7.3, 3.1, 0)
    link(info.outputs['Random'], shift.inputs['Scale'])
    turn = nodes.new('ShaderNodeMapping')
    turn.inputs['Scale'].default_value = (0.16, 0.16, 0.16)
    link(place.outputs['Object'], turn.inputs['Vector'])
    link(shift.outputs[0], turn.inputs['Location'])
    fibre = nodes.new('ShaderNodeTexImage')
    fibre.image = paper
    link(turn.outputs[0], fibre.inputs[0])
    light = nodes.new('ShaderNodeMapRange')
    light.inputs['To Min'].default_value, light.inputs['To Max'].default_value = 0.89, 1.05
    link(fibre.outputs[0], light.inputs['Value'])
    tone = nodes.new('ShaderNodeVectorMath')
    tone.operation = 'SCALE'
    link(info.outputs['Color'], tone.inputs[0])
    link(light.outputs[0], tone.inputs['Scale'])
    link(tone.outputs[0], skin.inputs['Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.2
    bump.inputs['Distance'].default_value = 0.05
    link(fibre.outputs[0], bump.inputs['Height'])
    link(bump.outputs[0], skin.inputs['Normal'])
    if clear:
        glass, both = nodes.new('ShaderNodeBsdfTransparent'), nodes.new('ShaderNodeMixShader')
        link(info.outputs['Alpha'], both.inputs[0])
        link(glass.outputs[0], both.inputs[1])
        link(skin.outputs[0], both.inputs[2])
        skin = both
    link(skin.outputs[0], out.inputs['Surface'])
    return m


def linear(v):
    v /= 255
    return v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def build(name, card, stock, scene):
    """One piece of cut card with a soft edge."""
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '2D'
    curve.fill_mode = 'BOTH'
    curve.extrude = card['thick'] / 2
    if card['thick'] > 0.015:
        curve.bevel_depth, curve.offset, curve.bevel_resolution = 0.009, -0.009, 0
    for ring in card['rings']:
        line = curve.splines.new('POLY')
        line.points.add(len(ring) - 1)
        line.points.foreach_set('co', [v for x, y in ring for v in (x, y, 0, 1)])
        line.use_cyclic_u = True
    curve.materials.append(stock[bool(card.get('clear'))])
    o = bpy.data.objects.new(name, curve)
    o.color = (*[linear(v) for v in card['colour']], 1)
    scene.collection.objects.link(o)
    return o


def main():
    with open(sys.argv[-1], encoding='utf-8') as f:
        job = json.load(f)
    scene = studio(job)
    paper = bpy.data.images.load(job['paper'])
    paper.colorspace_settings.name = 'Non-Color'
    stock = {clear: card_stock(paper, clear) for clear in (False, True)}
    last = {}  # the last shot each card is in
    for i, shot in enumerate(job['shots']):
        last.update({q[0]: i for q in shot['cards']})
    there = {}
    for i, shot in enumerate(job['shots']):
        for name in [n for n in there if last[n] < i]:  # used up: a long film would fill the memory
            o = there.pop(name)
            curve = o.data
            bpy.data.objects.remove(o)
            bpy.data.curves.remove(curve)
        for o in there.values():
            o.hide_render = True
        for name, a, b, c, d, e, f, z, alpha in shot['cards']:
            o = there.get(name)
            if o is None:
                o = there[name] = build(name, job['cards'][name], stock, scene)
            o.matrix_world = Matrix(((a, c, 0, e), (b, d, 0, f), (0, 0, 1, z), (0, 0, 0, 1)))
            o.hide_render = False
            if job['cards'][name].get('clear'):
                o.color[3] = alpha
        half = shot['file'] + '.half.jpg'
        scene.render.filepath = half
        bpy.ops.render.render(write_still=True)
        os.replace(half, shot['file'])  # only whole pictures get their final name
        print('SHOT', flush=True)


main()
