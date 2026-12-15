# Traces the 1547 printed manicule (Boorde, Breviarie of Health; public domain via Wikimedia Commons) into a vector path.
import glob, sys, numpy as np, potrace
from PIL import Image, ImageFilter
from scipy import ndimage
src=sorted(glob.glob('/tmp/claude-tool-results/*/*k7yasq*.jpg'))[0]
im=Image.open(src).convert('L').crop((112,132,432,330))
im=im.resize((im.width*3,im.height*3),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.8))
a=np.asarray(im).astype(float); bg=np.percentile(a,85); ink=np.percentile(a,3)
bm=a < (ink+(bg-ink)*0.44)
lab,n=ndimage.label(bm); sizes=ndimage.sum(bm,lab,range(1,n+1))
bm=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s>250]); bm=ndimage.binary_opening(ndimage.binary_closing(bm,iterations=2),iterations=2)
ys,xs=np.where(bm); bm=bm[ys.min()-4:ys.max()+5, xs.min()-4:xs.max()+5]
H,W=bm.shape
inv = len(sys.argv)>1
plist=potrace.Bitmap(~bm if inv else bm).trace(turdsize=60, alphamax=1.3, opticurve=True, opttolerance=0.9)
f=lambda p:f"{p.x:.1f} {p.y:.1f}"
d=[]
for c in plist:
    d.append("M"+f(c.start_point))
    for seg in c:
        d.append(("L"+f(seg.c)+"L"+f(seg.end_point)) if seg.is_corner else ("C"+f(seg.c1)+" "+f(seg.c2)+" "+f(seg.end_point)))
    d.append("Z")
D="".join(d)
open('manicule.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#2d2924" fill-rule="evenodd" d="{D}"/></svg>')
open('manicule_inline.svg','w').write(f'<svg class="man" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false"><path fill="currentColor" fill-rule="evenodd" d="{D}"/></svg>')
print(W,H,len(D))
