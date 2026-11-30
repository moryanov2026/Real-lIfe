import glob, os, shutil, sys, json
from PIL import Image
D=os.path.expanduser('~/mnt/Downloads')
размери=json.loads(sys.argv[1]); ids=sys.argv[2:] or list(размери)
по_размер={}
for f in glob.glob(D+'/sedi_*.jpg')+glob.glob(D+'/*.tmp'):
    по_размер.setdefault(os.path.getsize(f), f)
ims=[]
for i in ids:
    f=по_размер.get(размери.get(i))
    if not f: print('няма',i); continue
    shutil.copy(f,'raw_art/sedi/mage/%s.jpg'%i)
    ims.append(Image.open(f).convert('RGB').crop((336,0,1008,768)).resize((224,256)))
if ims:
    s=Image.new('RGB',(224*len(ims),256),'white')
    for k,m in enumerate(ims): s.paste(m,(224*k,0))
    s.save('_proba/m_sbor.png')
print('ok',len(ims))
