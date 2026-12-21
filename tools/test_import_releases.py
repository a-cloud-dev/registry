import io
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

from check_acpkg import COMPRESSED_LIMIT, ENTRY_LIMIT, inspect
from import_releases import import_package


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / "sample-1.0.0.acpkg"

    def make_package(self, extra=None):
        data = io.BytesIO()
        files = {
            "manifest.toml": b'id="sample"\nversion="1.0.0"\nname="Sample"\nicon="assets/icon.svg"\n',
            "plugin.wasm": b"\x00asm\x01\x00\x00\x00",
            "assets/icon.svg": b"<svg/>",
            "README.md": b"Sample",
        }
        files.update(extra or {})
        with tarfile.open(fileobj=data, mode="w") as archive:
            for name, content in files.items():
                member = tarfile.TarInfo(name)
                member.size = len(content)
                archive.addfile(member, io.BytesIO(content))
        self.package.write_bytes(subprocess.check_output(["zstd", "-q", "-c"], input=data.getvalue()))

    def test_import_and_idempotence(self):
        self.make_package()
        target = self.root / "registry"
        self.assertTrue(import_package(self.package, "sample-v1.0.0", target))
        self.assertFalse(import_package(self.package, "sample-v1.0.0", target))
        self.assertEqual((target / "packages/sample/icon.svg").read_bytes(), b"<svg/>")

    def test_rejects_traversal_and_wrong_tag(self):
        self.make_package({"../escape": b"bad"})
        with self.assertRaises(ValueError):
            inspect(self.package)
        self.make_package()
        with self.assertRaises(ValueError):
            import_package(self.package, "other-v1.0.0", self.root)

    def test_rejects_missing_engine(self):
        self.make_package({"manifest.toml": b'id="sample"\nversion="1.0.0"\nicon="assets/icon.svg"\n[[contributes.editors]]\nmode="engine"\n'})
        with self.assertRaises(ValueError):
            inspect(self.package)

    def test_requires_template_files(self):
        manifest = b'id="sample"\nversion="1.0.0"\nicon="assets/icon.svg"\n[[contributes.editors]]\nid="latex"\n[[contributes.editors.templates]]\nid="article"\nmain="main.tex"\n'
        self.make_package({"manifest.toml": manifest})
        with self.assertRaises(ValueError):
            inspect(self.package)
        self.make_package({"manifest.toml": manifest, "assets/templates/latex/article/main.tex": b"Article"})
        self.assertEqual(inspect(self.package)["id"], "sample")

    def test_rejects_wrong_template_namespace(self):
        manifest = b'id="sample"\nversion="1.0.0"\n[[contributes.editors]]\nid="latex"\n[[contributes.editors.templates]]\nid="article"\nmain="main.tex"\n'
        self.make_package({"manifest.toml": manifest, "assets/templates/other/article/main.tex": b"Article"})
        with self.assertRaises(ValueError):
            inspect(self.package)

    def test_rejects_package_limits(self):
        self.make_package({f"assets/{i}": b"x" for i in range(ENTRY_LIMIT)})
        with self.assertRaises(ValueError):
            inspect(self.package)
        with self.package.open("wb") as stream:
            stream.truncate(COMPRESSED_LIMIT + 1)
        with self.assertRaises(ValueError):
            inspect(self.package)


if __name__ == "__main__":
    unittest.main()
