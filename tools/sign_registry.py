import hashlib
import io
import json
import os
import subprocess
import tarfile
import time
import tomllib
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGES_DIR = ROOT / "packages"
RAW_BASE = "https://raw.githubusercontent.com/a-cloud-dev/registry/main"


def read_manifest_from_acpkg(acpkg_path: Path) -> dict:
    tar_bytes = subprocess.check_output(["zstd", "-d", "-q", "-c", str(acpkg_path)])
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as tar:
        names = set(tar.getnames())
        target = "manifest.toml" if "manifest.toml" in names else "plugin.toml"
        member = tar.getmember(target)
        f = tar.extractfile(member)
        assert f is not None
        return tomllib.loads(f.read().decode("utf-8"))


def main():
    secret_hex = os.environ["REGISTRY_SIGNING_KEY"].strip()
    priv = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret_hex))
    pub_hex = priv.public_key().public_bytes_raw().hex()

    expected_pub = (ROOT / "public.key").read_text().strip()
    if pub_hex != expected_pub:
        raise RuntimeError(f"Signing key public key {pub_hex} != public.key {expected_pub}")
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_hex))

    latest_by_id: dict[str, tuple[tuple[int, ...], Path, dict]] = {}
    for acpkg in sorted(PACKAGES_DIR.glob("*.acpkg")):
        manifest = read_manifest_from_acpkg(acpkg)
        pid = manifest["id"]
        ver_tuple = tuple(int(x) for x in manifest["version"].split("-")[0].split("."))
        prev = latest_by_id.get(pid)
        if prev is None or ver_tuple > prev[0]:
            latest_by_id[pid] = (ver_tuple, acpkg, manifest)

    entries = []
    for pid in sorted(latest_by_id):
        _, acpkg, manifest = latest_by_id[pid]
        raw = acpkg.read_bytes()
        sha256 = hashlib.sha256(raw).hexdigest()
        sig = priv.sign(raw)
        pub.verify(sig, raw)

        pkg_asset_dir = PACKAGES_DIR / pid
        icon_url = None
        if (pkg_asset_dir / "icon.svg").is_file():
            icon_url = f"{RAW_BASE}/packages/{pid}/icon.svg"

        readme_url = None
        if (pkg_asset_dir / "README.md").is_file():
            readme_url = f"{RAW_BASE}/packages/{pid}/README.md"

        screenshots = []
        for shot in manifest.get("screenshots", []):
            rel = Path(shot).name
            if (pkg_asset_dir / rel).is_file():
                screenshots.append(f"{RAW_BASE}/packages/{pid}/{rel}")

        video_url = None
        if manifest.get("video"):
            rel = Path(manifest["video"]).name
            if (pkg_asset_dir / rel).is_file():
                video_url = f"{RAW_BASE}/packages/{pid}/{rel}"

        network = manifest.get("network", {})
        caps = manifest.get("capabilities", {})
        home_url = manifest.get("home") or f"/apps/{pid}"

        entries.append(
            {
                "id": pid,
                "name": manifest["name"],
                "version": manifest["version"],
                "description": manifest["description"],
                "author": manifest.get("author", "a-cloud-dev/plugins"),
                "category": manifest.get("category", "productivity"),
                "runtime": manifest.get("runtime", "wasm"),
                "minZone": network.get("default_min_zone", "public"),
                "dependsOn": network.get("depends_on", []),
                "scopes": caps.get("scopes", []),
                "httpHosts": caps.get("http", []),
                "iconUrl": icon_url,
                "screenshots": screenshots,
                "videoUrl": video_url,
                "readmeUrl": readme_url,
                "homeUrl": home_url,
                "downloadUrl": f"{RAW_BASE}/packages/{acpkg.name}",
                "sha256": sha256,
                "signatureEd25519": sig.hex(),
            }
        )

    index_obj = {
        "version": 1,
        "name": "a.cloud Official Registry",
        "generated_at": int(time.time()),
        "public_key_ed25519": pub_hex,
        "packages": entries,
    }
    index_bytes = json.dumps(index_obj, indent=2).encode("utf-8")
    (ROOT / "index.json").write_bytes(index_bytes)
    index_sig = priv.sign(index_bytes)
    pub.verify(index_sig, index_bytes)
    (ROOT / "index.json.sig").write_text(index_sig.hex() + "\n")
    print(f"Signed {len(entries)} packages and index.json with key {pub_hex[:12]}...")


if __name__ == "__main__":
    main()
