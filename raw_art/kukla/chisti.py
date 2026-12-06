import glob,sys
from PIL import Image
for f in glob.glob(sys.argv[1]+'/*_[LR].png'):
    im=Image.open(f).convert('RGB'); w,h=im.size
    im.paste((255,255,255),(w-8,0,w,h)); im.paste((255,255,255),(0,h-6,w,h)); im.save(f)
