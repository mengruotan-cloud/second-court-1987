"""Validate the file and embedded media payloads in the binary FBX 7400 export."""
import struct,mmap,sys,collections
from pathlib import Path
file=Path(sys.argv[1]).resolve()
with file.open('rb') as stream, mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as b:
    assert b[:18]==b'Kaydara FBX Binary' and struct.unpack_from('<I',b,23)[0]==7400
    def blocks(start,last):
        i=start
        while i<last-13:
            end,count,prop,s=struct.unpack_from('<IIIB',b,i)
            if not end:break
            assert end>i and end<=last
            label=b[i+13:i+13+s].decode('ascii')
            base=i+13+s
            assert base+prop<=end
            yield label,base,base+prop,end
            i=end
    groups=collections.Counter();media=[]
    for kind,p,h,z in blocks(27,len(b)):
        if kind!='Objects':continue
        for typ,start,body,end in blocks(h,z):
            groups[typ]+=1
            if typ!='Video':continue
            assert b[start+9:start+10]==b'S'
            n=struct.unpack_from('<I',b,start+10)[0]
            name=b[start+14:start+14+n].split(b'\x00')[0].decode('utf8')
            for field,x,y,e in blocks(body,end):
                if field!='Content':continue
                assert b[x:x+1]==b'R' and y==x+5+struct.unpack_from('<I',b,x+1)[0],name
                assert name.lower().endswith('.jpg') and b[x+5:x+8]==b'\xff\xd8\xff' and b[y-2:y]==b'\xff\xd9',name
                media.append(name)
    assert len(media)==groups['Video'] and len(set(media))==len(media) and len(media)>=100
    assert all(s in media for s in ['SC_Verdigris_T.jpg','SC_Vermilion_T.jpg','TraceFishB.jpg','Lime_N.jpg','Stone_R.jpg'])
    print('FBX 7400',dict(groups))
    print('PASS',len(media),'complete embedded JPEGs',sum(s.startswith('SC_') for s in media),'tinted')
