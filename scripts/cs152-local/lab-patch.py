#!/usr/bin/env python3
"""Save and idempotently apply student source patches for restored CS152 labs.

Diffs each lab's modified tracked text files against its baseline archive in
course/sources/<lab>.tar.gz so compatibility fixes bundled in the archive are
excluded and no duplicate source files need to live in the main repository.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BUNDLES = ROOT / "course/sources"
PATCHES = ROOT / "work/patches"
LABS = {
    "lab1": ROOT / "chipyard-cs152-sp23",
    "lab2": ROOT / "edu_cs152/lab2",
    "lab3": ROOT / "edu_cs152/lab3",
    "lab5": ROOT / "edu_cs152/lab5",
}


def git_repos(lab_root: Path) -> list[Path]:
    repos = []
    for root, dirs, files in os.walk(lab_root):
        current = Path(root)
        # Skip heavy generated/build directories.
        dirs[:] = [
            d for d in dirs
            if d not in ("generated-src", "output", "target", ".bloop", ".bsp", ".java_tmp", "obj_dir")
        ]
        if ".git" in dirs or ".git" in files:
            repos.append(current)
            if ".git" in dirs:
                dirs.remove(".git")
    return sorted(repos)


def candidate_modified_files(lab_root: Path) -> list[str]:
    found = set()
    for repo in git_repos(lab_root):
        proc = subprocess.run(
            ["git", "-C", str(repo), "diff", "--name-only"],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        if proc.returncode != 0:
            continue
        rel_repo = repo.relative_to(lab_root)
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            rel_path = (rel_repo / line).as_posix() if rel_repo != Path(".") else line
            full = lab_root / rel_path
            if full.is_file() and not full.is_symlink():
                found.add(rel_path)
    return sorted(found)


def read_baseline_files(lab: str, rel_paths: list[str]) -> dict[str, bytes]:
    wanted = {"payload/" + p: p for p in rel_paths}
    result = {}
    archive = BUNDLES / f"{lab}.tar.gz"
    with tarfile.open(archive, "r:gz") as tf:
        for member in tf:
            if member.name in wanted and member.isfile():
                handle = tf.extractfile(member)
                if handle is not None:
                    result[wanted[member.name]] = handle.read()
                if len(result) == len(wanted):
                    break
    return result


def save_lab(lab: str) -> None:
    lab_root = LABS[lab]
    if not lab_root.is_dir():
        print(f"SKIP {lab}: {lab_root} not found")
        return
    candidates = candidate_modified_files(lab_root)
    patch_file = PATCHES / f"{lab}.patch"
    if not candidates:
        if patch_file.exists():
            patch_file.unlink()
        print(f"CLEAN {lab}: no modified tracked files")
        return
    baselines = read_baseline_files(lab, candidates)
    chunks = []
    changed = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for rel in candidates:
            if rel not in baselines:
                continue
            base_bytes = baselines[rel]
            curr_bytes = (lab_root / rel).read_bytes()
            if base_bytes == curr_bytes:
                continue
            old_file = tmp_path / "a" / rel
            new_file = tmp_path / "b" / rel
            old_file.parent.mkdir(parents=True, exist_ok=True)
            new_file.parent.mkdir(parents=True, exist_ok=True)
            old_file.write_bytes(base_bytes)
            new_file.write_bytes(curr_bytes)
            proc = subprocess.run(
                ["git", "diff", "--no-index", "--no-prefix", "--binary", f"a/{rel}", f"b/{rel}"],
                cwd=tmp_path,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            if proc.returncode not in (0, 1):
                raise RuntimeError(f"git diff failed for {rel}: {proc.stderr}")
            if proc.stdout:
                chunks.append(proc.stdout)
                changed.append(rel)
    if not chunks:
        if patch_file.exists():
            patch_file.unlink()
        print(f"CLEAN {lab}: matches baseline bundle")
        return
    PATCHES.mkdir(parents=True, exist_ok=True)
    patch_file.write_text("".join(chunks), encoding="utf-8")
    print(f"SAVED {patch_file.relative_to(ROOT)} ({len(changed)} file(s): {', '.join(changed)})")


def patch_targets(patch_text: str) -> list[str]:
    targets = []
    for line in patch_text.splitlines():
        if line.startswith("+++ b/"):
            rel = line[len("+++ b/"):].split("\t", 1)[0]
            if rel not in targets:
                targets.append(rel)
    return targets


def apply_lab(lab: str) -> None:
    lab_root = LABS[lab]
    patch_file = PATCHES / f"{lab}.patch"
    if not patch_file.is_file():
        print(f"SKIP {lab}: no patch at {patch_file.relative_to(ROOT)}")
        return
    if not lab_root.is_dir():
        raise RuntimeError(f"Restore {lab} first: missing {lab_root}")
    patch_text = patch_file.read_text(encoding="utf-8")
    targets = patch_targets(patch_text)
    if not targets:
        print(f"SKIP {lab}: empty patch")
        return
    # Reset only the patched files back to the bundle baseline so apply is idempotent.
    baselines = read_baseline_files(lab, targets)
    for rel in targets:
        if rel not in baselines:
            raise RuntimeError(f"Baseline missing {rel} in {lab}.tar.gz")
        dest = lab_root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(baselines[rel])
    proc = subprocess.run(
        ["git", "apply", "--directory=" + str(lab_root.relative_to(ROOT)), str(patch_file)],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git apply failed for {lab}:\n{proc.stdout}")
    print(f"APPLIED {patch_file.relative_to(ROOT)} -> {lab_root.relative_to(ROOT)} ({', '.join(targets)})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("save", "apply"))
    parser.add_argument("lab", nargs="?", default="all", choices=("all", "lab1", "lab2", "lab3", "lab5"))
    args = parser.parse_args()
    selected = list(LABS.keys()) if args.lab == "all" else [args.lab]
    for lab in selected:
        if args.action == "save":
            save_lab(lab)
        else:
            apply_lab(lab)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
