"""Inspect the original rendered PNGs; assemble previews without altering them."""
import base64
import hashlib
import html
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / 'Saved/AssetEditSessions/ArmourIcons_20261014'
rows = json.loads((ROOT / 'equipment_sources.json').read_text())
reports = []
for row in rows:
    path = ROOT / (row['name'] + '.png')
    image = Image.open(path)
    assert image.size == (512, 512) and image.mode == 'RGBA', path
    alpha = image.getchannel('A')
    box = alpha.getbbox()
    assert box and min(box[0], box[1], 512-box[2], 512-box[3]) >= 16, (path.name, box)
    assert alpha.getextrema() == (0, 255), path
    reports.append({'name': row['name'], 'size': list(image.size), 'alpha_range': alpha.getextrema(), 'visible_bounds': box, 'minimum_margin_px': min(box[0], box[1], 512-box[2], 512-box[3]), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
(ROOT / 'png_validation.json').write_text(json.dumps(reports, indent=2))

for page in range(3):
    sheet = Image.new('RGB', (1200, 860), '#171c24')
    draw = ImageDraw.Draw(sheet)
    for index, row in enumerate(rows[page*6:page*6+6]):
        x, y = (index % 3)*400, (index // 3)*430
        image = Image.open(ROOT / (row['name'] + '.png')).resize((384, 384), Image.Resampling.LANCZOS)
        sheet.paste(image, (x+8, y+8), image)
        draw.text((x+16, y+402), row['name'], fill='#e9edf5', font_size=20)
    sheet.save(ROOT / ('review_'+str(page+1)+'.png'))

cards=[]
for row in rows:
    data=base64.b64encode((ROOT/(row['name']+'.png')).read_bytes()).decode()
    cards.append('<article><div class="picture"><img src="data:image/png;base64,'+data+'"></div><p>'+html.escape(row['name'])+'</p><div class="slot"><img src="data:image/png;base64,'+data+'"></div></article>')
document='''<!doctype html><html lang="ko"><meta charset="utf-8"><title>방어구 아이콘 18종</title><style>body{margin:32px;background:#10151d;color:#edf2fa;font-family:Segoe UI,sans-serif}h1{font-size:26px;margin-bottom:8px}.note{color:#a8b4c6;margin-bottom:24px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}article{padding:14px;border:1px solid #343e4d;border-radius:12px;background:#1b222d}.picture{aspect-ratio:1;background:var(--preview,#252e3c);border-radius:6px}.picture img{width:100%;height:100%;object-fit:contain}p{font-size:14px}.slot{width:64px;height:64px;background:#151920;border:3px solid #6b7280}.slot img{width:100%;height:100%;object-fit:contain}button{margin:0 8px 20px 0;padding:8px 14px;border:0;border-radius:6px;cursor:pointer}</style><h1>방어구 아이콘 18종</h1><div class="note">실제 장비 메시 촬영 · 512 × 512 · 투명 배경 · 아래 작은 칸은 64 × 64 슬롯 크기</div><button onclick="document.body.style.setProperty('--preview','#252e3c')">어두운 배경</button><button onclick="document.body.style.setProperty('--preview','#e0e5eb')">밝은 배경</button><main class="grid">'''+''.join(cards)+'</main></html>'
(ROOT/'preview.html').write_text(document,encoding='utf-8')
print(json.dumps({'validated':len(reports),'minimum_margin_px':min(r['minimum_margin_px'] for r in reports)}))
