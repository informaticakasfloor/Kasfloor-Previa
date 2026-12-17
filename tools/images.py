#!/usr/bin/env python3
"""Gera as variantes WebP (srcset) a partir de src-img/ e grava img/manifest.json.
Uso: python3 tools/images.py   (rodar de novo só quando trocar ou incluir foto em src-img/)"""
import json, os, glob
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(RAIZ, 'src-img'), os.path.join(RAIZ, 'img')
LARGURAS = [480, 800, 1200]
os.makedirs(OUT, exist_ok=True)
man = {}
for f in sorted(glob.glob(SRC + '/*')):
    nome, ext = os.path.splitext(os.path.basename(f))
    if ext.lower() not in ('.jpg', '.jpeg', '.png'):
        continue
    im = Image.open(f)
    alpha = im.mode in ('RGBA', 'LA', 'P')
    im = im.convert('RGBA' if alpha else 'RGB')
    w, h = im.size
    ws = sorted({x for x in LARGURAS if x < w} | {min(w, 1400)})
    var = []
    for x in ws:
        y = round(h * x / w)
        arq = f'{nome}-{x}.webp'
        im.resize((x, y), Image.LANCZOS).save(os.path.join(OUT, arq), 'WEBP', quality=92 if alpha else 76, method=6)
        var.append([x, arq])
    man[nome] = {'w': w, 'h': h, 'v': var}
# imagem de compartilhamento (WhatsApp, Facebook): 1200 x 630, JPG
im = Image.open(os.path.join(SRC, 'cond2.jpg')).convert('RGB')
w, h = im.size; alvo = 1200 / 630
nh = round(w / alvo); top = (h - nh) // 2
im.crop((0, top, w, top + nh)).resize((1200, 630), Image.LANCZOS).save(os.path.join(OUT, 'og.jpg'), quality=82)
json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
print(len(man), 'imagens;', sum(os.path.getsize(os.path.join(OUT, x)) for x in os.listdir(OUT)) // 1024, 'KB em img/')
