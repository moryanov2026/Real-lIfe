import sys,glob,os,json
from PIL import Image, ImageDraw
from izrezhi import кадри_от, фигури_от
папка=sys.argv[1]
пози=["hodi_otpred","hodi_otzad","hodi_strana","sedi_otpred","sedi_otzad","sedi_strana","horo_otpred","horo_otzad","horo_strana","kopae","pregrashta_otpred","pregrashta_strana"]
редове=[]
for п in пози:
    кк=[]
    fL,fR=f"{папка}/{п}_L.png",f"{папка}/{п}_R.png"
    if os.path.exists(fL) and os.path.exists(fR):
        lг,lд=фигури_от(fL); rг,rд=фигури_от(fR); кк=lг+rг+lд+rд   # фигурите се намират сами, в правилния ред
    elif os.path.exists(fL): кк=кадри_от(fL)
    if кк: редове.append((п,кк))
лоши=json.load(open("лоши.json",encoding="utf-8")).get(os.path.basename(папка.rstrip("/")),{}) if os.path.exists("лоши.json") else {}
кл=90; лист=Image.new("RGBA",(130+8*кл,len(редове)*кл),(235,230,220,255))
d=ImageDraw.Draw(лист)
for i,(п,кк) in enumerate(редове):
    d.text((4,i*кл+40),п,fill=(0,0,0))
    for j,k in enumerate(кк[:8]):
        s=min((кл-6)/k.width,(кл-6)/k.height); k=k.resize((max(1,int(k.width*s)),max(1,int(k.height*s))),Image.NEAREST)
        лист.alpha_composite(k,(130+j*кл+(кл-k.width)//2,i*кл+кл-3-k.height))
        if j+1 in лоши.get(п,[]):   # махнат кадър (лоши.json) - червен кръст
            x0,y0=130+j*кл+8,i*кл+8; d.line((x0,y0,x0+кл-16,y0+кл-16),fill=(200,30,30),width=3); d.line((x0+кл-16,y0,x0,y0+кл-16),fill=(200,30,30),width=3)
лист.save(f"{папка}/_pregled.png"); print(лист.size)
