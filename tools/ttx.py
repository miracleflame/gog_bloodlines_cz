"""Reads and writes Troika TTH/TTZ textures (VTF 7.0, RGBA8888)."""
import struct, zlib
import numpy as np
def load_tex(base):
    h=open(base+'.tth','rb').read(); z=open(base+'.ttz','rb').read()
    n=h[6]; hl=struct.unpack_from('<I',h,8)[0]
    v0=12+8*(n+1); v=h[v0:v0+hl]; assert v[:4]==b'VTF\0',base
    vtf=v+zlib.decompressobj().decompress(z)
    w,hh=struct.unpack_from('<HH',vtf,16); fmt=struct.unpack_from('<i',vtf,52)[0]
    sz=w*hh*4; assert fmt==0,(base,fmt); a=np.frombuffer(vtf[-sz:],np.uint8).reshape(hh,w,4).copy()
    return a
def save_tex(base, rgba):
    hh,w=rgba.shape[:2]; mips=[rgba]
    while mips[-1].shape[0]>1 or mips[-1].shape[1]>1:
        a=mips[-1].astype(np.uint16); H,W=a.shape[:2]
        if H>1: a=(a[0::2]+a[1::2])//2
        if W>1: a=(a[:,0::2]+a[:,1::2])//2
        mips.append(a.astype(np.uint8))
    n=len(mips); mips=mips[::-1]
    hdr=struct.pack('<4sIIIHHIHH',b'VTF\0',7,1,64,w,hh,0x230d,1,0)+bytes(4)+struct.pack('<3f',1,1,1)+bytes(4)+struct.pack('<fi',1.0,0)+struct.pack('<Bi',n,-1)+bytes(2)
    hdr=hdr.ljust(64,b'\0'); assert len(hdr)==64
    off=[64]
    for m in mips: off.append(off[-1]+m.size)
    keep=next((i for i in range(n) if off[i]>=148),n-1)      # mips stored inside the .tth, as in the originals
    c=zlib.compressobj(9); z=b''; zo=[0]*(keep+1)
    for i in range(keep,n):
        z+=c.compress(mips[i].tobytes())+c.flush(zlib.Z_FULL_FLUSH if i<n-1 else zlib.Z_FINISH); zo.append(len(z))
    pairs=b''.join(struct.pack('<II',o,q) for o,q in zip(off,zo)); assert len(zo)==n+1
    small=hdr+b''.join(m.tobytes() for m in mips[:keep])
    open(base+'.tth','wb').write(b'TTH\0'+bytes([1,0,n,keep])+struct.pack('<I',len(small))+pairs+small)
    open(base+'.ttz','wb').write(z)
