import subprocess


def test_merge_prep_sha_drift_logic(tmp_path):
    """
    Test the SHA drift guard from .github/workflows/agent-merge-prep.yml.

    Verifies that the success step refuses to stamp merge-prep-status on a
    SHA that contains external (non-merge-prep) commits pushed during the
    agent's run. Stamping success on unreviewed code would greenlight
    auto-merge on commits the agent never saw.
    """
    script_path = tmp_path / "drift_logic.sh"

    # Core SHA-drift logic extracted from the success step. TOTAL/TRAILED
    # would normally come from the GitHub compare API; here we pass them
    # directly to exercise the branching.
    script_content = r"""#!/bin/bash
REVIEWED_SHA="$1"
CURRENT_SHA="$2"
TOTAL="$3"
TRAILED="$4"

if [ "$CURRENT_SHA" = "$REVIEWED_SHA" ]; then
  TARGET_SHA="$REVIEWED_SHA"
  echo "HEAD unchanged since dispatch ($REVIEWED_SHA)"
else
  if [ "$TOTAL" -gt 0 ] && [ "$TOTAL" = "$TRAILED" ]; then
    TARGET_SHA="$CURRENT_SHA"
    echo "All $TOTAL intervening commits are merge-prep's own — stamping current HEAD ($CURRENT_SHA)"
  else
    EXTERNAL=$((TOTAL - TRAILED))
    echo "WARNING: $EXTERNAL external commit(s) pushed during merge-prep run"
    echo "Refusing to stamp merge-prep-status on unreviewed code."
    exit 0
  fi
fi

echo "TARGET_SHA=$TARGET_SHA"
"""
    script_path.write_text(script_content)
    script_path.chmod(0o755)

    def run_logic(reviewed, current, total, trailed):
        result = subprocess.run(
            [str(script_path), reviewed, current, str(total), str(trailed)],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    # Case 1: HEAD unchanged. Stamp on REVIEWED_SHA.
    output = run_logic("aaa111", "aaa111", 0, 0)
    assert "HEAD unchanged" in output
    assert "TARGET_SHA=aaa111" in output

    # Case 2: HEAD moved, but every intervening commit is merge-prep's own.
    # Safe to stamp on CURRENT_SHA.
    output = run_logic("aaa111", "bbb222", 2, 2)
    assert "All 2 intervening commits are merge-prep's own" in output
    assert "TARGET_SHA=bbb222" in output

    # Case 3 (THE BUG): HEAD moved due to an external commit.
    # MUST refuse to stamp success — the new HEAD was not reviewed.
    output = run_logic("aaa111", "ccc333", 2, 1)
    assert "1 external commit(s) pushed during merge-prep run" in output
    assert "Refusing to stamp" in output
    assert "TARGET_SHA=" not in output  # never set; never stamped

    # Case 4: HEAD moved entirely from external commits (no merge-prep activity).
    # MUST refuse.
    output = run_logic("aaa111", "ddd444", 3, 0)
    assert "3 external commit(s) pushed" in output
    assert "Refusing to stamp" in output
    assert "TARGET_SHA=" not in output
