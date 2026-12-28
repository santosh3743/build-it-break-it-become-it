"""Post 18: the public path. Runs from capstone/ (CI: cd capstone && pytest)."""
import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import demo_twin  # noqa: E402
import smoke  # noqa: E402


def test_smoke_test_passes_over_http():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert smoke.main([]) == 0
    assert "FAIL" not in buf.getvalue()


def test_demo_runs_every_part():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        demo_twin.main([])
    out = buf.getvalue()
    for marker in ("Post 14", "Post 15", "Post 16", "Post 17", "Post 18", "checks passed", "Sources:"):
        assert marker in out, marker


def test_docker_and_playbook_present():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    docker = open(os.path.join(here, "Dockerfile")).read()
    assert "USER twin" in docker and "serve.py" in docker
    assert os.path.isfile(os.path.join(here, "reinvention-playbook.md"))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
