"""Create a fresh review folder. Run with regular Python, outside Blender."""
from pathlib import Path
import argparse, shutil, subprocess, tempfile, zipfile

here=Path(__file__).resolve().parent
project=here.parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--base',type=Path,help='Selected child GLB')
parser.add_argument('--hands',type=Path,help='Blender Studio v1.4.1 .blend or ZIP for the shared hand geometry')
parser.add_argument('--blender',default=shutil.which('blender') or
                    r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
args=parser.parse_args()
base=args.base or project/'external/characters/base-models/girl.glb'
hands=args.hands or project/'external/characters/human_base_meshes_v1.4.1.zip'
if not base.is_file() or not hands.is_file():
    parser.error('Run python download_assets.py in the project root or supply --base and --hands.')
dest=Path(tempfile.mkdtemp(prefix='student-review-'))
print('Review folder',dest,flush=True)
for name in ['build.py','cast.json','verify.py']:
    shutil.copyfile(here/name,dest/name)
shutil.copytree(here/'textures',dest/'textures')
command=[args.blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1']
with tempfile.TemporaryDirectory() as scratch:
    if hands.suffix.lower()=='.zip':
        with zipfile.ZipFile(hands) as bundle:
            entry=next(n for n in bundle.namelist() if Path(n).name=='human_base_meshes_bundle.blend')
            hands=Path(scratch)/'hands.blend'
            with bundle.open(entry) as src,hands.open('wb') as dst:
                shutil.copyfileobj(src,dst)
    subprocess.run(command+['-P',dest/'build.py','--',base.resolve(),hands.resolve()],check=True,timeout=180)
subprocess.run(command+[dest/'Students.blend','-P',dest/'verify.py'],check=True,timeout=120)
print('Open',dest/'Students.blend')
