import numpy as np, sys
from PIL import Image
from scipy import ndimage
def кадри_от(път, cols=2, rows=2):
    im=np.array(Image.open(път).convert('RGB')).astype(int)
    H,W,_=im.shape
    бяло=(im.min(axis=2)>226)&((im.max(axis=2)-im.min(axis=2))<30)
    lab,n=ndimage.label(бяло)
    кр=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    фон=np.isin(lab,list(кр))
    # enclosed big white areas between legs -> also bg
    sizes=ndimage.sum(бяло,lab,range(1,n+1))
    for i,s in enumerate(sizes,1):
        if i not in кр and s>150:
            ys,xs=np.where(lab==i)
            if im[ys,xs].min()>238: фон|=(lab==i)
    al=np.where(фон,0,255).astype(np.uint8)
    rgba=np.dstack([im.astype(np.uint8),al])
    out=[]
    for r in range(rows):
        for c in range(cols):
            a=rgba[r*H//rows:(r+1)*H//rows, c*W//cols:(c+1)*W//cols].copy()
            m=a[...,3]>0
            l2,n2=ndimage.label(m)
            if n2>1:
                s=ndimage.sum(m,l2,range(1,n2+1)); keep=np.argmax(s)+1
                # keep also comps > 5% of max (tail tuft etc.)
                big=[i+1 for i,v in enumerate(s) if v>0.03*s.max()]
                a[...,3]=np.where(np.isin(l2,big),a[...,3],0)
            ys,xs=np.where(a[...,3]>0)
            out.append(Image.fromarray(a[ys.min():ys.max()+1, xs.min():xs.max()+1]))
    return out


def фигури_от(път, мин_площ=1500):
    """Намира фигурите сами (без значение колко колони има листът).
    Връща два списъка - горен и долен ред - всеки подреден отляво надясно."""
    im = np.array(Image.open(път).convert('RGB')).astype(int)
    H, W, _ = im.shape
    бяло = (im.min(axis=2) > 226) & ((im.max(axis=2) - im.min(axis=2)) < 30)
    lab, n = ndimage.label(бяло)
    кр = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    фон = np.isin(lab, list(кр))
    sizes = ndimage.sum(бяло, lab, range(1, n + 1))
    for i, s in enumerate(sizes, 1):
        if i not in кр and s > 150:
            ys, xs = np.where(lab == i)
            if im[ys, xs].min() > 238: фон |= (lab == i)
    плът = ~фон
    # слепи близките парчета (мотиката, пръстта) с човека
    слято = ndimage.binary_dilation(плът, iterations=6)
    lab2, n2 = ndimage.label(слято)
    rgba = np.dstack([im.astype(np.uint8), np.where(фон, 0, 255).astype(np.uint8)])
    фиг = []
    for i in range(1, n2 + 1):
        м = (lab2 == i) & плът
        if м.sum() < мин_площ:
            continue
        ys, xs = np.where(м)
        парче = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        парче[..., 3] = np.where(м[ys.min():ys.max() + 1, xs.min():xs.max() + 1], парче[..., 3], 0)
        фиг.append(((ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2, Image.fromarray(парче)))
    горе = sorted([f for f in фиг if f[0] < H / 2], key=lambda f: f[1])
    долу = sorted([f for f in фиг if f[0] >= H / 2], key=lambda f: f[1])
    return [f[2] for f in горе], [f[2] for f in долу]
