from adoption_readiness.core import (
    ToolProfile, UseCase, PREVIEW, platform_compatible, bootstrap_estimate,
    hard_blockers, readiness_score, assess, gate,
)

P = ToolProfile()

def test_preview_facts_recorded():
    assert PREVIEW["research_preview"] and not PREVIEW["maintained"]
    assert PREVIEW["bootstrap_hours"] == (4, 6)
    assert PREVIEW["toolchain"] == ("gcc", "Bazelisk", "rustup")

def test_matching_platform_compatible():
    ok, reasons = platform_compatible(P, UseCase(name="pilot"))
    assert ok and reasons == ()

def test_wrong_os_blocked():
    ok, reasons = platform_compatible(P, UseCase(name="x", os="macos"))
    assert not ok and any("linux" in r for r in reasons)

def test_wrong_arch_blocked():
    ok, _ = platform_compatible(P, UseCase(name="x", arch="arm64"))
    assert not ok

def test_missing_avx2_blocked():
    ok, reasons = platform_compatible(P, UseCase(name="x", avx2=False))
    assert not ok and any("AVX2" in r for r in reasons)

def test_glibc_need_blocked():
    ok, reasons = platform_compatible(P, UseCase(name="x", needs_glibc=True))
    assert not ok and any("glibc" in r for r in reasons)

def test_registry_need_blocked():
    ok, reasons = platform_compatible(P, UseCase(name="x", needs_registry=True))
    assert not ok and any("registry" in r for r in reasons)

def test_bootstrap_fits_big_machine():
    est = bootstrap_estimate(P, UseCase(name="pilot"))
    assert est["fits"] and est["hours"] == (4, 6) and est["disk_gib_needed"] == 10

def test_bootstrap_fails_small_machine():
    est = bootstrap_estimate(P, UseCase(name="x", machine_memory_gib=8))
    assert not est["fits"]

def test_bootstrap_fails_without_team_time():
    est = bootstrap_estimate(P, UseCase(name="x", team_hours_available=2))
    assert not est["fits"]

def test_offline_pilot_has_no_blockers():
    assert hard_blockers(P, UseCase(name="pilot")) == ()

def test_production_blocked_by_preview_and_maintenance():
    blockers = hard_blockers(P, UseCase(name="prod", production=True, offline_pilot=False))
    assert any("research preview" in b for b in blockers)
    assert any("not maintained" in b for b in blockers)

def test_untrusted_input_blocked_by_known_holes():
    blockers = hard_blockers(P, UseCase(name="x", untrusted_input=True))
    assert any("known holes" in b for b in blockers)

def test_critical_blocked_without_audit():
    blockers = hard_blockers(P, UseCase(name="x", safety_or_money_critical=True))
    assert any("not audited" in b for b in blockers)

def test_pilot_verdict_capped_at_offline_only():
    r = assess(P, UseCase(name="pilot"))
    assert r["verdict"] == "PILOT_OFFLINE_ONLY"

def test_production_verdict_not_ready_despite_score():
    r = assess(P, UseCase(name="prod", production=True, untrusted_input=True,
                          safety_or_money_critical=True, offline_pilot=False))
    assert r["verdict"] == "NOT_READY" and len(r["blockers"]) >= 4

def test_score_penalises_preview_state():
    assert readiness_score(P, UseCase(name="pilot")) == 25.0

def test_score_drops_further_off_platform():
    assert readiness_score(P, UseCase(name="x", os="macos")) == 0.0

def test_mature_tool_could_be_ready():
    mature = ToolProfile(research_preview=False, maintained=True,
                         audited=True, known_holes=False)
    r = assess(mature, UseCase(name="prod", production=True, offline_pilot=False))
    assert r["verdict"] == "READY_WITH_GUARDRAILS" and r["score"] == 100.0

def test_gate_passes():
    ok, lines = gate()
    assert ok and len(lines) == 3
