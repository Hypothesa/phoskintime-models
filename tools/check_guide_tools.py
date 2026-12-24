"""CI: the released KinOpt and TFOpt fit the guide's invented study, and phoskintime accepts their bundles without an override.

    python tools/check_guide_tools.py [kinopt command] [tfopt command]      # default: uvx, each tool in its own environment

By default each runs in its own environment, as a user without the kit would run it; CI also gives this
environment's own CLIs (the kit depends on both)."""
import os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples" / "guide"))
KINOPT, TFOPT = "uvx --python 3.13 kinopt@0.14.0", "uvx --python 3.13 tfopt@0.4.0"


def main(kinopt=KINOPT, tfopt=TFOPT) -> int:
    import make_study, tomlkit
    from phoskintime import study
    with tempfile.TemporaryDirectory() as work:
        folder = make_study.make_study(Path(work) / "s")
        config = tomlkit.parse((folder / "config.toml").read_text())
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "VIRTUAL_ENV")}
        for tool, command in (("kinopt", kinopt), ("tfopt", tfopt)):
            own = shutil.copytree(folder, Path(work) / tool)          # each reads the study as you wrote it
            subprocess.run([*shlex.split(command), "run", str(own), "--condition", "ligand", "--n-starts", "4", "--no-plots", "--no-report"],
                           env=env, cwd=work, check=True, stdout=subprocess.DEVNULL)
            bundle, = own.glob(f"results_{tool}/*.zip")
            shutil.copy(bundle, folder)
            config["study"][tool] = bundle.name
        (folder / "config.toml").write_text(tomlkit.dumps(config))
        report = study.check(folder)
    found = report["validation"]
    print("\n".join(["KinOpt and TFOpt bundles in the guide's study:", *found["errors"], *found["warnings"]]))
    return 0 if report["ok"] and not any("mismatch" in w or "not_compared" in w for w in found["warnings"]) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
