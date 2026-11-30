"""Humanoid rig + animations measured from the mesh (Blender 5.2). Imported by 02_final.py.
Animation names are user-visible (pt-BR): Parado, Acenar, Andar, Pular."""
import bpy, math
from mathutils import Vector, Quaternion, Matrix

FPS = 30


# ---------------------------------------------------------------- mesh measurements
def measure(obj):
    co = [obj.matrix_world @ v.co for v in obj.data.vertices]
    H = max(c.z for c in co)

    def band(z0, z1, cond=lambda c: True):
        return [c for c in co if z0 <= c.z <= z1 and cond(c)]

    def cen(pts):
        n = max(len(pts), 1)
        return Vector((sum(p.x for p in pts) / n, sum(p.y for p in pts) / n, sum(p.z for p in pts) / n))

    f = lambda r: r * H  # relative heights (measured on slices of generated characters)
    m = {'H': H}
    # hands: blocks apart from the torso between 36% and 44% of the height
    for side, sg in (('L', 1), ('R', -1)):
        hand = band(f(0.36), f(0.44), lambda c, sg=sg: c.x * sg > 0.115 * H)
        hc = cen(hand)
        m['hand_' + side] = hc
        m['hand_bottom_' + side] = min(p.z for p in hand) if hand else f(0.36)
        # outer arm width at elbow and shoulder
        el = band(f(0.555), f(0.575), lambda c, sg=sg: c.x * sg > 0)
        m['arm_out_elbow_' + side] = max(abs(p.x) for p in el)
        sh = band(f(0.67), f(0.69), lambda c, sg=sg: c.x * sg > 0)
        m['arm_out_shoulder_' + side] = max(abs(p.x) for p in sh)
        # legs: centre at 25% of the height
        leg = band(f(0.24), f(0.26), lambda c, sg=sg: c.x * sg > 0.01)
        m['leg_' + side] = cen(leg)
        foot = band(0, f(0.05), lambda c, sg=sg: c.x * sg > 0.01)
        m['toe_y_' + side] = min(p.y for p in foot)
        m['heel_y_' + side] = max(p.y for p in foot)
        m['foot_x_' + side] = cen(foot).x
    m['torso_y'] = cen(band(f(0.5), f(0.7), lambda c: abs(c.x) < 0.06 * H)).y
    m['head_y'] = cen(band(f(0.8), f(0.95), lambda c: abs(c.x) < 0.08 * H)).y
    m['hip_y'] = cen(band(f(0.3), f(0.34), lambda c: abs(c.x) < 0.1 * H)).y
    return m


# ---------------------------------------------------------------- skeleton
def build_armature(m, name='Rig'):
    H = m['H']
    f = lambda r: r * H
    arm_data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones
    FRONT = Vector((0, -1, 0))

    def bone(n, head, tail, parent=None, connect=False, roll_to=FRONT, deform=True):
        b = eb.new(n)
        b.head = Vector(head); b.tail = Vector(tail)
        b.align_roll(roll_to)
        if parent:
            b.parent = eb[parent]; b.use_connect = connect
        b.use_deform = deform
        return b

    ty, hy, py = m['torso_y'], m['head_y'], m['hip_y']
    bone('root', (0, 0, 0), (0, 0.15 * H, 0), roll_to=Vector((0, 0, 1)), deform=False)
    bone('hips', (0, py, f(0.335)), (0, py, f(0.415)), 'root')
    bone('spine', (0, py, f(0.415)), (0, ty, f(0.53)), 'hips', True)
    bone('chest', (0, ty, f(0.53)), (0, ty, f(0.685)), 'spine', True)
    bone('neck', (0, ty, f(0.685)), (0, hy, f(0.745)), 'chest', True)
    bone('head', (0, hy, f(0.745)), (0, hy, f(1.0)), 'neck', True)
    for side, sg in (('L', 1), ('R', -1)):
        hc = m['hand_' + side]
        el_x = m['arm_out_elbow_' + side] - 0.045 * H
        sh_x = max(m['arm_out_shoulder_' + side] - 0.05 * H, 0.86 * el_x)
        wr = Vector((hc.x * 0.97, hc.y, f(0.44)))
        el = Vector((sg * el_x, ty + 0.005 * H, f(0.565)))
        sh = Vector((sg * sh_x, ty, f(0.675)))
        bone('shoulder.' + side, (sg * 0.03 * H, ty, f(0.665)), sh, 'chest', roll_to=Vector((0, 0, 1)))
        bone('upper_arm.' + side, sh, el, 'shoulder.' + side, True)
        bone('forearm.' + side, el, wr, 'upper_arm.' + side, True)
        bone('hand.' + side, wr, (hc.x, hc.y, m['hand_bottom_' + side] + 0.01 * H), 'forearm.' + side, True)
        lg = m['leg_' + side]
        hip = Vector((lg.x, py, f(0.335)))
        knee = Vector((lg.x, lg.y - 0.01 * H, f(0.165)))
        ankle = Vector((m['foot_x_' + side], lg.y + 0.01 * H, f(0.05)))
        toe_y = m['toe_y_' + side]
        bone('thigh.' + side, hip, knee, 'hips')
        bone('shin.' + side, knee, ankle, 'thigh.' + side, True)
        ball = Vector((ankle.x, toe_y + 0.06 * H, f(0.012)))
        bone('foot.' + side, ankle, ball, 'shin.' + side, True, roll_to=Vector((0, 0, 1)))
        bone('toe.' + side, ball, (ankle.x, toe_y, f(0.012)), 'foot.' + side, True, roll_to=Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return rig


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def clean_arm_weights(mesh, rig, r_in=0.062, r_out=0.088):
    """Arms generated against the body: automatic weights leak from the arm into the torso side.
    Arm/hand weight only counts near (in 3D) the arm axis; the rest goes back to the torso."""
    H = max(v.co.z for v in mesh.data.vertices)
    s = H / 1.4
    r_in *= s; r_out *= s
    vg = mesh.vertex_groups
    bones = rig.data.bones
    mw = rig.matrix_world
    moved = 0
    for side in ('L', 'R'):
        arm = ['upper_arm.' + side, 'forearm.' + side, 'hand.' + side]
        segs = [(mw @ bones[n].head_local, mw @ bones[n].tail_local) for n in arm]
        sh_z = segs[0][0].z
        ids = {vg[n].index: n for n in arm if n in vg}
        for v in mesh.data.vertices:
            p = mesh.matrix_world @ v.co
            if p.z > sh_z - 0.03 * s:
                continue
            ws = {g.group: g.weight for g in v.groups}
            arm_w = sum(w for gi, w in ws.items() if gi in ids)
            if arm_w <= 0:
                continue
            d = min(_seg_dist(p, a, b) for a, b in segs)
            if d <= r_in:
                continue
            keep = max(0.0, (r_out - d) / (r_out - r_in))
            body = 'chest' if p.z > bones['spine'].tail_local.z else 'spine'
            give = 0.0
            for gi in ids:
                if gi in ws:
                    nw = ws[gi] * keep
                    give += ws[gi] - nw
                    vg[gi].add([v.index], nw, 'REPLACE')
            vg[body].add([v.index], ws.get(vg[body].index, 0.0) + give, 'REPLACE')
            moved += 1
    print('arm weights removed from the torso on', moved, 'verts')


def bind(mesh, rig):
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    # at most 4 influences per vertex (game standard), normalised
    bpy.context.view_layer.objects.active = mesh
    clean_arm_weights(mesh, rig)
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=2)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    empty = [v.index for v in mesh.data.vertices if not v.groups]
    print('unweighted verts:', len(empty))


# ---------------------------------------------------------------- posing by world-space directions
ORDER = ['root', 'hips', 'spine', 'chest', 'neck', 'head',
         'shoulder.L', 'upper_arm.L', 'forearm.L', 'hand.L',
         'shoulder.R', 'upper_arm.R', 'forearm.R', 'hand.R',
         'thigh.L', 'shin.L', 'foot.L', 'toe.L', 'thigh.R', 'shin.R', 'foot.R', 'toe.R']


def _rest_in_posed_parent(rig, pb):
    b = pb.bone
    if b.parent is None:
        return b.matrix_local.copy()
    pp = rig.pose.bones[b.parent.name]
    return pp.matrix @ (b.parent.matrix_local.inverted() @ b.matrix_local)


def rot_world(rig, pb, q_world):
    """apply q_world (armature space) around the bone head."""
    R0 = _rest_in_posed_parent(rig, pb).to_quaternion()
    pb.rotation_quaternion = R0.inverted() @ q_world @ R0


def aim(rig, pb, d, twist=0.0):
    R0m = _rest_in_posed_parent(rig, pb)
    d0 = R0m.col[1].xyz.normalized()
    q = d0.rotation_difference(Vector(d).normalized())
    if twist:
        q = Quaternion(Vector(d).normalized(), twist) @ q
    rot_world(rig, pb, q)


def E(x=0, y=0, z=0):
    """world rotation from degrees about X, Y, Z."""
    from mathutils import Euler
    return Euler((math.radians(x), math.radians(y), math.radians(z)), 'XYZ').to_quaternion()


def dirv(down_fwd=0.0, out=0.0, side=1, base=(0, 0, -1)):
    """direction of a hanging limb: 'down_fwd' degrees forward (-Y), 'out' degrees outward."""
    v = Vector(base)
    v = Quaternion((1, 0, 0), math.radians(-down_fwd)) @ v     # down -> forward (-Y)
    v = Quaternion((0, 1, 0), math.radians(-out * side)) @ v   # open sideways
    return v


def pose(rig, spec, frame):
    """spec: {bone: ('aim', dir, twist) | ('rot', quat) | ('loc', vec)}; insere keyframes."""
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for n in ORDER:
        pb = rig.pose.bones[n]
        s = spec.get(n)
        if s:
            for item in (s if isinstance(s, list) else [s]):
                if item[0] == 'aim':
                    aim(rig, pb, item[1], item[2] if len(item) > 2 else 0.0)
                elif item[0] == 'rot':
                    rot_world(rig, pb, item[1])
                elif item[0] == 'loc':
                    pb.location = item[1]
        bpy.context.view_layer.update()
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        pb.keyframe_insert('location', frame=frame)


def new_action(rig, name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = act
    return act


def finish_action(rig, act, start, end, cyclic=True):
    rig.animation_data.action = None
    tr = rig.animation_data.nla_tracks.new()
    tr.name = act.name
    st = tr.strips.new(act.name, start, act)
    st.name = act.name
    tr.mute = True
    act.frame_range = (start, end)
    act.use_frame_range = True
    act.use_cyclic = cyclic


# ---------------------------------------------------------------- animations
def anim_idle(rig, m):
    H = m['H']; act = new_action(rig, 'Parado')
    for fr, ph in ((1, 0), (31, 1), (61, 0)):
        b = ph  # breathing
        pose(rig, {
            'hips': ('loc', Vector((0, 0, 0))),
            'spine': ('rot', E(x=-1.5 * b)),
            'chest': ('rot', E(x=-2.0 * b, y=0, z=1.0 * b)),
            'head': ('rot', E(x=2 - 3 * b, y=3 * b - 1.5, z=-4 + 8 * b)),
            'upper_arm.L': ('aim', dirv(4 + 3 * b, 9 + 2 * b, 1)),
            'upper_arm.R': ('aim', dirv(4 + 3 * b, 9 + 2 * b, -1)),
            'forearm.L': ('aim', dirv(14 + 4 * b, 8, 1)),
            'forearm.R': ('aim', dirv(14 + 4 * b, 8, -1)),
        }, fr)
    finish_action(rig, act, 1, 61)


def anim_wave(rig, m):
    act = new_action(rig, 'Acenar')
    keys = [(1, 0), (10, 1), (18, 2), (26, 3), (34, 2), (42, 3), (50, 1), (61, 0)]
    for fr, st in keys:
        up = st > 0
        wav = {2: -22, 3: 22}.get(st, 0)
        spec = {
            'chest': ('rot', E(y=4 if up else 0, z=-6 if up else 0)),
            'head': ('rot', E(x=-3 if up else 2, y=-6 if up else 0, z=-8 if up else 0)),
            'upper_arm.L': ('aim', dirv(4, 9, 1)),
            'forearm.L': ('aim', dirv(14, 8, 1)),
        }
        if up:
            # arm out ~45 deg (never above the shoulder: fused arms web), forearm up and waving
            spec['upper_arm.R'] = ('aim', dirv(18, 44, -1))
            spec['forearm.R'] = ('aim', Vector((-0.30 + math.sin(math.radians(wav)) * 0.75, -0.45, 1.0)))
        else:
            spec['upper_arm.R'] = ('aim', dirv(4, 9, -1))
            spec['forearm.R'] = ('aim', dirv(14, 8, -1))
        pose(rig, spec, fr)
    finish_action(rig, act, 1, 61)


def anim_walk(rig, m):
    H = m['H']; act = new_action(rig, 'Andar')
    N = 32
    for i in range(0, N + 1, 4):
        t = i / N * 2 * math.pi
        s = math.sin(t); c = math.cos(t)
        swing = 26
        bob = (abs(math.cos(t)) - 0.6) * 0.025 * H
        knee_L = max(0.0, -math.sin(t - 0.6)) * 50 + 6
        knee_R = max(0.0, math.sin(t - 0.6)) * 50 + 6
        thL = dirv(swing * s, 2, 1); thR = dirv(-swing * s, 2, -1)
        spec = {
            'hips': [('loc', Vector((0, bob, 0))), ('rot', E(z=-6 * s))],
            'spine': ('rot', E(x=-3, z=4 * s)),
            'chest': ('rot', E(z=5 * s)),
            'head': ('rot', E(z=-5 * s, x=2)),
            'thigh.L': ('aim', thL),
            'shin.L': ('aim', dirv(swing * s - knee_L, 2, 1)),
            'foot.L': ('rot', E(x=-(swing * s - knee_L) * 0.25)),
            'thigh.R': ('aim', thR),
            'shin.R': ('aim', dirv(-swing * s - knee_R, 2, -1)),
            'foot.R': ('rot', E(x=-(-swing * s - knee_R) * 0.25)),
            'upper_arm.L': ('aim', dirv(-22 * s + 3, 9, 1)),
            'forearm.L': ('aim', dirv(-22 * s + 25, 8, 1)),
            'upper_arm.R': ('aim', dirv(22 * s + 3, 9, -1)),
            'forearm.R': ('aim', dirv(22 * s + 25, 8, -1)),
        }
        pose(rig, spec, 1 + i)
    finish_action(rig, act, 1, 1 + N)


def anim_jump(rig, m):
    H = m['H']; act = new_action(rig, 'Pular')
    keys = [
        (1, 0.0, 0, 4, 14), (9, -0.07, 35, -30, 20), (14, 0.10, -5, 34, 30),
        (20, 0.22, 8, 38, 34), (26, 0.10, 5, 30, 28), (31, -0.06, 30, -12, 30), (41, 0.0, 0, 4, 14)]
    for fr, dz, crouch, arm, fore in keys:
        k = max(crouch, 0)
        spec = {
            'hips': ('loc', Vector((0, dz * H, 0))),   # hips local Y = up
            'spine': ('rot', E(x=k * 0.5)),
            'chest': ('rot', E(x=k * 0.2)),
            'head': ('rot', E(x=-k * 0.4)),
            'thigh.L': ('aim', dirv(k * 1.3, 4, 1)), 'thigh.R': ('aim', dirv(k * 1.3, 4, -1)),
            'shin.L': ('aim', dirv(-k * 1.1, 2, 1)), 'shin.R': ('aim', dirv(-k * 1.1, 2, -1)),
            'foot.L': ('rot', E(x=-k * 0.3)), 'foot.R': ('rot', E(x=-k * 0.3)),
        }
        if True:
            for side, sg in (('L', 1), ('R', -1)):
                spec['upper_arm.' + side] = ('aim', dirv(arm, 12, sg))
                spec['forearm.' + side] = ('aim', dirv(arm + fore, 10, sg))
        pose(rig, spec, fr)
    finish_action(rig, act, 1, 41)


ANIMS = [anim_idle, anim_wave, anim_walk, anim_jump]
