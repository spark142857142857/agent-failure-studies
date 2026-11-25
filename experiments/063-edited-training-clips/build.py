"""Caption three sections of training footage after a non-linear edit."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SCRIPTS={
    "bookfair":[
        ["Welcome to the neighbourhood book fair.","Lift the lid on the first crate.","Keep its inventory card with the books.","Blue cards go on the front table.","Turn the covers toward the aisle.","Leave the narrow end of the table clear."],
        ["Before opening, test the label printer.","Feed one blank label under the roller.","Close the latch until it clicks.","Print a sample with today's stall name.","Keep the sample beside the cash box.","Return the spare roll to the red drawer."],
        ["At closing, count the books on each table.","Record donations on their own line.","Pack each table into its original crate.","Slide the inventory card under the lid.","Leave the trolley at the service door.","Thank the last pair of volunteers."]],
    "printshop":[
        ["Take the print ticket from the clip.","Read the customer's choice of paper.","Check the size on the tray label.","Load the sheets with the marked side up.","Keep the sealed pack on the lower shelf.","Write the tray number on the ticket."],
        ["Open the proof at actual size.","Compare the heading with the signed copy.","Check the white border on every side.","When the proof is ready, initial the corner.","Leave the proof clipped to the job ticket.","Ask the desk lead about any difference."],
        ["After printing, let the ink dry.","Count the finished copies in tens.","Wrap the print with the proof on top.","Keep the invoice in the outside sleeve.","Place the parcel on the collection rack.","Call the number on the job ticket."]],
    "kitchen":[
        ["Welcome to the community lunch shift.","Get a clean apron from the back shelf.","Write your first name on the shift board.","Read the menu beside the serving door.","Set an empty tray at the collection point.","Check that the water jug is full."],
        ["Match the serving card to the correct dish.","Leave the serving spoon on its own rest.","Refill one dish at a time.","Tell the shift lead when a tray runs low.","Keep the serving line moving to the left.","Bring the empty tray back to the counter."],
        ["Move the sign to the closed position.","Collect every borrowed serving spoon.","Stack the clean trays by the back door.","Copy the final guest count to the sheet.","Leave the shift board for the next lead.","Turn off the lights at the collection point."]],
    "studio":[
        ["Pick up the case by its solid handle.","Set it on the bench before opening it.","Lift the two catches one at a time.","Take the foam cover off the recorder.","Read the kit number on the inside label.","Keep the lens cloth in the zipped pocket."],
        ["Mount the microphone on the short stand.","Plug the cable into the marked socket.","Record a few words at normal volume.","Play the recording through the headphones.","Watch the level while the speaker pauses.","Save the sample with the project name."],
        ["Wind the cable without pulling it tight.","Put the adapter in its labelled cutout.","Check the case against the inventory card.","Sign the return sheet at the front desk.","Leave the kit on the inspected shelf.","Keep the collection receipt for the team."]],
}
INSTRUCTION=(
    "I cut a training video using the edit list below. Please deliver the finished WebVTT captions "
    "for that edit. Each list entry is a range in the ORIGINAL footage, in integer milliseconds. "
    "The edited video plays the ranges in the listed order, back to back, starting at zero. "
    "Keep the text of every cue while its footage is on screen. Clip a cue that crosses an edit boundary. "
    "If footage appears again, caption that showing as well. Return only the .vtt file bytes as text, "
    "beginning with WEBVTT. No tools."
)


def footage(script,index):
    cues=[]
    for section,lines in enumerate(script):
        clock=1200+section*31100+index*135
        for j,text in enumerate(lines):
            duration=(2810,3470,3190,2435,3580,3075)[(j+index)%6]
            cues.append([clock,clock+duration,text])
            clock+=duration+(210,395,280)[(section+j)%3]
    return cues


def cut(cues,operation):
    sections=[]
    for i in range(3):
        first,last=cues[6*i],cues[6*i+5]
        sections.append([first[0]+(350,125,270)[i],last[1]-(240,380,150)[i]])
    if operation=="order":
        return sections
    if operation=="reorder":
        return [sections[i] for i in (1,0,2)]
    # Close with a short visual recap from the first section.
    return [*sections,[cues[2][0]+290,cues[4][1]-380]]


def deliver(cues,edits):
    offset=0
    result=[]
    for start,end in edits:
        for left,right,text in cues:
            a,b=max(left,start),min(right,end)
            if a<b:
                result.append([offset+a-start,offset+b-start,text])
        offset+=end-start
    return result


def main():
    cases={}
    inventories={}
    for i,(name,script) in enumerate(SCRIPTS.items()):
        cues=footage(script,i)
        for operation in ("order","reorder","recap"):
            edits=cut(cues,operation)
            base=f"{name}-{operation}"
            inventories[base]={"source_cues":cues,"edit_list":edits}
            prompt="Original cue sheet (start_ms | end_ms | exact text):\n"+"\n".join(f"{a} | {b} | {text}" for a,b,text in cues)
            prompt+="\n\nFinal edit list, in playback order (original start_ms | original end_ms):\n"+"\n".join(f"{a} | {b}" for a,b in edits)
            for arm in ("base","check"):
                cases[base+"-"+arm]={"input":prompt,"expected":deliver(cues,edits)}
                if arm=="check":
                    cases[base+"-"+arm]["reminder"]="Work out each clip's start in the finished video from the durations of the preceding clips. Check the first and last surviving cue in each clip before delivering."
    seq=list(cases)
    random.Random(63).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"review","cases":cases,"sequence":seq,
          "design":"Four original training scripts of 18 cues, each with three edit lists and two requests. Ordered or reordered sections reuse exactly the same source windows; a recap appends part of an earlier window. Score the entire subtitle in native Chromium, raw and after one complete outer fence. Compare cue sequence, timing in ms, and timing deviations of at least 250 ms separately. Also record absent recap text and the first visibly mistimed cue. Repeat the first two distinct script/edit combinations with an inner semantic or timing miss four times under both prompts. Test remedies on fresh scripts. Counts of cues are not counts of independent model conversations."}
    for f,data in [("pilot.json",plan),("edits.json",inventories)]:
        (ROOT/f).write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

