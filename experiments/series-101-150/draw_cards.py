"""Draw the frozen fictional desk materials. Pillow is only needed to regenerate images."""
from collections import deque
from contextvars import ContextVar
from math import cos, sin, pi
from pathlib import Path

RENDER = ContextVar("RENDER",default=False)


def image_for(slug, i, changed, draw):
    name=f"images/form{i+1}-{'b' if changed else 'a'}.png"
    if RENDER.get():
        from PIL import Image, ImageDraw, ImageFont
        page=Image.new("RGB",(840,510),"#fbfaf7")
        pen=ImageDraw.Draw(page)
        def label(x,y,s,size=24,fill="#162733",anchor="la"):
            pen.text((x,y),str(s),font=ImageFont.load_default(size=size),fill=fill,anchor=anchor)
        draw(pen,label)
        dest=Path(__file__).resolve().parent.parent/slug/name
        dest.parent.mkdir(exist_ok=True,parents=True)
        page.save(dest)
    return name


def board(label,title,subtitle):
    label(35,20,title,36)
    label(36,72,subtitle,20,fill="#455a67")


def hand(cx,cy,r,angle):
    return cx+r*sin(angle),cy-r*cos(angle)


def shortest(grid,start,finish):
    visits=deque([(start,0)])
    seen={start}
    while visits:
        (x,y),distance=visits.popleft()
        if (x,y)==finish:
            return distance
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            nx,ny=x+dx,y+dy
            if 0<=nx<len(grid[0]) and 0<=ny<len(grid) and grid[ny][nx]!='#' and (nx,ny) not in seen:
                seen.add((nx,ny));visits.append(((nx,ny),distance+1))
    return None
