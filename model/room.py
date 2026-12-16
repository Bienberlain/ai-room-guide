"""虚构书房。请在独立的 Blender 后台进程中运行，输出到本地 build/。"""
import bpy
import json
import math
import shutil
import random
import sys
from pathlib import Path
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError("请在后台运行，以免重置正在编辑的场景。详见 README。")
root = Path(__file__).resolve().parents[1]
out = root / "build"
out.mkdir(exist_ok=True)
fast = "--draft" in sys.argv
random.seed(13)

# 第一次练习只改这两项。单位毫米，坐标是桌面中心。椅子和桌上物品跟随。
DESK_X = 1950
DESK_Y = 2680
# 虚构房间内边界。左前地角是原点，右为 +X，走向后墙为 +Y。
W, D, H = 4200, 4800, 2800
DOOR = (2550, 3450, 2100)  # 前墙洞口左端、右端、高
WINDOW = (1450, 3950, 720, 2470)  # 左墙起、止、窗台、窗顶
TW, TD = 1820, 760
x, y = DESK_X, DESK_Y
assert 0 < x-TW/2 and x+TW/2 < W, "桌子超出左右墙"
assert y-990 > 900 and y+TD/2 < D-450, "桌椅进入预留门区或后柜区"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 4 if fast else 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.resolution_percentage = 40 if fast else 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 94
scene.render.use_stamp = False
scene.unit_settings.system = 'METRIC'
scene.world = bpy.data.worlds.new('Sky')
if bpy.app.version < (5,0,0):
    scene.world.use_nodes = True
world = scene.world.node_tree
sky = world.nodes.get('Background')
rays = world.nodes.new('ShaderNodeLightPath')
boost = world.nodes.new('ShaderNodeMath')
boost.operation = 'MULTIPLY_ADD'
world.links.new(rays.outputs['Is Camera Ray'],boost.inputs[0])
world.links.new(boost.outputs[0],sky.inputs['Strength'])
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'

def m(point):
    return Vector(point) / 1000

def finish(name, color, rough=.6, metal=0, grain=None):
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5,0,0):
        mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bs = nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if grain:
        coord = nodes.new('ShaderNodeTexCoord')
        stretch = nodes.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = grain
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 3
        noise.inputs['Detail'].default_value = 4
        ramp = nodes.new('ShaderNodeValToRGB')
        for el, v in zip(ramp.color_ramp.elements, (.42, 1.35)):
            el.color = (*[c*v for c in color], 1)
        links.new(coord.outputs['Object'], stretch.inputs[0])
        links.new(stretch.outputs[0], noise.inputs['Vector'])
        links.new(noise.outputs['Fac'], ramp.inputs[0])
        links.new(ramp.outputs[0], bs.inputs['Base Color'])
    return mat

wall = finish('Plaster', (.83,.78,.69))
trim = finish('White', (.88,.86,.81))
oak = finish('Oak', (.43,.20,.084), .38, grain=(1,39,46))
edge = finish('Oak vertical', (.33,.146,.055), .42, grain=(38,40,1))
olive = finish('Olive fabric', (.166,.168,.071), .91, grain=(110,110,110))
ink = finish('Graphite', (.018,.019,.02), .34)
screen = finish('Screen', (.024,.030,.039), .26, .2)
brass = finish('Brass', (.62,.37,.123), .32, .76)
clay = finish('Terracotta', (.52,.137,.055))
sand = finish('Canvas', (.72,.55,.35))
glass = finish('Opal', (.99,.88,.66))
bulb = glass.node_tree.nodes.get('Principled BSDF')
bulb.inputs['Emission Color'].default_value = (1,.57,.24,1)
leaf = finish('Leaf', (.072,.135,.038))
frame = finish('Window', (.28,.24,.19), .28, .45)
decor = bpy.data.collections.new('02 Furniture')
scene.collection.children.link(decor)
adding_decor = False

def assign(obj, name, mat):
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    if adding_decor:
        for group in list(obj.users_collection):
            group.objects.unlink(obj)
        decor.objects.link(obj)
    return obj

def box(name, pos, size, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=m(pos))
    o = assign(bpy.context.object, name, mat)
    o.dimensions = m(size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new('Round', 'BEVEL')
        mod.width, mod.segments = bevel/1000, 5
        mod.harden_normals = True
    return o

def rod(name, a, b, r, mat, top=None):
    v = m(b)-m(a)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r/1000,
        radius2=(top or r)/1000, depth=v.length, location=(m(a)+m(b))/2)
    o = assign(bpy.context.object, name, mat)
    o.rotation_euler = v.to_track_quat('Z','Y').to_euler()
    return o

def oval(name, pos, radii, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=m(pos))
    o = assign(bpy.context.object, name, mat)
    o.scale = m(radii)
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def light(name, kind, pos, target, width, color):
    data = bpy.data.lights.new(name, kind)
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = m(pos)
    obj.rotation_euler = (m(target)-m(pos)).to_track_quat('-Z','Y').to_euler()
    data.color = color
    if kind == 'AREA':
        data.shape, data.size = 'DISK', width
    if kind == 'SUN':
        data.angle = width
    if kind == 'POINT':
        data.shadow_soft_size = width
    return data

# 单独建出门窗四周的墙，不把窗户贴在实墙表面。
a,b,h = DOOR
s,t,z,u = WINDOW
box('Back', (W/2,D+60,H/2), (W+240,120,H), wall)
box('Right', (W+60,D/2,H/2), (120,D,H), wall)
box('Front L', (a/2,-60,H/2), (a,120,H), wall)
box('Front R', ((b+W)/2,-60,H/2), (W-b,120,H), wall)
box('Lintel', ((a+b)/2,-60,(h+H)/2), (b-a,120,H-h), wall)
box('Closed door', ((a+b)/2,-40,h/2), (b-a,50,h), trim)
box('Left A', (-60,s/2,H/2), (120,s,H), wall)
box('Left B', (-60,(D+t)/2,H/2), (120,D-t,H), wall)
box('Sill', (-60,(s+t)/2,z/2), (120,t-s,z), wall)
box('Window head', (-60,(s+t)/2,(u+H)/2), (120,t-s,H-u), wall)
for i in (s+23,(s+t)/2,t-23):
    box('Mullion', (-78,i,(z+u)/2), (60,46,u-z), frame, 3)
for i in (z+20,u-20):
    box('Rail', (-78,(s+t)/2,i), (60,t-s,40), frame, 3)
box('Ledge', (-44,(s+t)/2,z), (170,t-s,24), trim, 3)
box('Ceiling', (W/2,D/2,H+40), (W, D,80), wall)
box('Subfloor', (W/2,D/2,-35), (W,D,40), edge)
planks = [finish('Board', (.58*k,.345*k,.182*k), .47, grain=(1,48,45))
          for k in (.89,.94,1,1.06,1.11)]
for i in range(24):
    split = [950,2340,3100,1730][i%4]
    for left,right in ((0,split),(split,W)):
        box('Floor', ((left+right)/2,100+i*200,-7.5),
            (right-left-.4,199.6,15), random.choice(planks), .65)
for i in (8,W-8):
    box('Skirting', (i,D/2,38), (16,D,76), trim, 2)
box('Skirting', (W/2,D-8,38), (W,16,76), trim, 2)

adding_decor = True
box('Desk', (x,y,728), (TW,TD,44), oak, 12)
box('Apron', (x,y-290,652), (TW-135,50,108), oak, 4)
for i in (-1,1):
    for j in (-1,1):
        rod('Desk leg',(x+i*870,y+j*360,0),(x+i*804,y+j*285,708),20,edge,35)
box('Monitor', (x,y+164,1048), (634,38,380), ink, 13)
box('Screen', (x,y+144,1048), (613,4,356), screen, 1)
box('Stand', (x,y+185,840), (77,38,170), ink, 6)
box('Base', (x,y+168,757), (256,178,14), ink, 6)
box('Keyboard', (x,y-90,759), (425,141,18), ink, 5)
for i in range(15):
    for j in range(5):
        box('Key', (x-189+i*27,y-141+j*25,770), (23,20,5), screen, 2)
oval('Mouse', (x+313,y-94,753), (36,58,21), ink)
lx,ly = x-625,y+74
rod('Foot',(lx,ly,751),(lx,ly,779),90,brass)
rod('Post',(lx,ly,779),(lx,ly,999),11,brass)
oval('Lamp',(lx,ly,1085),(112,112,107),glass)
rod('Cap',(lx,ly,1189),(lx,ly,1199),32,brass)
for i,mat in enumerate([clay,trim]):
    box('Notebook',(x+604,y+23,764+28*i),(210,260,27),mat,4)
# 椅背向门，椅子侧移少许，方便读出桌腿关系。
cx,cy = x-110,y-669
box('Seat',(cx,cy,445),(510,466,104),olive,51)
back = box('Backrest',(cx,cy-200,650),(524,104,470),olive,50)
back.rotation_euler.x = .19
for i in (-1,1):
    for j in (-1,1):
        rod('Chair leg',(cx+235*i,cy+201*j,0),(cx+214*i,cy+174*j,409),15,edge,23)
    box('Rail',(cx+215*i,cy,385),(42,409,52),edge,10)
    rod('Arm',(cx+252*i,cy-192,621),(cx+252*i,cy+175,621),22,oak)
    rod('Support',(cx+239*i,cy+159,365),(cx+252*i,cy+159,620),16,edge)
    rod('Support',(cx+218*i,cy-166,391),(cx+252*i,cy-172,620),19,edge)

# 矮柜和挂画。
kx,ky = 2990,D-245
box('Sideboard',(kx,ky,514),(1840,410,656),oak,9)
for i in (-1,1):
    for j in (-1,1):
        rod('Foot',(kx+i*807,ky+j*140,0),(kx+i*800,ky+j*135,192),20,edge,31)
for i in range(4):
    box('Panel',(kx-684+i*456,ky-207,513),(453,29,609),edge,4)
for i,mat in enumerate([trim,clay,sand]):
    box('Book',(kx-160,ky-70,861+i*38),(320-i*25,210,37),mat,4)
vx = kx+487
oval('Vase',(vx,ky,977),(112,112,148),sand)
rod('Vase rim',(vx,ky,1070),(vx,ky,1140),49,sand)
for k in range(7):
    tip = Vector((vx+random.uniform(-400,400),ky+random.uniform(-130,130),
                  1510+random.uniform(-170,190)))
    start = Vector((vx,ky,1104))
    rod('Branch',start,tip,4,edge,2)
    for j in range(4,11):
        p = start.lerp(tip,j/10)
        sign = (-1)**j
        o = oval('Leaf',p+Vector((sign*39,-10,16)),(60,16,24),leaf)
        o.rotation_euler = (k*.6,sign*-.45,k*.29)
box('Frame',(2840,D-34,1790),(1080,51,1190),edge,5)
box('Mat',(2840,D-61,1790),(1039,6,1149),trim)
box('Canvas',(2840,D-65,1790),(878,4,994),sand)
for sign in (1,-1):
    # 两个相对的四分之一圆，以画纸角为圆心。
    corner = Vector((2840+sign*439,D-69,1790-sign*497))
    pts = [m(corner)] + [m(corner+Vector((-sign*580*math.cos(i*math.pi/100),
              0,sign*580*math.sin(i*math.pi/100)))) for i in range(51)]
    mesh = bpy.data.meshes.new('Arc')
    mesh.from_pydata(pts,[],[list(range(len(pts)))])
    obj = bpy.data.objects.new('Print',mesh)
    decor.objects.link(obj)
    mesh.materials.append(clay)
adding_decor = False
camera = bpy.data.objects.new('Door view',bpy.data.cameras.new('Lens'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = m((2530,80,1090))
camera.rotation_euler = (m((1910,3400,704))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens = 19.7
sun = light('Sun','SUN',(-4000,0,2750),(1100,4100,0),.032,(1,.81,.59))
daylight = light('Window','AREA',(-450,2640,1940),(2550,3100,928),2.4,(.88,.93,1))
ceiling = light('Room','AREA',(1970,1950,2770),(2100,2750,0),1.65,(1,.65,.39))
wash = light('Wall','AREA',(2860,4040,2660),(2860,4800,1520),1.15,(1,.61,.32))
lamp = light('Desk light','POINT',(lx,ly-14,1090),(lx,ly,0),.135,(1,.52,.19))
bpy.data.objects['Lamp'].visible_shadow = False

def set_state(furnished, day):
    decor.hide_render = decor.hide_viewport = not furnished
    sky.inputs['Color'].default_value = (1,1,1,1) if day else (.11,.19,.48,1)
    boost.inputs[1].default_value = 4.0 if day else 0
    boost.inputs[2].default_value = 1.32 if day else .13
    # 窗外在相机里更亮，间接光强度独立。
    sun.energy, daylight.energy = (9.6,95) if day else (0,12)
    ceiling.energy, wash.energy = (0,0) if day else (32,32)
    lamp.energy = (4 if day else 21) if furnished else 0
    bulb.inputs['Emission Strength'].default_value = 3 if day else 11

def clean_render(path):
    """仅对本脚本产生的 Blender JPEG 移除注释等元数据，不重新压缩像素。"""
    src = path.read_bytes()
    if src[:2] != b'\xff\xd8':
        raise ValueError('渲染结果不是 JPEG')
    data, i = bytearray(src[:2]), 2
    while i+4 <= len(src) and src[i] == 255:
        marker = src[i+1]
        if marker == 0xda:  # 压缩图像数据开始
            path.write_bytes(data + src[i:])
            return
        length = int.from_bytes(src[i+2:i+4], 'big')
        if length < 2:
            break
        end = i+2+length
        if marker not in (0xfe, 0xe1, 0xed):
            data.extend(src[i:end])
        i = end
    raise ValueError('JPEG 头异常，停止导出')

for furniture in ('full','empty'):
    for time in ('day','night'):
        set_state(furniture=='full',time=='day')
        scene.render.filepath = str(out / (furniture+'-'+time+'.jpg'))
        bpy.ops.render.render(write_still=True)
        clean_render(Path(scene.render.filepath))
set_state(True,True)
scene.render.filepath = '//test.jpg'
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'study.blend'))
(out/'layout.json').write_text(json.dumps(dict(room=[W,D,H],door=DOOR,window=WINDOW,
    desk=[x,y,TW,TD],seat=[cx,cy],cabinet=[kx,ky,1840,410]),indent=2),encoding='utf-8')

# 与渲染共用坐标。浏览器向下是正值，所以用 D-y。图中始终显示布置后。
plan = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-800 -800 {W+1600} {D+1600}" width="870" height="960">
<title>窗边书房 · 布置后平面示意（毫米）</title>
<rect x="-800" y="-800" width="100%" height="100%" fill="#faf9f5"/>
<g stroke="#393b35" fill="none" stroke-width="90">
<path d="M0 {D-s} V{D} H{a} M{b} {D} H{W} V0 H0 V{D-t}"/>
<path stroke-width="23" d="M-28 {D-s} V{D-t} M28 {D-s} V{D-t} M{a} {D} H{b}"/>
<path stroke-width="14" d="M0 -200 V-450 M{W} -200 V-450 M0 -320 H{W} M-200 0 H-450 M-200 {D} H-450 M-320 0 V{D}"/>
</g>
<g stroke="#806040" stroke-width="12" fill="#e4c49d">
<rect x="{x-TW/2}" y="{D-y-TD/2}" width="{TW}" height="{TD}" rx="24"/>
<rect x="{kx-920}" y="{D-ky-205}" width="1840" height="410"/>
<rect x="{cx-260}" y="{D-cy-230}" width="520" height="460" rx="90" fill="#aaaf86"/>
</g>
<g text-anchor="middle" font-family="sans-serif" font-size="155" fill="#2d342c">
<text x="{W/2}" y="-430">{W} mm</text>
<text transform="translate(-425 {D/2}) rotate(-90)">{D} mm</text>
<text x="{x}" y="{D-y-50}">书桌</text>
<text x="{x}" y="{D-y+170}">{TW} × {TD}</text>
<text x="{kx}" y="{D-ky+55}">矮柜</text>
<text x="180" y="{D-(s+t)/2}">窗</text>
<text x="{(a+b)/2}" y="{D+255}">门洞 {b-a}</text>
<text x="{W/2}" y="{D+630}" font-size="137">布置后 · 仅示意位置 · 单位 mm</text>
</g></svg>"""
(out/'plan.svg').write_text(plan, encoding='utf-8')
# 在本机生成一份可双击的练习网页，不自动覆盖仓库公开的示例。
if (root/'docs/index.html').exists():
    preview = out/'preview'
    (preview/'img').mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root/'docs/index.html', preview/'index.html')
    for name in ('full-day.jpg','full-night.jpg','empty-day.jpg','empty-night.jpg','plan.svg'):
        shutil.copyfile(out/name,preview/'img'/name)
print('ROOM OK',out)
