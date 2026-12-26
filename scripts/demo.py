"""Demo: the same tool, three use cases, three different verdicts."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from adoption_readiness.core import ToolProfile, UseCase, assess

profile = ToolProfile()
cases = [
    UseCase(name="NorthHarvest offline contract pilot"),
    UseCase(name="NorthHarvest production pricing service", production=True,
            untrusted_input=True, safety_or_money_critical=True, offline_pilot=False),
    UseCase(name="arm64 macOS laptop trial", os="macos", arch="arm64", avx2=False),
]
for use in cases:
    r = assess(profile, use)
    print(f"{r['use_case']}")
    print(f"  verdict:  {r['verdict']}  (score {r['score']})")
    for blocker in r["blockers"]:
        print(f"  blocker:  {blocker}")
print("Lesson: demos argue for a pilot; limits decide against production.")
print("A score never overrides a hard blocker.")
