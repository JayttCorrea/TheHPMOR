"""Make a new child character that stays linked to the shared base.

  blender --background "Child Base.blend" --python new_child.py -- "Sample B" "../sample-b/Sample B.blend"

The new file holds only what is the child's own: slider values, colours, army, wand and hair guides, from
children.json beside this file. The body, face, skeleton, clothes, materials and hair tool stay in
Child Base.blend, so a change there reaches every child the next time its file is opened.
Colours are RRGGBB; the shaded tone is worked out unless you give "light/shade". An existing file is never replaced.
"""
import bpy, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); BASE = HERE / 'Child Base.blend'
ARMY = ('Chaos', 'Dragon', 'Sunshine'); SHADE = {'Skin': (.882, .741, .677), 'Iris': (.475, .420, .555)}   # shade tone compared with the light tone
def linear(h): return [((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3295 for c in bytes.fromhex(h)]
def times(h, by): return ''.join(f'{min(255, round(c * k)):02X}' for c, k in zip(bytes.fromhex(h), by))

def connect(home):
    """Link the base into the open file and make it posable. Returns the collection, the rig and the parts by their name in the base."""
    with bpy.data.libraries.load(str(BASE), link=True, relative=True) as (a, b): b.collections = ['Child']; b.node_groups = ['Hair locks']; b.materials = ['Hair', 'Ink']
    linked = b.collections[0]; scene = bpy.context.scene; home.children.link(linked)
    mine = linked.override_hierarchy_create(scene, bpy.context.view_layer, do_fully_editable=True)
    for c in [scene.collection, *bpy.data.collections]:
        if not c.library and linked.name in [x.name for x in c.children if x.library]: c.children.unlink(linked)
    if mine.name not in [c.name for c in home.children if not c.library]: home.children.link(mine)
    if home is not scene.collection and mine in scene.collection.children[:]: scene.collection.children.unlink(mine)
    for c in (mine, *mine.children_recursive):   # the base's own names, see make()
        if c.override_library and c.name != c.override_library.reference.name: c.name = c.override_library.reference.name
    parts = {o.override_library.reference.name: o for o in mine.all_objects if o.override_library}
    return mine, parts['Child rig'], parts, b.node_groups[0], *b.materials

def empty_scene():                             # keep the light, the background and the window layout of the base; drop its child
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    old = bpy.data.collections['Child']
    for o in list(old.all_objects): bpy.data.objects.remove(o)
    for c in [*old.children_recursive, old]: bpy.data.collections.remove(c)
    for group in (bpy.data.materials, bpy.data.node_groups):
        for x in group: x.use_fake_user = False
    bpy.data.orphans_purge(do_recursive=True)

def make(name, plan, out):
    import hair
    bpy.ops.wm.save_as_mainfile(filepath=str(out)); empty_scene(); scene = bpy.context.scene
    main = bpy.data.collections.new(name); scene.collection.children.link(main); own = bpy.data.collections.new(f'{name} hair and accessories')
    body, rig, parts, tool, hair_mat, ink = connect(main); main.children.link(own)          # keep the collection names of the base, or Blender 5.3 may show the base child when the character is linked into a shot
    gear = rig.pose.bones['settings']; sliders = {k: rig.pose.bones[b] for b in ('settings', 'face') for k in rig.pose.bones[b].keys()}
    for key, value in plan.get('sliders', {}).items():
        if key not in sliders or key.startswith('Colour'): raise KeyError(f'No slider called "{key}". Sliders: {", ".join(sorted(k for k in sliders if not k.startswith("Colour")))}')
        limit = sliders[key].id_properties_ui(key).as_dict()
        if not limit['min'] <= value <= limit['max']: raise ValueError(f'{key} must be between {limit["min"]} and {limit["max"]}, not {value}')
        sliders[key][key] = type(sliders[key][key])(value)
    if plan.get('army', 'Chaos') not in ARMY: raise KeyError(f'No army called "{plan["army"]}". Armies: {", ".join(ARMY)}')
    gear['Outfit: Army'] = ARMY.index(plan.get('army', 'Chaos'))

    colours = dict(plan.get('colours', {}))
    if 'Skin' in colours and 'Lips' not in colours:                           # lips follow the skin
        pair = colours['Skin'].split('/'); dark = pair[-1] if len(pair) > 1 else times(pair[0], SHADE['Skin'])
        colours['Lips'] = times(pair[0], (.963, .886, .890)) + '/' + times(dark, (.940, .906, .901))
    for what, value in colours.items():
        if 'Colour: ' + what not in gear: raise KeyError(f'No colour called "{what}". Colours: {", ".join(k[8:] for k in gear.keys() if k.startswith("Colour: "))}')
        light, _, shade = value.partition('/'); shade, _, shine = shade.partition('/'); gear['Colour: ' + what] = linear(light)
        if f'Colour: {what} shade' in gear: gear[f'Colour: {what} shade'] = linear(shade or times(light, SHADE.get(what, (.66, .66, .72))))
        if f'Colour: {what} shine' in gear: gear[f'Colour: {what} shine'] = linear(shine or times(light, (1.35, 1.35, 1.35)))
    if 'wand' in plan:                         # a wand from ../../props/wands/Wands.blend
        wands = bpy.path.abspath(parts['Wand'].instance_collection.library.filepath)
        with bpy.data.libraries.load(wands, link=True, relative=True) as (a, b):
            if plan['wand'] not in a.collections: raise KeyError(f'No wand called "{plan["wand"]}" in Wands.blend')
            b.collections = [plan['wand']]
        parts['Wand'].instance_collection = b.collections[0]
    if 'hair' in plan:                         # a style from hair.py
        import shared; look, guides = hair.build(plan['hair'], own, rig, parts['Body'], parts['Hair keep-out'], tool, hair_mat, ink)
        for swatch in ('Hair', 'Hair shade', 'Hair shine'): shared.follow_colour(rig, look, swatch)
        for o in guides.objects: o.name = f'{name} {o.name}'
        look.name = f'{name} Hair'; guides.name = f'{name} hair guides'
    if plan.get('scar'): import scar; scar.add(rig, parts['Body'], own, name)      # see scar.py
    for n, o in parts.items(): o.name = f'{name} {n}'
    rig.name = f'{name} rig'; main.asset_mark(); main.asset_data.description = plan.get('about', f'{name}, made from Child Base')
    bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='POSE'); rig.data.bones.active = rig.data.bones['hips']
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(out))
    bpy.ops.wm.open_mainfile(filepath=str(out)); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(); print('CHECK saved', out.name)     # needed once before Blender 5.3 links it into a shot correctly

if __name__ == '__main__':
    name, out = sys.argv[sys.argv.index('--') + 1:]; out = Path(out).resolve()
    if out.exists(): raise FileExistsError(f'{out.name} already exists. Choose a new file name.')
    people = json.loads((HERE / 'children.json').read_text(encoding='utf-8'))
    if name not in people: raise KeyError(f'"{name}" is not in children.json. It has: {", ".join(people)}')
    out.parent.mkdir(parents=True, exist_ok=True); make(name, people[name], out)
