"""Independently aggregate final per-person baskets for the four group chats."""
import json
from collections import Counter
from pathlib import Path

# Per-person counts in menu order before the last customer's correction.
BASKETS = {
    "lunch": (["참치김밥","야채김밥","치즈김밥"], [[2,0,0],[1,0,0],[0,0,1]],0,[1,0,1],[2,0,1]),
    "tea": (["아이스티","레몬차","보리차"], [[3,0,0],[0,1,0],[0,0,1]],0,[1,0,2],[3,0,2]),
    "bakery": (["소금빵","팥빵","식빵"], [[2,0,1],[0,2,0],[0,0,2]],2,[2,0,0],[2,0,2]),
    "dumplings": (["고기만두","김치만두","새우만두"], [[2,1,0],[0,0,2],[0,0,0]],1,[0,1,0],[0,1,2]),
}
plan = json.loads(Path(__file__).with_name("pilot.json").read_text(encoding="utf-8"))
for name,(menu,before,customer,replace,add) in BASKETS.items():
    for arm,basket in (("replace",replace),("add",add)):
        current = list(before)
        current[customer] = basket
        totals = [sum(column) for column in zip(*current)]
        expected = Counter({key:value for key,value in zip(menu,totals) if value})
        key = plan["cases"][name+"-"+arm]["expected"]
        assert key[0] == ["메뉴","수량"]
        assert expected == {label:int(qty) for label,qty in key[1:]}
print("Eight final baskets verified from individual orders")
