import subprocess,sys,os
from pathlib import Path
d=Path("runs/multi_attribute_b3")
with (d/"stdout.log").open("ab") as out,(d/"stderr.log").open("ab") as err:
    subprocess.run([sys.executable,'-B','-u','b3_runner.py'],stdout=out,stderr=err,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
