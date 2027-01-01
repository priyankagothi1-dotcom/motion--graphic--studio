"""Path-trace the palace for a shot.
usage: render_set.py shot layer(BG|FG) outdir W H spp start end step   (existing frames are skipped => resumable)"""
import sys, os, importlib, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../scenes')]
import bpy, mahal
shot, which, out = sys.argv[1:4]
W, H, spp, a, b, st = map(int, sys.argv[4:10])
S = importlib.import_module(shot)
s = mahal.reset(); doors = mahal.build(s, S.BAYS, getattr(S, 'SET', 'corridor'), getattr(S, 'CARDS', None)) or []; mahal.setup_render(s, W, H, spp); cam = mahal.camera(s)
n = int(S.FPS * S.DUR)
for f in range(-1, n + 2):
    q = S.state(f / S.FPS)
    cam.location = q['cam']; cam.keyframe_insert('location', frame=f)
    c = cam.data; c.lens = q['lens']; c.keyframe_insert('lens', frame=f); c.shift_y = q['shift']; c.keyframe_insert('shift_y', frame=f)
    c.dof.focus_distance = q['focus']; c.dof.keyframe_insert('focus_distance', frame=f); c.dof.aperture_fstop = q['fstop']
    for d, sx in zip(doors, (-1, 1)):
        d.rotation_euler = (0, 0, -sx * q['door']); d.keyframe_insert('rotation_euler', frame=f)
s.render.use_motion_blur = which == 'FG'   # BG keys are sharp; the compositor adds camera blur
s.render.motion_blur_shutter = .42
_z = mahal.Mat('z'); _e = _z.n('ShaderNodeEmission', {0: _z.n('ShaderNodeCameraData').outputs['View Z Depth']})
_z.t.links.new(_e.outputs[0], next(n for n in _z.t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]); zmat = _z.m
mahal.layer(s, which); os.makedirs(out, exist_ok=True)
for f in range(a, b, st):
    p = f'{out}/{which}_{f:04d}.png'
    if os.path.exists(p): continue
    t = time.time(); s.frame_set(f); s.render.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.rename(p + '.tmp.png', p)
    if which == 'BG':   # matching depth for 3D reprojection
        vl = s.view_layers[0]; vl.material_override = zmat; c = s.cycles; keep = c.samples; dof = cam.data.dof.use_dof
        c.samples = 1; c.use_denoising = False; cam.data.dof.use_dof = False; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'
        c.filter_width = .01; s.render.filepath = p[:-4] + '_z.exr'; bpy.ops.render.render(write_still=True); c.filter_width = 1.5
        vl.material_override = None; c.samples = keep; c.use_denoising = True; cam.data.dof.use_dof = dof; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
    print(f'{which} {f} {time.time()-t:.1f}s', flush=True)
