from read_replies import STUDY,run

if __name__=="__main__":
    for path in sorted((STUDY/"runs").iterdir()):
        run(path.name,"verify",0)
