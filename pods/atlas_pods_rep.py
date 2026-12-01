"""Replication of the pod test on fresh seeds. It runs atlas_pods.py unchanged except for the seeds:
every group's seed is shifted by the amount given. Usage: atlas_pods_rep.py <shift> <atlas-tables.json> <condition> <out.json>"""
import os, sys
shift = int(sys.argv[1])
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "atlas_pods.py"), encoding="utf-8").read()
old = 'OFFSET = {"atlas": 1000, "decoy": 2000, "tuning": 3000}[condition]'
assert src.count(old) == 1
sys.argv = [sys.argv[0]] + sys.argv[2:]
exec(compile(src.replace(old, old + " + %d" % shift), "atlas_pods.py", "exec"))
