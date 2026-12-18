import os,sys,subprocess
root=os.path.dirname(os.path.abspath(__file__))
logs=os.path.join(root,"BuildLogs"); os.makedirs(logs,exist_ok=True)
log=os.path.join(logs,"setup.log")
wheelhouse=os.path.join(root,"package-cache"); os.makedirs(wheelhouse,exist_ok=True)

def run_live(args,label):
    print("\n============================================================",flush=True)
    print(label,flush=True)
    print("============================================================",flush=True)
    with open(log,"a",encoding="utf-8",errors="replace") as f:
        f.write("\n=== "+label+" ===\n"); f.flush()
        p=subprocess.Popen(args,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                           text=True,encoding="utf-8",errors="replace",bufsize=1)
        for line in p.stdout:
            print(line,end="",flush=True)
            f.write(line); f.flush()
        rc=p.wait()
    if rc:
        print("\n[ERROR] "+label+" failed. See BuildLogs\\setup.log",flush=True)
        raise SystemExit(rc)
    print("[OK] "+label,flush=True)

run_live([sys.executable,"-m","pip","--version"],"1) Portable pip check")
req=os.path.join(root,"requirements.txt")
print("\nPinned packages:",flush=True)
with open(req,encoding="ascii") as f:
    for x in f:
        x=x.strip()
        if x and not x.startswith("#"): print("  - "+x,flush=True)

run_live([sys.executable,"-m","pip","download","--disable-pip-version-check",
          "--progress-bar","on","--only-binary=:all:","--dest",wheelhouse,"-r",req],
         "2) LIVE dependency download / preflight")
run_live([sys.executable,"-m","pip","install","--disable-pip-version-check",
          "--progress-bar","on","--no-index","--find-links",wheelhouse,"-r",req],
         "3) LIVE local package installation")
run_live([sys.executable,"-m","pip","check"],"4) Dependency consistency check")
run_live([sys.executable,"-m","pip","list"],"5) Installed package list")
print("\nDEPENDENCY PREFLIGHT PASS",flush=True)
