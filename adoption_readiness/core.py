"""Adoption readiness: platform, bootstrap cost, and known-hole gates.

Fictional, offline, standard library only. A teaching simulation of an
adoption review for a research-preview verified language. It is not
Rattle, it installs nothing, and its numbers are the reported preview
constraints supplied as data, not measurements.
"""
from dataclasses import dataclass

__all__ = [
    "ToolProfile", "UseCase", "platform_compatible", "bootstrap_estimate",
    "hard_blockers", "readiness_score", "assess", "gate",
]

# Reported research-preview constraints, supplied as data for the review.
PREVIEW = dict(
    research_preview=True, maintained=False, audited=False, known_holes=True,
    platform="x86-64 Linux, AVX2 only", glibc=False, package_registry=False,
    build_system="Bazel monorepo", bootstrap_hours=(4, 6),
    bootstrap_cores=12, bootstrap_memory_gib=32,
    first_build_memory_gib=16, disk_gib=10,
    toolchain=("gcc", "Bazelisk", "rustup"),
)

@dataclass
class ToolProfile:
    name: str = "verified-language preview"
    research_preview: bool = True
    maintained: bool = False
    audited: bool = False
    known_holes: bool = True
    os: str = "linux"
    arch: str = "x86-64"
    avx2: bool = True
    needs_glibc: bool = False
    needs_registry: bool = False
    bootstrap_hours: tuple = (4, 6)
    bootstrap_cores: int = 12
    bootstrap_memory_gib: int = 32
    first_build_memory_gib: int = 16
    disk_gib: int = 10

@dataclass
class UseCase:
    name: str
    production: bool = False
    untrusted_input: bool = False
    safety_or_money_critical: bool = False
    offline_pilot: bool = True
    team_hours_available: float = 40.0
    machine_cores: int = 12
    machine_memory_gib: int = 32
    machine_disk_gib: int = 50
    os: str = "linux"
    arch: str = "x86-64"
    avx2: bool = True
    needs_glibc: bool = False
    needs_registry: bool = False

def platform_compatible(profile, use):
    """(ok, reasons): the preview runs in exactly one place."""
    reasons = []
    if use.os != profile.os:
        reasons.append(f"requires {profile.os}, use case is {use.os}")
    if use.arch != profile.arch:
        reasons.append(f"requires {profile.arch}, use case is {use.arch}")
    if not use.avx2:
        reasons.append("requires AVX2")
    if use.needs_glibc and not profile.needs_glibc:
        reasons.append("no glibc support in the preview")
    if use.needs_registry and not profile.needs_registry:
        reasons.append("no package registry in the preview")
    return (not reasons), tuple(reasons)

def bootstrap_estimate(profile, use):
    """Can this team and machine even reach a first build?"""
    low, high = profile.bootstrap_hours
    fits = (use.machine_cores >= profile.bootstrap_cores
            and use.machine_memory_gib >= profile.bootstrap_memory_gib
            and use.machine_disk_gib >= profile.disk_gib
            and use.team_hours_available >= high)
    return {"hours": (low, high), "cores_needed": profile.bootstrap_cores,
            "memory_gib_needed": profile.bootstrap_memory_gib,
            "first_build_memory_gib": profile.first_build_memory_gib,
            "disk_gib_needed": profile.disk_gib, "fits": fits}

def hard_blockers(profile, use):
    """Blockers cap the verdict no matter how exciting the demos are."""
    blockers = []
    ok, reasons = platform_compatible(profile, use)
    if not ok:
        blockers.extend(reasons)
    if use.production and profile.research_preview:
        blockers.append("research preview is not a production foundation")
    if use.production and not profile.maintained:
        blockers.append("not maintained: no fixes, no support path")
    if use.untrusted_input and profile.known_holes:
        blockers.append("known holes plus untrusted input")
    if use.safety_or_money_critical and not profile.audited:
        blockers.append("not audited: cannot carry safety or money-critical claims")
    if not bootstrap_estimate(profile, use)["fits"]:
        blockers.append("bootstrap does not fit team time or machine")
    return tuple(blockers)

def readiness_score(profile, use):
    """0-100 enthusiasm score. Deliberately separate from the verdict:
    a high score never overrides a hard blocker."""
    score = 100.0
    if profile.research_preview: score -= 25
    if not profile.maintained: score -= 20
    if not profile.audited: score -= 15
    if profile.known_holes: score -= 15
    if not platform_compatible(profile, use)[0]: score -= 25
    return max(0.0, score)

def assess(profile, use):
    blockers = hard_blockers(profile, use)
    score = readiness_score(profile, use)
    if blockers:
        verdict = "NOT_READY"
    elif use.offline_pilot:
        verdict = "PILOT_OFFLINE_ONLY"
    else:
        verdict = "READY_WITH_GUARDRAILS"
    return {"use_case": use.name, "verdict": verdict, "score": score,
            "blockers": blockers,
            "bootstrap": bootstrap_estimate(profile, use)}

def gate():
    profile = ToolProfile()
    pilot = UseCase(name="NorthHarvest offline contract pilot")
    production = UseCase(name="NorthHarvest production pricing service",
                         production=True, untrusted_input=True,
                         safety_or_money_critical=True, offline_pilot=False)
    wrong_platform = UseCase(name="arm64 macOS laptop trial",
                             os="macos", arch="arm64", avx2=False)
    results = [assess(profile, u) for u in (pilot, production, wrong_platform)]
    lines = [f"{r['use_case']}: verdict={r['verdict']} score={r['score']} "
             f"blockers={len(r['blockers'])}" for r in results]
    ok = (results[0]["verdict"] == "PILOT_OFFLINE_ONLY"
          and results[1]["verdict"] == "NOT_READY"
          and len(results[1]["blockers"]) >= 4
          and results[2]["verdict"] == "NOT_READY")
    return ok, lines
