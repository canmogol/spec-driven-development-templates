"""Cases for scripts/check_toolchains.py, with stand-in release feeds as file:// URLs."""
import json
import os
import pathlib
import tempfile
import unittest

from support import run_script, write_tree

RUST = '[pkg.cargo]\nversion = "0.101.0 (abc 2026-11-25)"\n\n[pkg.rust]\nversion = "1.100.1 (20ddd0171 2026-11-25)"\n'
NODE = json.dumps([{"version": "v27.0.0-alpha.0", "lts": False}, {"version": "v26.15.0", "lts": "Lithium"},
                   {"version": "v24.20.0", "lts": "Krypton"}])
GO = json.dumps([{"version": "go1.27.5", "stable": True}, {"version": "go1.26.12", "stable": True},
                 {"version": "go1.28rc1", "stable": False}])
MAVEN = ("<metadata><versioning><versions><version>3.9.11</version><version>3.10.3</version>"
         "<version>4.0.0-rc-7</version></versions></versioning></metadata>")
WRAPPER = ("distributionType=only-script\ndistributionUrl=https://repo.maven.apache.org/maven2/org/apache/maven/"
           "apache-maven/{v}/apache-maven-{v}-bin.zip\n")
CURRENT = {
    "backend/rust-toolchain.toml": '[toolchain]\nchannel = "1.100.1"\n',
    "frontend/.nvmrc": "26.15.0\n",
    "cli/go.mod": "module x\n\ngo 1.27.5\n",
    "backend/.mvn/wrapper/maven-wrapper.properties": WRAPPER.format(v="3.10.3"),
}


class CheckToolchainsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.feeds = os.path.join(self.tmp.name, "feeds")
        self.root = os.path.join(self.tmp.name, "project")
        os.makedirs(self.root)
        write_tree(self.feeds, {"rust.toml": RUST, "node.json": NODE, "go.json": GO, "maven.xml": MAVEN})

    def tearDown(self):
        self.tmp.cleanup()

    def feed_args(self, **override):
        files = {"rust": "rust.toml", "node": "node.json", "go": "go.json", "maven": "maven.xml"}
        args = []
        for name, file in files.items():
            url = override.get(name) or pathlib.Path(self.feeds, file).as_uri()
            args += ["--feed", f"{name}={url}"]
        return args

    def run_on(self, tree, **override):
        write_tree(self.root, tree)
        return run_script("check_toolchains.py", [*self.feed_args(**override), self.root])

    def test_current_pins_pass(self):
        code, out = self.run_on(CURRENT)
        self.assertEqual(0, code, out)
        self.assertIn("backend/rust-toolchain.toml: rust 1.100.1 is current", out)
        self.assertIn("frontend/.nvmrc: node 26.15.0 is current (newest 26.15.0)", out)
        self.assertIn("cli/go.mod: go 1.27.5 is current", out)
        self.assertIn("maven-wrapper.properties: maven 3.10.3 is current (newest 3.10.3)", out)

    def test_each_old_pin_fails_and_says_what_to_bump(self):
        cases = (
            ({"rust-toolchain.toml": '[toolchain]\nchannel = "1.99.0"\n'},
             'rust 1.99.0 is behind 1.100.1: set channel = "1.100.1"'),
            ({".nvmrc": "v26.14.2\n"}, "node 26.14.2 is behind 26.15.0: write 26.15.0 to .nvmrc"),
            ({"go.mod": "module x\n\ngo 1.26.12\n"}, "go 1.26.12 is behind 1.27.5: run go mod edit -go=1.27.5"),
            ({".mvn/wrapper/maven-wrapper.properties": WRAPPER.format(v="3.9.11")},
             "maven 3.9.11 is behind 3.10.3: set distributionUrl to apache-maven-3.10.3-bin.zip"),
        )
        for tree, message in cases:
            with self.subTest(message=message):
                with tempfile.TemporaryDirectory() as root:
                    write_tree(root, tree)
                    code, out = run_script("check_toolchains.py", [*self.feed_args(), root])
                self.assertEqual(1, code, out)
                self.assertIn(message, out)

    def test_prereleases_and_newer_lines_are_not_newest(self):
        code, out = self.run_on({".nvmrc": "27.0.0\n", "go.mod": "module x\n\ngo 1.27\n"})
        self.assertEqual(0, code, out)
        self.assertIn("node 27.0.0 is current (newest 26.15.0)", out)
        self.assertIn("go 1.27 is current (newest 1.27.5)", out)

    def test_maven_is_compared_within_its_major_line(self):
        feed = ("<metadata><versioning><versions><version>3.9.11</version><version>3.10.3</version>"
                "<version>4.0.0</version><version>4.1.0-rc-1</version></versions></versioning></metadata>")
        write_tree(self.feeds, {"major.xml": feed})
        url = pathlib.Path(self.feeds, "major.xml").as_uri()
        props = ".mvn/wrapper/maven-wrapper.properties"
        code, out = self.run_on({props: WRAPPER.format(v="3.10.3")}, maven=url)
        self.assertEqual(0, code, out)
        self.assertIn("maven 3.10.3 is current (newest 3.10.3; 4.0.0 is a new major line, a deliberate upgrade)", out)
        code, out = self.run_on({props: WRAPPER.format(v="3.9.11")}, maven=url)
        self.assertEqual(1, code, out)
        self.assertIn("maven 3.9.11 is behind 3.10.3: set distributionUrl to apache-maven-3.10.3-bin.zip", out)
        code, out = self.run_on({props: WRAPPER.format(v="4.0.0")}, maven=url)
        self.assertEqual(0, code, out)
        self.assertIn("maven 4.0.0 is current (newest 4.0.0)", out)

    def test_only_files_that_exist_are_checked(self):
        code, out = self.run_on({"README.md": "x\n"})
        self.assertEqual(0, code, out)
        self.assertIn("no toolchain pins found", out)

    def test_built_and_downloaded_folders_are_skipped(self):
        code, out = self.run_on({"node_modules/x/.nvmrc": "18.0.0\n", "target/go.mod": "go 1.20.1\n"})
        self.assertEqual(0, code, out)

    def test_a_pin_that_is_no_version_is_skipped(self):
        code, out = self.run_on({".nvmrc": "lts/*\n", "rust-toolchain.toml": '[toolchain]\nchannel = "stable"\n'})
        self.assertEqual(0, code, out)
        self.assertIn(".nvmrc: node pin 'lts/*' is no version; skipped", out)
        self.assertIn("rust pin 'stable' is no version; skipped", out)

    def test_an_unreachable_feed_is_unknown_and_does_not_fail(self):
        code, out = self.run_on({".nvmrc": "1.0.0\n", "go.mod": "go 1.0.1\n"}, node="https://127.0.0.1:9/index.json",
                                go=pathlib.Path(self.feeds, "missing.json").as_uri())
        self.assertEqual(0, code, out)
        self.assertIn(".nvmrc: node 1.0.0, newest unknown (can't read https://127.0.0.1:9/index.json", out)
        self.assertIn("go.mod: go 1.0.1, newest unknown", out)

    def test_an_unexpected_feed_is_unknown(self):
        write_tree(self.feeds, {"bad.json": "{not json", "bad.toml": "[pkg.cargo]\n", "bad.xml": "<metadata"})
        code, out = self.run_on(CURRENT, node=pathlib.Path(self.feeds, "bad.json").as_uri(),
                                rust=pathlib.Path(self.feeds, "bad.toml").as_uri(),
                                maven=pathlib.Path(self.feeds, "bad.xml").as_uri())
        self.assertEqual(0, code, out)
        self.assertIn("unexpected Node index", out)
        self.assertIn("no [pkg.rust] version", out)
        self.assertIn("unexpected Maven metadata", out)
        self.assertIn("cli/go.mod: go 1.27.5 is current", out)

    def test_a_bad_feed_option_is_refused(self):
        code, out = run_script("check_toolchains.py", ["--feed", "python=https://example.invalid", self.root])
        self.assertEqual(2, code, out)
        self.assertIn("NAME one of rust, node, go, maven", out)

    def test_the_default_feeds_are_https(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("ct", os.path.join(os.path.dirname(__file__), "..",
                                                                         "check_toolchains.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertTrue(all(url.startswith("https://") for url in module.FEEDS.values()))
        self.assertEqual({"rust", "node", "go", "maven"}, set(module.FEEDS))


if __name__ == "__main__":
    unittest.main()
