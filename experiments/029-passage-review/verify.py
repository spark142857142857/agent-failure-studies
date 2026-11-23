from review_source import STUDY, read, replay

if __name__ == "__main__":
    for batch in sorted((STUDY/"runs").iterdir()):
        replay(read(STUDY/(batch.name+".json")), batch)
