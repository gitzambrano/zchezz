"""Protect cross-agent repository contracts."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _body(path): return "\n".join(path.read_text(encoding="utf-8").splitlines()[1:]).strip()
def test_claude_md_points_to_agents_md():
    assert (ROOT/"AGENTS.md").is_file() and (ROOT/"CLAUDE.md").is_file()
    assert "@AGENTS.md" in (ROOT/"CLAUDE.md").read_text(encoding="utf-8")
def test_dual_family_contract_is_explicit():
    text=(ROOT/"AGENTS.md").read_text(encoding="utf-8")
    for token in ("`v327`","`v507`","engine/ACTIVE_ENGINE","GitHub Actions","latest.pt","`-march=native`","Makefile.portable","Makefile.native","publish-pages.yml"): assert token in text
