import glob,os
from PIL import Image,ImageDraw
o='../site/img/sval'; os.makedirs(o,exist_ok=True); fs=sorted(glob.glob('cu/*.png')); S=Image.new('RGB',(10*190,6*200))
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB'); n=os.path.basename(f)[:-4]; im.save(f'{o}/{n}.webp',quality=84,method=6); t=im.resize((188,188)); ImageDraw.Draw(t).text((3,3),n,fill='white'); S.paste(t,(i%10*190,i//10*200))
S.save('cu_sheet.png'); print(len(fs),sum(os.path.getsize(f'{o}/{x}') for x in os.listdir(o))//1000)
