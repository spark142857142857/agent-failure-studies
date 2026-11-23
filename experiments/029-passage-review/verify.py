from review_source import STUDY, read, replay

if __name__ == "__main__":
    replay(read(STUDY/"pilot.json"), STUDY/"runs/pilot")
