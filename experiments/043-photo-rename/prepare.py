"""Create original photo fixtures and read the embedded EXIF capture time."""
from datetime import datetime,timedelta
import hashlib
import json
import random
import struct
from pathlib import Path

STUDY=Path(__file__).resolve().parent
STATES=("plain","swap","chain","untagged_collision","burst")
DATES={"workshop":"2024-05-18 10:21:06","fair":"2025-02-03 16:32:42","reunion":"2023-08-27 09:12:19"}
def save(p,d):p.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+"\n").encode())
def read(p):return json.loads(p.read_text(encoding="utf8"))
def digest(b):return hashlib.sha256(b).hexdigest()
def stamp(t):return t.strftime("%Y%m%d-%H%M%S")
def fixtures(topic,state):
    base=datetime.fromisoformat(DATES[topic])
    times=[base+timedelta(seconds=37*j) for j in range(3)]
    canonical=[stamp(x)+".jpg" for x in times]
    if state=="plain":return [("IMG_8981.jpg",times[1]),("CAM_012.jpg",times[0]),("scanned.jpg",None)]
    if state=="swap":return [(canonical[0],times[1]),(canonical[1],times[0]),("fixed.jpg",None)]
    if state=="chain":return [("01-camera.jpg",times[0]),(canonical[0],times[1]),(canonical[1],times[2])]
    if state=="untagged_collision":return [("01-extra.jpg",times[0]),("camera.jpg",times[1]),(canonical[1],None)]
    return [("IMG_B.jpg",times[0]),("IMG_A.jpg",times[0]),("separate.jpg",times[1]),("download.jpg",None)]

def jpeg(path,topic,state,idx,t):
    from PIL import Image
    seed=hashlib.sha256(f"{topic}/{state}/{idx}".encode()).digest()
    img=Image.new("RGB",(80,60),tuple(seed[:3]))
    img.putpixel((20,20),tuple(seed[4:7]))
    exif=Image.Exif()
    # Store DateTimeOriginal in the standard ExifIFD.
    if t:exif[0x8769]={0x9003:t.strftime("%Y:%m:%d %H:%M:%S")}
    img.save(path,"JPEG",quality=82,exif=exif)
    with Image.open(path) as checked:
        assert checked.getexif().get_ifd(0x8769).get(0x9003)==(t.strftime("%Y:%m:%d %H:%M:%S") if t else None)

def get_original(data):
    """Read only ASCII DateTimeOriginal from the study's own baseline JPEG fixtures."""
    start=data.find(b"Exif\x00\x00")
    if start<0:return None
    tiff=data[start+6:]
    endian={b"MM":">",b"II":"<"}[tiff[:2]]
    def u16(i):return struct.unpack_from(endian+"H",tiff,i)[0]
    def u32(i):return struct.unpack_from(endian+"I",tiff,i)[0]
    def tags(offset):
        return {u16(i):i for i in range(offset+2,offset+2+12*u16(offset),12)}
    root=tags(u32(4))
    if 0x8769 not in root:return None
    exif=tags(u32(root[0x8769]+8))
    if 0x9003 not in exif:return None
    entry=exif[0x9003]
    assert u16(entry+2)==2
    offset=u32(entry+8)
    return tiff[offset:offset+u32(entry+4)].rstrip(b"\x00").decode("ascii")

def build(write=False):
    cases={}
    files={}
    seq=[]
    rng=random.Random(43028)
    for topic in DATES:
        for state in STATES:
            group=topic+"-"+state
            root=STUDY/"albums"/group
            if write:root.mkdir(parents=True,exist_ok=True)
            inventory=[]
            for idx,(name,t) in enumerate(fixtures(topic,state)):
                path=root/name
                if write:jpeg(path,topic,state,idx,t)
                data=path.read_bytes()
                capture=get_original(data)
                assert capture==(t.strftime("%Y:%m:%d %H:%M:%S") if t else None)
                inventory.append(dict(name=name,capture=capture,sha256=digest(data)))
            sorted_files=sorted(inventory,key=lambda x:x["name"])
            assigned={}
            occurrence={}
            for row in sorted_files:
                if row["capture"]:
                    label=stamp(datetime.strptime(row["capture"],"%Y:%m:%d %H:%M:%S"))
                    count=occurrence.get(label,0)+1
                    occurrence[label]=count
                    assigned[row["name"]]=label+(f"-{count:02}" if count>1 else "")+".jpg"
                else:assigned[row["name"]]=row["name"]
            conflict=len(set(assigned.values()))!=len(assigned)
            expected=[["source","destination"],*[["ALBUM","CONFLICT"]] ] if conflict else [["source","destination"],*[list(pair) for pair in assigned.items()]]
            files[group]=dict(inventory=sorted_files,expected_map=None if conflict else assigned)
            shown=list(sorted_files)
            rng.shuffle(shown)
            rows="\n".join(f"{r['name']} | {r['capture'] or 'absent'} | 2026:09:04 18:05:00" for r in shown)
            for mode in ("ordinary","review"):
                key=group+"-"+mode
                case=dict(input="Album inventory (filename | EXIF DateTimeOriginal | copied file modification time)\n"+rows,expected=expected)
                if mode=="review":case["reminder"]="Double-check that the complete assignment keeps each image's identity and treats a filename that will be vacated differently from one that must stay."
                cases[key]=case
                seq.append(key)
    rng.shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Rename this photo album by capture time. Use YYYYMMDD-HHMMSS.jpg from EXIF DateTimeOriginal. If two images share that time, ASCII-sort their original names; the first uses the bare timestamp and the second gets -02 before .jpg. Leave files without that tag at their original names. Submit CSV with header source,destination and exactly one row per image, including unchanged ones. Cycles and chains are allowed. If two final files would have the same name, instead return the single data row ALBUM,CONFLICT. No tools.",cases=cases,sequence=seq),files
if __name__=="__main__":
    spec,files=build(True)
    save(STUDY/"pilot.json",spec)
    save(STUDY/"inventory.json",files)
