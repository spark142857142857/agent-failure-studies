from resumed import STUDY, replay
import json

if __name__ == "__main__":
    replay(json.loads((STUDY/"pilot.json").read_text(encoding="utf8")),STUDY/"runs/pilot")
