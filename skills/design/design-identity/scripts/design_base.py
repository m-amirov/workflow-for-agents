#!/usr/bin/env python3
"""Read-only, offline bridge to an explicitly authorized local Design Base checkout."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

AXES = ("structure", "typography", "palette", "density", "geometry", "imagery", "motion")
SHA = re.compile(r"^[0-9a-f]{40}$")
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")

def default_config() -> Path:
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "DesignBase" / "connection.json"
    return Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "design-base" / "connection.json"

def identity(payload: object) -> dict:
    if not isinstance(payload, dict) or not ID.fullmatch(str(payload.get("id",""))):
        raise ValueError("invalid identity")
    axes = payload.get("axes")
    if not isinstance(axes, dict) or set(axes) != set(AXES):
        raise ValueError("invalid axes")
    normalized = {}
    for axis, value in axes.items():
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= 160:
            raise ValueError("invalid axis")
        norm = " ".join(value.casefold().split())
        if norm.startswith("replace-with-"):
            raise ValueError("placeholder axis")
        normalized[axis] = norm
    return {"id":payload["id"], "axes":normalized, "status":payload.get("status")}

def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(root), *args], check=True,
        encoding="utf-8", capture_output=True, timeout=15)
    return result.stdout.strip()

def inspect(config: Path, candidate: Path | None = None) -> dict:
    if not config.is_file():
        return {"status":"NOT_CONFIGURED","comparison":"NOT_RUN","reason":"No authorized local design connection."}
    stage = "configuration"
    try:
        cfg = json.loads(config.read_text(encoding="utf-8-sig"))
        if not isinstance(cfg, dict) or set(cfg) != {"schema","root","revision"} or cfg["schema"] != 1:
            raise ValueError("invalid config")
        revision = cfg["revision"]
        if not isinstance(revision, str) or not SHA.fullmatch(revision):
            raise ValueError("invalid revision")
        root = Path(cfg["root"])
        if not root.is_absolute() or not root.is_dir():
            raise ValueError("invalid root")
        stage = "revision"
        if Path(git(root,"rev-parse","--show-toplevel")).resolve() != root.resolve():
            raise ValueError("not repo root")
        if git(root,"rev-parse","HEAD") != revision or git(root,"status","--porcelain","--untracked-files=all"):
            raise ValueError("revision or worktree mismatch")
        stage = "library"
        paths = git(root,"ls-tree","-r","--name-only",revision,"--","library/fingerprints").splitlines()
        records = []
        ids = set()
        for path in paths:
            p = PurePosixPath(path)
            if p.parent.as_posix() != "library/fingerprints" or p.suffix != ".json":
                continue
            if len(records) >= 100:
                raise ValueError("too many prior identities")
            item = identity(json.loads(git(root,"show",f"{revision}:{path}")))
            if item["id"] != p.stem or item["id"] in ids:
                raise ValueError("identity mismatch")
            ids.add(item["id"])
            if item["status"] in {"APPROVED","VERIFIED"}:
                records.append(item)
        if not records:
            return {"status":"READY","revision_verified":True,"identities":0,"comparison":"NOT_RUN_NO_PRIOR"}
        result = {"status":"READY","revision_verified":True,"identities":len(records),"comparison":"NOT_RUN_NO_CANDIDATE"}
        if candidate is not None:
            stage = "candidate"
            current = identity(json.loads(candidate.read_text(encoding="utf-8-sig")))
            matches = []
            for prior in records:
                if prior["id"] == current["id"]:
                    continue
                hits = [axis for axis in AXES if prior["axes"][axis] == current["axes"][axis]]
                matches.append(hits)
            review = [h for h in matches if len(h) >= 4 or {"structure","typography"} <= set(h)]
            result["comparison"] = {"status":"REVIEW" if review else "NO_FLAG" if matches else "NOT_RUN_NO_PRIOR",
                "compared":len(matches),"max_matches":max(map(len,matches),default=0),
                "review_count":len(review),"review_axes":sorted({a for h in review for a in h})}
        return result
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return {"status":"BLOCKED","comparison":"NOT_RUN","stage":stage,"reason":"Local connection, revision or data could not be verified."}

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=default_config())
    p.add_argument("--candidate",type=Path)
    args = p.parse_args()
    result = inspect(args.config,args.candidate)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"] == "READY" else 2

if __name__ == "__main__":
    raise SystemExit(main())
