"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def locked(path, package):
    entries = json.loads((ROOT / path).read_text(encoding="utf-8"))["packages"]
    entry = entries["node_modules/" + package]
    if not entry.get("integrity", "").startswith("sha512-"):
        raise ValueError(f"Missing integrity for {package}")
    return [entry["version"]]


class DependencySecurity(unittest.TestCase):
    def test_fastify(self):
        values = locked("package-lock.json", "fastify")
        self.assertTrue(values, "Missing fastify")
        for value in values:
            self.assertGreaterEqual(version(value), version("5.12.6"))

    def test_fastify_static(self):
        values = locked("package-lock.json", "@fastify/static")
        self.assertTrue(values, "Missing @fastify/static")
        for value in values:
            self.assertGreaterEqual(version(value), version("10.1.12"))

    def test_minimatch(self):
        values = locked("package-lock.json", "minimatch")
        self.assertTrue(values, "Missing minimatch")
        for value in values:
            self.assertGreaterEqual(version(value), version("11.0.12"))

    def test_better_auth(self):
        values = locked("package-lock.json", "better-auth")
        self.assertTrue(values, "Missing better-auth")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.7.15"))

    def test_better_auth_drizzle_adapter(self):
        values = locked("package-lock.json", "@better-auth/drizzle-adapter")
        self.assertTrue(values, "Missing @better-auth/drizzle-adapter")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.7.15"))

    def test_nodemailer(self):
        values = locked("package-lock.json", "nodemailer")
        self.assertTrue(values, "Missing nodemailer")
        for value in values:
            self.assertGreaterEqual(version(value), version("10.1.4"))

    def test_fast_uri(self):
        values = locked("package-lock.json", "fast-uri")
        self.assertTrue(values, "Missing fast-uri")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.2.3"))

    def test_ajv_node_modules_fast_uri(self):
        values = locked("package-lock.json", "ajv/node_modules/fast-uri")
        self.assertTrue(values, "Missing ajv/node_modules/fast-uri")
        for value in values:
            self.assertGreaterEqual(version(value), version("3.1.9"))

    def test_vite(self):
        values = locked("package-lock.json", "vite")
        self.assertTrue(values, "Missing vite")
        for value in values:
            self.assertGreaterEqual(version(value), version("8.2.4"))

    def test_vitest(self):
        values = locked("package-lock.json", "vitest")
        self.assertTrue(values, "Missing vitest")
        for value in values:
            self.assertGreaterEqual(version(value), version("5.0.5"))

    def test_vitest_mocker(self):
        values = locked("package-lock.json", "@vitest/mocker")
        self.assertTrue(values, "Missing @vitest/mocker")
        for value in values:
            self.assertGreaterEqual(version(value), version("5.0.5"))

    def test_source_map_js(self):
        values = locked("package-lock.json", "source-map-js")
        self.assertTrue(values, "Missing source-map-js")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.2.2"))

    def test_nested_brace_expansion(self):
        packages = json.loads((ROOT / "package-lock.json").read_text())["packages"]
        floors = {1: (1, 1, 21), 2: (2, 1, 7), 3: (3, 0, 9), 4: (5, 0, 12), 5: (5, 0, 12)}
        found = [key for key in packages if key.endswith("/brace-expansion")]
        self.assertTrue(found)
        for key in found:
            with self.subTest(path=key):
                self.assertTrue(packages[key]["resolved"].startswith(
                    "https://registry.npmjs.org/brace-expansion/-/"))
                resolved = version(packages[key]["version"])
                self.assertGreaterEqual(resolved, floors.get(resolved[0], (6,)))


if __name__ == "__main__":
    unittest.main()
