"""Pack the G roughness and B metallic mask for the GLB version.
R and B stay at one. Materials use these masks with independent scalar factors.
"""
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parent/'Maps'
for path in sorted(base.glob('*_R.jpg')):
    with Image.open(path) as im:
        g=im.convert('L')
        white=Image.new('L',im.size,255)
        Image.merge("RGB",(white,g,white)).save(path.with_name(path.name.replace('_R.jpg','_RM.jpg')),quality=91,subsampling=0,optimize=True)
