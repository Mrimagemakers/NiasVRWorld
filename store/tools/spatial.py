import numpy as np, scipy.ndimage as ndi
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
OUT='/home/claude/niasvrworld/store/art'
nia=Image.open('/home/claude/keyart/nia_cut.png').convert('RGBA')
m=np.array(nia.split()[3])>12
m=ndi.binary_fill_holes(ndi.binary_opening(m,iterations=2)); lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1))
m=lab==(1+int(np.argmax(sz)))
nia.putalpha(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
bust=nia.crop((0,0,1420,1590)); bb=bust.getbbox(); bust=bust.crop((bb[0],bb[1],bb[2],1590))
S=512; SAFE=392; pad=(S-SAFE)//2
b=bust.resize((SAFE,int(bust.height*SAFE/bust.width)),Image.LANCZOS)
fg=Image.new('RGBA',(S,S)); fg.alpha_composite(b,(pad,pad)); fg.save(f'{OUT}/spatialized-foreground-512x512.png')
BG=Image.open('/home/claude/niasvrworld/assets/title-bg.png').convert('RGB'); W,H=BG.size
c=BG.crop((int(W*.30),int(H*.05),int(W*.30+H*.8),int(H*.85))).resize((S,S),Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
c=ImageEnhance.Brightness(c).enhance(0.92); c.save(f'{OUT}/spatialized-background-512x512.png')
fg.resize((180,180),Image.LANCZOS).save(f'{OUT}/spatialized-foreground-180x180.png')
c.resize((180,180),Image.LANCZOS).save(f'{OUT}/spatialized-background-180x180.png')
print('fg bottom row alpha max', np.array(fg.split()[3])[-1].max(), 'bg mode', c.mode)
prev=c.convert('RGBA'); prev.alpha_composite(fg); prev.convert('RGB').resize((256,256)).save('/tmp/sp2.jpg')
