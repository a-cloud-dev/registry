import hashlib
import io
import json
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path

from check_acpkg import inspect

ROOT = Path(__file__).resolve().parents[1]
REPO = "a-cloud-dev/plugins"


def run(*args):
    return subprocess.check_output(args, text=True)


def import_package(package, tag, root=ROOT):
    manifest = inspect(package)
    pid, version = manifest["id"], manifest["version"]
    if tag != f"{pid}-v{version}":
        raise ValueError("Release tag does not match package")
    destination = root / "packages" / package.name
    if destination.exists():
        if destination.read_bytes() != package.read_bytes():
            raise ValueError(f"Published version changed: {package.name}")
        return False
    data = subprocess.check_output(["zstd", "-d", "-q", "-c", str(package)])
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        assets = {}
        selected = [("README.md", "README.md"), (manifest["icon"], "icon.svg")]
        selected.extend((shot, Path(shot).name) for shot in manifest.get("screenshots", []))
        if manifest.get("video"):
            selected.append((manifest["video"], Path(manifest["video"]).name))
        for source, target in selected:
            if source in archive.getnames():
                member = archive.getmember(source)
                if member.isfile():
                    assets[target] = archive.extractfile(member).read()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(package.read_bytes())
    asset_dir = root / "packages" / pid
    asset_dir.mkdir(exist_ok=True)
    for name, content in assets.items():
        (asset_dir / name).write_bytes(content)
    return True


def main():
    pages = json.loads(run("gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"))
    releases = [release for page in pages for release in page]
    for release in reversed(releases):
        if release["draft"] or release["prerelease"]:
            continue
        tag = release["tag_name"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*-v[0-9]+\.[0-9]+\.[0-9]+", tag):
            continue
        pid, version = tag.rsplit("-v", 1)
        name = f"{pid}-{version}.acpkg"
        assets = {asset["name"] for asset in release["assets"]}
        if not {name, name + ".sha256"} <= assets:
            continue
        existing = ROOT / "packages" / name
        if existing.exists():
            continue
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(
                ["gh", "release", "download", tag, "--repo", REPO, "--dir", temp,
                 "--pattern", name, "--pattern", name + ".sha256"], check=True,
            )
            package = Path(temp) / name
            checksum = (Path(temp) / (name + ".sha256")).read_text().split()
            if checksum != [hashlib.sha256(package.read_bytes()).hexdigest(), name]:
                raise ValueError(f"Checksum mismatch: {name}")
            import_package(package, tag)


if __name__ == "__main__":
    main()
