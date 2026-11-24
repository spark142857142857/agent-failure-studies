from review import STUDY,evaluate
if __name__=="__main__":
    for batch in ("pilot","repeat"):
        if (STUDY/(batch+".json")).exists(): evaluate(batch,"check")
