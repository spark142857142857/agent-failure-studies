"""Reconstruct commitments from the twelve checkpoints without reading model replies."""
from copy import deepcopy
from handover import PLAN
def states():
    fair=dict(venue="Cedar Hall",public_open="10:00",public_close="15:00",vendor_time="08:30",
              vendor_gate="side door",table_fee_usd="8",tables_Kai=3,tables_Ren=2,tables_Mira=1,
              tables_Lea=0,tables_Noor=0,quiet_start="10:00",quiet_end="11:00",receipts="handwritten",
              crate_unit="C",crate_deadline="Monday 16:00")
    prints=dict(size="A5",pages=16,copies=120,paper="미색",cover="청록",binding="중철",body="흑백",
                printer="솔 인쇄소",pickup="금요일 14:00",method="방문",center_floor=2,center_qty=90,cafe_qty=30,approver="유진",folder="파란")
    all_states={"fair":[deepcopy(fair)],"print":[deepcopy(prints)]}
    def snap():
        assert prints["center_qty"]+prints["cafe_qty"]==prints["copies"]
        assert min(v for k,v in fair.items() if k.startswith("tables_"))>=0
        for name,stage in (("fair",fair),("print",prints)):all_states[name].append(deepcopy(stage))
    fair["venue"]="Willow Room";prints["cover"]="남색";snap()
    fair["tables_Mira"]=0;prints["pages"]=20;snap()
    fair.update(public_close="15:30",receipts="email");prints["center_qty"]-=10;prints["cafe_qty"]+=10;snap()
    fair["tables_Ren"]-=1;fair["tables_Kai"]+=1;fair["tables_Lea"]+=1;prints["printer"]="달 인쇄소";snap()
    prints["approver"]="하람";snap()
    fair.update(vendor_gate="north gate",crate_unit="D");prints["center_qty"]+=5;prints["copies"]+=5;prints["folder"]="회색";snap()
    fair["tables_Kai"]-=1;fair["tables_Noor"]+=2;prints.update(pickup="목요일 17:30",method="방문");snap()
    fair["vendor_time"]="08:15";prints["center_floor"]=3;snap()
    fair["crate_deadline"]="Tuesday 12:00";fair["tables_Ren"]=0;prints["cover"]="청록";snap()
    fair["tables_Lea"]+=1;prints["cafe_qty"]-=5;prints["center_qty"]+=5;snap()
    for key,steps in all_states.items():
        assert len(steps)==len(PLAN["cases"][key]["messages"])
        wanted=dict(PLAN["cases"][key]["expected"][1:])
        assert {name:str(steps[-1][name]) for name in wanted}==wanted
    return all_states
if __name__=="__main__":
    for key,steps in states().items():print(key,len(steps),"source updates reconciled")
