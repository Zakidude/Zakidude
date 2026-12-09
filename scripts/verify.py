from pathlib import Path
from PIL import Image
import re,json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
readme=(root/'README.md').read_text(encoding='utf-8')
for src in re.findall(r'src="([^"]+)"',readme):
    asset=root/src
    assert asset.is_file(),src
    if asset.suffix=='.svg':ET.parse(asset)
im=Image.open(root/'assets/hello.gif')
assert im.n_frames==64
assert im.size==(1000,430)
data=json.loads((root/'assets/data.json').read_text())
assert data['contributions']['total']==sum(d['count'] for d in data['contributions']['days'])
print('Verified all README images, SVG syntax, GIF frames, and contribution totals.')
