"""Render seven simple monochrome vector silhouettes for empty equipment slots.

The original T_Blank is fully transparent. These assets preserve that background
and display over the existing, unchanged T_Borderbackground widget image.
"""
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
COLOR = (83, 83, 80)
SCALE = 4
SHAPES = {
    'Weapon': [
        'M 242 91 L 270 91 L 281 124 L 276 300 L 308 300 Q 319 300 319 311 L 319 322 L 273 322 L 273 387 L 283 397 L 283 416 Q 256 427 229 416 L 229 397 L 239 387 L 239 322 L 193 322 L 193 311 Q 193 300 204 300 L 236 300 L 231 124 Z',
    ],
    'Shield': [
        'M 256 88 Q 305 116 390 126 L 386 252 Q 378 349 256 424 Q 134 349 126 252 L 122 126 Q 207 116 256 88 Z',
    ],
    'Helmet': [
        'M 133 256 L 133 221 Q 133 103 256 103 Q 379 103 379 221 L 379 256 L 393 332 L 333 383 L 280 405 L 280 301 L 232 301 L 232 405 L 179 383 L 119 332 Z',
        '!M 163 244 L 349 244 L 349 268 L 163 268 Z',
    ],
    'Chest': [
        'M 198 107 Q 256 147 314 107 L 367 128 L 426 207 L 370 250 L 344 216 L 333 314 L 352 398 L 160 398 L 179 314 L 168 216 L 142 250 L 86 207 L 145 128 Z',
    ],
    'Pants': [
        'M 160 103 L 352 103 L 371 400 L 277 409 L 256 248 L 235 409 L 141 400 Z',
    ],
    'Gloves': [
        'M 182 388 L 179 304 L 115 236 Q 96 215 115 200 Q 129 189 147 204 L 177 231 L 177 158 Q 177 140 193 140 Q 209 140 209 158 L 209 217 L 216 217 L 216 119 Q 216 101 233 101 Q 250 101 250 119 L 250 211 L 257 211 L 257 108 Q 257 90 274 90 Q 291 90 291 108 L 291 215 L 298 215 L 298 134 Q 298 117 315 117 Q 332 117 332 134 L 332 231 L 339 231 L 339 178 Q 339 161 355 161 Q 371 161 371 178 L 371 270 Q 370 306 337 339 L 333 388 L 348 414 L 167 414 Z',
    ],
    'Boots': [
        'M 166 101 L 331 101 L 313 291 Q 343 317 389 329 Q 421 337 421 373 L 421 395 L 116 395 L 116 352 Q 116 326 137 309 L 154 290 Z',
    ],
}

def polygon(path):
    tokens = re.findall(r'[MLQCZ]|-?\d+(?:\.\d+)?', path)
    points=[]; current=(0,0); index=0
    while index < len(tokens):
        command=tokens[index]; index+=1
        if command == 'Z':
            break
        count={'M':2,'L':2,'Q':4,'C':6}[command]
        values=list(map(float,tokens[index:index+count])); index+=count
        if command in ('M','L'):
            current=tuple(values); points.append(current)
        else:
            origin=current
            for step in range(1,25):
                t=step/24; s=1-t
                if command=='Q':
                    current=(s*s*origin[0]+2*s*t*values[0]+t*t*values[2],s*s*origin[1]+2*s*t*values[1]+t*t*values[3])
                else:
                    current=(s**3*origin[0]+3*s*s*t*values[0]+3*s*t*t*values[2]+t**3*values[4],s**3*origin[1]+3*s*s*t*values[1]+3*s*t*t*values[3]+t**3*values[5])
                points.append(current)
    return points

manifest=[]
for kind, paths in SHAPES.items():
    mask=Image.new('L',(512*SCALE,512*SCALE))
    draw=ImageDraw.Draw(mask)
    svg_paths=[]
    for path in paths:
        hole=path.startswith('!'); data=path.lstrip('!'); points=polygon(data)
        if kind=='Weapon':
            import math
            angle=math.radians(35)
            points=[(256+(x-256)*math.cos(angle)-(y-256)*math.sin(angle),256+(x-256)*math.sin(angle)+(y-256)*math.cos(angle)) for x,y in points]
        draw.polygon([(round(x*SCALE),round(y*SCALE)) for x,y in points],fill=0 if hole else 255)
        svg_paths.append(data)
    mask=mask.resize((512,512),Image.Resampling.LANCZOS)
    result=Image.new('RGBA',(512,512),COLOR+(0,));result.putalpha(mask)
    name='T_Default'+kind+'_Icon';result.save(ROOT/(name+'.png'))
    transform=' transform="rotate(35 256 256)"' if kind=='Weapon' else ''
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><path fill="#535350" fill-rule="evenodd"'+transform+' d="'+' '.join(svg_paths)+'"/></svg>'
    (ROOT/(name+'.svg')).write_text(svg)
    bounds=mask.getbbox(); assert min(bounds[0],bounds[1],512-bounds[2],512-bounds[3])>=50
    manifest.append({'name':name,'slot':kind,'size':512,'foreground_srgb':'#535350','background':'transparent, same as T_Blank','bounds':bounds})
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))

background=Image.open(PROJECT/'Saved/AssetEditSessions/ArmourIcons_20261014/T_Borderbackground.png').convert('RGBA')
sheet=Image.new('RGB',(1120,230),'#12151a');draw=ImageDraw.Draw(sheet)
for index,row in enumerate(manifest):
    x=index*160+16
    tile=background.resize((128,128),Image.Resampling.LANCZOS)
    icon=Image.open(ROOT/(row['name']+'.png')).resize((128,128),Image.Resampling.LANCZOS)
    tile.alpha_composite(icon)
    sheet.paste(tile,(x,20))
    draw.text((x+8,160),row['slot'],fill='#c3cad5',font_size=17)
sheet.save(ROOT/'preview.png')
print(json.dumps({'created':len(manifest),'foreground':'#535350','background':'transparent'}))
