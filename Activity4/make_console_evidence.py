"""Render the actual recorded console output as a shareable evidence image."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
lines = (HERE / 'evidencias/run.log').read_text(encoding='utf-8').splitlines()
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 22)
head = ImageFont.truetype(str(HERE / 'assets/fonts/Outfit-SemiBold.ttf'), 28)
w, h = 1700, 160 + len(lines)*36
im = Image.new('RGB', (w,h), '#152128')
d = ImageDraw.Draw(im)
d.rounded_rectangle((22,20,w-22,h-20), radius=12, fill='#202C33', outline='#415158', width=2)
d.text((58,39), 'Activity 4  /  execution log', font=head, fill='#F0F4F3')
d.line((50,87,w-50,87), fill='#425058', width=2)
for i,line in enumerate(lines):
    d.text((58,111+i*36), line, font=font, fill='#BFE6DE' if line.startswith(('Precision:', 'Recall:', 'F1-score:', 'TN=')) else '#E6EBE9')
im.save(HERE / 'evidencias/ejecucion.png')
