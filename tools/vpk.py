import struct,sys,os
# Troika VPK: footer = u32 count, u32 diroffset, u8 ver ; entries: u32 namelen,name,u32 off,u32 size
def ls(p):
    f=open(p,'rb'); f.seek(-9,2); n,o,v=struct.unpack('<IIB',f.read(9)); f.seek(o); r=[]
    for _ in range(n):
        l=struct.unpack('<I',f.read(4))[0]; nm=f.read(l).decode('latin1'); off,sz=struct.unpack('<II',f.read(8)); r.append((nm,off,sz))
    return r
if __name__=='__main__':
    import glob,re
    pat=re.compile(sys.argv[2],re.I); ex=sys.argv[3] if len(sys.argv)>3 else None
    for p in sorted(glob.glob(sys.argv[1]+'/pack*.vpk')):
        e=ls(p); print(p,len(e))
        for nm,off,sz in e:
            if pat.search(nm):
                if ex:
                    t=os.path.normpath(os.path.join(ex,nm)); assert t.startswith(os.path.normpath(ex)); os.makedirs(os.path.dirname(t),exist_ok=True); f=open(p,'rb'); f.seek(off); open(t,'wb').write(f.read(sz))
                else: print('  ',nm,sz)
