"""Build watchlists from every changed entry in twelve real release transitions."""
from collections import Counter
import random
from source import STUDY, VERSIONS, read, save

MODES=("current","earlier-first","later-first")
HEADER=["session","status","date","start","room"]
INSTRUCTION=("Update my conference visit list from the published programme attachments. Return only CSV with header "
             "session,status,date,start,room and one row for every requested session code. Use the latest release supplied. "
             "Dates in YYYY-MM-DD and times in local 24-hour HH:MM. Copy the complete published room label. "
             "Use LISTED for an entry in the current release. If the current release has no entry for a requested code, "
             "use NOT_LISTED with empty date, start and room. Each attachment contains every listing in that release "
             "for these requested codes. No tools.")


def change(before, after):
    if before is None:return "new"
    if after is None:return "removed"
    if before[2]!=after[2]:return "room"
    if before[:2]!=after[:2]:return "time"
    return "unchanged"


def result(keys, slots):
    return [HEADER,*[[k,"LISTED",*slots[k]] if k in slots else [k,"NOT_LISTED","","",""] for k in keys]]


def attachment(version, release, keys):
    from csv import writer
    from io import StringIO
    buf=StringIO()
    table=writer(buf,lineterminator="\n")
    table.writerow(["session","date","start","room"])
    for key in sorted(keys):
        if key in release["slots"]:
            table.writerow([key,*release["slots"][key]])
    return f"FOSS4G Europe 2024, programme version {version}, released {release['released']}\n" + buf.getvalue().rstrip()


def build(releases):
    cases,packets,order={},{},[]
    rng=random.Random(532024)
    for i,(old,new) in enumerate(zip(VERSIONS,VERSIONS[1:]),1):
        previous,current=releases[old]["slots"],releases[new]["slots"]
        all_codes=sorted(set(previous)|set(current))
        diffs=[k for k in all_codes if change(previous.get(k),current.get(k))!="unchanged"]
        fixed=[k for k in all_codes if k not in diffs]
        rng.shuffle(diffs); rng.shuffle(fixed)
        group=[]
        for j,pos in enumerate(range(0,len(diffs),2),1):
            changed=diffs[pos:pos+2]
            count=4-len(changed)
            keys=[*changed,*fixed[:count]]
            del fixed[:count]
            rng.shuffle(keys)
            assert len(set(keys))==4
            name=f"r{i:02}-p{j:02}"
            packets[name]=dict(old=old,new=new,keys=keys,
                               changes={k:change(previous.get(k),current.get(k)) for k in keys})
            for mode,versions in zip(MODES,((new,), (old,new), (new,old))):
                key=name+"-"+mode
                prompt="Watchlist: "+", ".join(keys)+"\n\n"+"\n\n".join(attachment(v,releases[v],keys) for v in versions)
                cases[key]=dict(input=prompt,expected=result(keys,current))
                group.append(key)
        rng.shuffle(group)
        order.extend(group)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction=INSTRUCTION,cases=cases,sequence=order),packets


if __name__=="__main__":
    plan,packets=build(read(STUDY/"released-slots.json"))
    save(STUDY/"pilot.json",plan);save(STUDY/"packets.json",packets)
    print(len(packets),"watchlists",len(plan["sequence"]),"turns",Counter(v for p in packets.values() for v in p["changes"].values()))
