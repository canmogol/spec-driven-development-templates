"""Cases for scripts/third_party_notices.py: license expressions and known texts, the allowlist and exceptions, the
notices it writes, `check` and `update`, and each ecosystem's reader against a small real project (Go, cargo and npm;
Maven through a stand-in `mvn`). A reader whose tool isn't installed is skipped."""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

from support import SCRIPTS, write_tree

spec = importlib.util.spec_from_file_location("third_party_notices", os.path.join(SCRIPTS, "third_party_notices.py"))
tpn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tpn)

# The texts the script reads for Apache-2.0 and copies for each license used: the project's own, or the templates'.
TEXTS = next(p for p in (os.path.join(os.path.dirname(SCRIPTS), "config", "license-texts"),
                         os.path.join(os.path.dirname(SCRIPTS), "common", "config", "license-texts"))
             if os.path.isdir(p))
ALLOWED = {"MIT", "Apache-2.0", "BSD-3-Clause", "Unicode-3.0"}
MIT = """MIT License

Copyright (c) 2020 Ada Lovelace
Copyright (c) [yyyy] [name of copyright owner]

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
BSD3 = """Copyright (c) 2012 The Go Authors. All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the
following conditions are met:

   * Redistributions of source code must retain the above copyright notice, this list of conditions and the
following disclaimer.
   * Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the
following disclaimer in the documentation and/or other materials provided with the distribution.
   * Neither the name of Google Inc. nor the names of its contributors may be used to endorse or promote products
derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES,
INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""


def read_text(name):
    with open(os.path.join(TEXTS, name), encoding="utf-8") as f:
        return f.read()


def pkg(ident, version="1.0.0", declared="MIT", files=None, **kw):
    return tpn.package(ident, version, declared, files if files is not None else {"LICENSE": MIT}, **kw)


def build(pkgs, settings=None, allowed=ALLOWED):
    return tpn.build("cli", pkgs, settings or {}, allowed, TEXTS)


def project(root, part="cli", settings=None, allowlist=None):
    """A project folder with the allowlist, the texts and a part's settings."""
    os.makedirs(os.path.join(root, "config"), exist_ok=True)
    shutil.copytree(TEXTS, os.path.join(root, "config", "license-texts"), dirs_exist_ok=True)
    write_tree(root, {
        "config/license-allowlist.json": json.dumps(allowlist or {
            "allowed": sorted(ALLOWED),
            "names": {"The Apache Software License, Version 2.0": "Apache-2.0", "MIT License": "MIT",
                      "The BSD License": {"https://opensource.org/licenses/BSD-3-Clause": "BSD-3-Clause"}}}),
        f"{part}/third-party-notices.json": json.dumps(settings or {"ecosystem": "npm"}),
    })


def run_main(*args, root, gen=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tpn.main(["third_party_notices.py", *args], root=root, **({"gen": gen} if gen else {}))
    return code, out.getvalue() + err.getvalue()


class ExpressionTest(unittest.TestCase):
    def test_an_or_takes_the_first_allowed_choice(self):
        self.assertEqual(["MIT"], tpn.choose(tpn.parse_expression("MIT OR Apache-2.0"), ALLOWED))
        self.assertEqual(["Apache-2.0"], tpn.choose(tpn.parse_expression("BSL-1.0 OR Apache-2.0"), ALLOWED))

    def test_an_and_needs_every_part(self):
        tree = tpn.parse_expression("(MIT OR Apache-2.0) AND Unicode-3.0")
        self.assertEqual(["MIT", "Unicode-3.0"], tpn.choose(tree, ALLOWED))
        self.assertIsNone(tpn.choose(tpn.parse_expression("MIT AND GPL-3.0-only"), ALLOWED))

    def test_cargo_slash_is_an_or_and_with_binds_its_exception(self):
        self.assertEqual(["MIT"], tpn.choose(tpn.parse_expression("MIT/Apache-2.0"), ALLOWED))
        gpl = "GPL-2.0-only WITH Classpath-exception-2.0"
        self.assertEqual([gpl], tpn.choose(tpn.parse_expression(gpl), {gpl}))
        self.assertIsNone(tpn.choose(tpn.parse_expression(gpl), {"GPL-2.0-only"}))
        self.assertEqual(["GPL-2.0-only", "Classpath-exception-2.0"], tpn.text_ids(gpl))

    def test_an_expression_that_does_not_parse_fails(self):
        for bad in ("", "MIT OR", "(MIT", "MIT AND AND Zlib", "MIT)", "MIT WITH", "MIT, Zlib"):
            with self.subTest(bad), self.assertRaises(tpn.NoticeError):
                tpn.parse_expression(bad)


class KnownLicenseTest(unittest.TestCase):
    def known(self, text):
        return tpn.known_license(text, TEXTS)

    def test_the_common_texts_are_told_apart(self):
        self.assertEqual("MIT", self.known(MIT))
        self.assertEqual("BSD-3-Clause", self.known(BSD3))
        bsd2 = BSD3.replace("   * Neither the name of Google Inc. nor the names of its contributors may be used to "
                            "endorse or promote products\nderived from this software without specific prior written "
                            "permission.\n", "")
        self.assertEqual("BSD-2-Clause", self.known(bsd2))
        self.assertEqual("ISC", self.known(read_text("ISC.txt")))
        self.assertEqual("0BSD", self.known(read_text("0BSD.txt")))

    def test_apache_is_read_with_or_without_its_appendix(self):
        full = read_text("Apache-2.0.txt")
        self.assertEqual("Apache-2.0", self.known(full))
        self.assertEqual("Apache-2.0", self.known(full.split("END OF TERMS AND CONDITIONS")[0]))

    def test_a_changed_or_other_text_is_not_known(self):
        self.assertIsNone(self.known(MIT + "\nThe Software may not be used for evil.\n"))
        self.assertIsNone(self.known(BSD3.replace("   * Neither", "   * All advertising materials mentioning "
                                                  "features or use of this software must display an "
                                                  "acknowledgement.\n   * Neither")))
        self.assertIsNone(self.known(read_text("GPL-2.0-only.txt")))
        self.assertIsNone(self.known(read_text("Apache-2.0.txt") + "\nAdditional restriction: no commercial use.\n"))


class LoopholeTest(unittest.TestCase):
    """T3: text that changes a license's terms is never taken for the known license."""

    def known(self, text):
        return tpn.known_license(text, TEXTS)

    def test_a_restriction_in_a_hole_is_not_mit(self):
        restricted = MIT.replace("THE AUTHORS OR\nCOPYRIGHT HOLDERS BE LIABLE",
                                 "THE AUTHORS OR\nCOPYRIGHT HOLDERS (THE SOFTWARE SHALL NOT BE USED BY ANY MILITARY)"
                                 " BE LIABLE")
        self.assertNotEqual(restricted, MIT)
        self.assertIsNone(self.known(restricted))
        long_hole = MIT.replace("THE AUTHORS OR\nCOPYRIGHT HOLDERS", "ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN")
        self.assertIsNone(self.known(long_hole))

    def test_a_restriction_on_a_copyright_line_is_not_mit(self):
        for line in ("Copyright (c) 2020 Ada Lovelace. THE SOFTWARE SHALL NOT BE USED BY ANY MILITARY.",
                     "Copyright (c) 2020 Ada Lovelace. Commercial redistribution prohibited.",
                     "(c) 2020 Ada; the software may not be sold"):
            with self.subTest(line):
                self.assertIsNone(self.known(MIT.replace("Copyright (c) 2020 Ada Lovelace", line)))
        self.assertEqual("MIT", self.known(MIT.replace("Copyright (c) 2020 Ada Lovelace",
                                                       "Copyright (c) 2020 Ada Inc. All rights reserved.")))

    def test_a_copyright_line_after_the_body_is_not_dropped(self):
        self.assertIsNone(self.known(MIT + "\nCopyright 2021 Ada, for use on weekdays only\n"))
        self.assertIsNone(self.known(MIT + "\nCopyright 2021 Ada\n"))

    def test_a_filled_in_apache_appendix_is_still_apache(self):
        full = read_text("Apache-2.0.txt").replace("Copyright [yyyy] [name of copyright owner]", "Copyright 2015 Ada")
        self.assertEqual("Apache-2.0", self.known(full))


# Real licenses' shapes (round 2): each recreated from the shape alone, not downloaded.
PQ = MIT.replace("MIT License\n\nCopyright (c) 2020 Ada Lovelace\nCopyright (c) [yyyy] [name of copyright owner]\n",
                 "Copyright (c) 2011-2013, 'pq' Contributors. Portions Copyright (C) 2011 Blake Mizerany\n")
FORM = BSD3.replace("Copyright (c) 2012 The Go Authors. All rights reserved.",
                    "Copyright (c) 2014 Alvaro J. Genial. All rights reserved.").replace(
                    "Neither the name of Google Inc. nor", "Neither the name of Alvaro J. Genial nor")
DNS = BSD3.replace("Copyright (c) 2012 The Go Authors. All rights reserved.",
                   "Copyright (c) 2009 The Go Authors. Extensions copyright (c) 2011, Miek Gieben."
                   " All rights reserved.")


class HolderPhraseTest(unittest.TestCase):
    """N2, N3: a name the license leaves open is the template's own phrase or a holder from the file's copyright
    lines; nothing else."""

    def known(self, text):
        return tpn.known_license(text, TEXTS)

    def test_real_shapes_are_recognised(self):
        self.assertEqual("MIT", self.known(PQ))
        self.assertEqual("BSD-3-Clause", self.known(FORM))
        self.assertEqual("BSD-3-Clause", self.known(DNS))
        two = read_text("Apache-2.0.txt").replace("Copyright [yyyy] [name of copyright owner]",
                                                  "Copyright 2015 Ada Lovelace\n   Copyright 2018 Example Org")
        self.assertEqual("Apache-2.0", self.known(two))

    def test_apache_appendix_copyright_lines_with_c_symbol_or_no_year(self):
        # R1: "(c)" became the word "c", which the appendix pattern didn't allow (futures-*, windows-sys).
        for lines in ("Copyright (c) 2016 Alex Crichton", "Copyright © 2016 Ada Lovelace",
                      "Copyright (c) Microsoft Corporation.",
                      "Copyright (c) 2016 Alex Crichton\n   Copyright (c) 2017 The Tokio Authors"):
            with self.subTest(lines):
                text = read_text("Apache-2.0.txt").replace("Copyright [yyyy] [name of copyright owner]", lines)
                self.assertEqual("Apache-2.0", self.known(text))

    def test_a_condition_where_a_name_goes_is_not_the_license(self):
        self.assertIsNone(self.known(BSD3.replace("PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS",
                                                  "PROVIDED BY THE COPYRIGHT HOLDERS FOR NONCOMMERCIAL PURPOSES ONLY")))
        self.assertIsNone(self.known(MIT.replace("THE AUTHORS OR\nCOPYRIGHT HOLDERS BE LIABLE",
                                                 "THE AUTHORS EXCEPT TO MILITARY BUYERS BE LIABLE")))

    def test_a_holder_name_counts_only_from_the_same_file(self):
        named = MIT.replace("THE AUTHORS OR\nCOPYRIGHT HOLDERS BE LIABLE", "ADA LOVELACE BE LIABLE")
        self.assertEqual("MIT", self.known(named))
        self.assertIsNone(self.known(named.replace("Copyright (c) 2020 Ada Lovelace", "Copyright (c) 2020 Bob")))


class ReviewedFilesTest(unittest.TestCase):
    """T2: an exception that gives the license of a package with none found records the files it was reviewed for."""

    def test_the_exception_needs_the_hash_and_fails_when_the_files_change(self):
        odd = {"LICENSE": "You may use this on Tuesdays.\n"}
        digest = tpn.files_sha256({k: v.encode() for k, v in odd.items()})
        exc = {"exceptions": {"odd": {"license": "MIT", "why": "the author says MIT, see x"}}}
        with self.assertRaisesRegex(tpn.NoticeError, f'"sha256": "{digest}"'):
            build([pkg("odd", declared=None, files=odd, unknown="not known")], exc)
        exc["exceptions"]["odd"]["sha256"] = digest
        self.assertIn("| `odd` | 1.0.0 | MIT |", build([pkg("odd", declared=None, files=odd, unknown="x")], exc)[0])
        changed = {"LICENSE": "You may use this on Tuesdays and Fridays.\n"}
        with self.assertRaisesRegex(tpn.NoticeError, "its license files changed"):
            build([pkg("odd", declared=None, files=changed, unknown="x")], exc)


class FilesTest(unittest.TestCase):
    """T13: license files are copied byte for byte, and never through a link or from outside the package."""

    def test_bytes_are_copied_unchanged(self):
        with tempfile.TemporaryDirectory() as root:
            raw = b"Copyright 2020 Ada\r\nLicense \xff\xfe text without a newline"
            with open(os.path.join(root, "LICENSE"), "wb") as f:
                f.write(raw)
            files, _ = tpn.package_files(root)
            _, out = build([pkg("lib", files=files)])
            self.assertEqual(raw, out["third-party-licenses/lib@1.0.0/LICENSE"])

    def test_a_link_or_a_path_outside_the_package_is_no_license_file(self):
        # N5: never followed or copied; the package goes the way of one with no license file, with the reason.
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "pkg"))
            write_tree(root, {"secret.txt": "not a license\n"})
            os.symlink(os.path.join(root, "secret.txt"), os.path.join(root, "pkg", "LICENSE"))
            files, skipped = tpn.package_files(os.path.join(root, "pkg"), ["../secret.txt"])
            self.assertEqual({}, files)
            self.assertEqual(["LICENSE is a link, not followed", "../secret.txt is outside the package"], skipped)

    def test_the_exception_path_takes_a_package_whose_license_file_is_a_link(self):
        with tempfile.TemporaryDirectory() as root:
            write_tree(root, {"secret.txt": "x\n", "app/package-lock.json": json.dumps(
                {"lockfileVersion": 3, "packages": {"": {}, "node_modules/odd": {"version": "1.0.0"}}}),
                "app/node_modules/odd/package.json": json.dumps({"name": "odd", "version": "1.0.0"})})
            os.symlink(os.path.join(root, "secret.txt"), os.path.join(root, "app/node_modules/odd/LICENSE"))
            pkgs = tpn.read_npm(os.path.join(root, "app"), {})
            self.assertEqual({}, pkgs[0]["files"])
            with self.assertRaisesRegex(tpn.NoticeError, "LICENSE is a link, not followed"):
                build(pkgs)
            exc = {"exceptions": {"odd": {"license": "MIT", "why": "read upstream", "sha256": tpn.files_sha256({})}}}
            self.assertIn("| `odd` | 1.0.0 | MIT |", build(pkgs, exc)[0])


class MavenTest(unittest.TestCase):
    def test_the_list_parser_reads_every_form_and_skips_poms(self):
        text = ("The following files have been resolved:\n"
                "   org.example:lib:jar:1.0:compile:/r/lib.jar -- module lib\n"
                "   org.example:auto:jar:1.0:compile:/r/auto.jar -- module auto [auto]\n"
                "   org.example:opt:jar:2.0:runtime:/r/opt.jar (optional) -- module opt\n"
                "   org.example:native:jar:linux-x86_64:3.0:runtime:/r/native.jar\n"
                "   org.example:bom:pom:1.0:compile:/r/bom.pom\n"
                "   none\n\n")
        self.assertEqual([("org.example", "lib", "", "1.0", "/r/lib.jar"),
                          ("org.example", "auto", "", "1.0", "/r/auto.jar"),
                          ("org.example", "opt", "", "2.0", "/r/opt.jar"),
                          ("org.example", "native", "linux-x86_64", "3.0", "/r/native.jar")],
                         tpn.parse_maven_list(text))

    def test_a_list_without_its_header_or_with_a_line_outside_it_fails(self):
        # T1: a changed header or stray output used to give no packages, and `update` wrote empty notices.
        for text, message in [
            ("", "has no 'The following files have been resolved:' line"),
            ("The files we found:\n   org.example:lib:jar:1.0:compile:/r/lib.jar\n", "outside"),
            ("[INFO] something\nThe following files have been resolved:\n   org.example:lib:jar:1.0:compile:/r/l.jar\n",
             "outside"),
            ("The following files have been resolved:\n   org.example:lib:jar:1.0:compile:/r/l.jar\n\n   stray\n",
             "outside"),
        ]:
            with self.subTest(text), self.assertRaisesRegex(tpn.NoticeError, message):
                tpn.parse_maven_list(text)

    def test_a_resolved_line_that_does_not_parse_fails(self):
        with self.assertRaisesRegex(tpn.NoticeError, "odd"):
            tpn.parse_maven_list("The following files have been resolved:\n   org.example:odd:jar:1.0 [new]\n")

    def test_an_unmapped_pom_name_fails_and_an_ambiguous_one_reads_its_url(self):
        names = {"the bsd license": {"https://opensource.org/licenses/BSD-3-Clause": "BSD-3-Clause"}}
        bsd = ("The BSD License", "https://opensource.org/licenses/BSD-3-Clause")
        ids, shown = tpn.maven_names([bsd], names, "g:a")
        self.assertEqual(["BSD-3-Clause"], ids)
        self.assertEqual(["[BSD-3-Clause](https://opensource.org/licenses/BSD-3-Clause)"], shown)
        with self.assertRaisesRegex(tpn.NoticeError, "isn't mapped"):
            tpn.maven_names([("The BSD License", "https://example.invalid/bsd")], names, "g:a")
        with self.assertRaisesRegex(tpn.NoticeError, "isn't mapped"):
            tpn.maven_names([("GNU General Public License v3", "")], names, "g:a")


class BuildTest(unittest.TestCase):
    def test_a_row_per_package_with_its_license_copyright_and_files(self):
        md, files = build([pkg("lib", files={"LICENSE": MIT, "NOTICE": "lib\nCopyright 2021 Lib Ltd\n"})])
        self.assertIn("| `lib` | 1.0.0 | MIT | Copyright (c) 2020 Ada Lovelace; Copyright 2021 Lib Ltd |", md)
        self.assertIn("[third-party-licenses/MIT.txt](third-party-licenses/MIT.txt)", md)
        self.assertIn("[third-party-licenses/lib@1.0.0/LICENSE](third-party-licenses/lib@1.0.0/LICENSE)", md)
        self.assertEqual({"third-party-licenses/MIT.txt", "third-party-licenses/lib@1.0.0/LICENSE"}, set(files))
        self.assertEqual(MIT.encode(), files["third-party-licenses/lib@1.0.0/LICENSE"])

    def test_a_notice_file_is_carried_whole_in_a_longer_fence(self):
        notice = "Lib\n~~~~~\nnot the end\n"
        md, files = build([pkg("lib", files={"NOTICE.txt": notice})])
        self.assertIn("~~~~~~text\n" + notice.rstrip() + "\n~~~~~~\n", md)
        self.assertNotIn("third-party-licenses/lib@1.0.0/NOTICE.txt", files)

    def test_copyright_lines_skip_templates_and_stop_at_three(self):
        text = "".join(f"Copyright {y} Someone\n" for y in range(2001, 2006))
        text += "Copyright (C) 1989, 1991 Free Software Foundation, Inc.\nCopyright <year> <owner>\n"
        md, _ = build([pkg("lib", files={"LICENSE": text})])
        self.assertIn("| Copyright 2001 Someone; Copyright 2002 Someone; Copyright 2003 Someone; more in its files "
                      "below |", md)
        md, _ = build([pkg("lib", files={"LICENSE": "Copyright <year> <owner>\n"}, holder="Ada <ada@example.invalid>",
                           holder_from="Cargo.toml")])
        self.assertIn("| Ada (named in Cargo.toml) |", md)
        self.assertNotIn("example.invalid", md)

    def test_cells_are_escaped(self):
        md, _ = build([pkg("lib", files={"LICENSE": "Copyright 2020 A | B <Ab@example.invalid>\n"})])
        self.assertIn("Copyright 2020 A \\| B &lt;Ab@example.invalid&gt;", md)

    def test_copies_that_differ_only_in_case_fail(self):
        with self.assertRaisesRegex(tpn.NoticeError, "differ only in case"):
            build([pkg("lib", files={"LICENSE": MIT, "license": MIT})])

    def test_a_file_and_a_folder_that_differ_only_in_case_fail(self):
        # T11: on macOS, LICENSE (a file) and license/ (a folder) are one name.
        for files in ({"META-INF/LICENSE": MIT, "META-INF/license/extra.txt": MIT},
                      {"META-INF/license/extra.txt": MIT, "META-INF/LICENSE": MIT},
                      {"META-INF/a/LICENSE": MIT, "META-INF/A/NOTES.txt": MIT}):
            with self.subTest(sorted(files)), self.assertRaisesRegex(tpn.NoticeError, "differ only in case"):
                build([pkg("g:a", files=files, notices=tpn.JAR_NOTICE)])

    def test_a_name_cannot_leave_the_folder(self):
        _, files = build([pkg("../../etc", files={"LICENSE": MIT})])
        self.assertTrue(all(p.startswith("third-party-licenses/") and "/../" not in p for p in files), files)

    def test_license_problems_fail_with_what_to_do(self):
        cases = [
            (pkg("gpl", declared="GPL-3.0-only"), "doesn't allow"),
            (pkg("none", declared=None, unknown="it names no license"), "check its license by hand"),
            (pkg("bad", declared="MIT OR"), "can't read"),
        ]
        for p, message in cases:
            with self.subTest(p["ident"]), self.assertRaisesRegex(tpn.NoticeError, message):
                build([p])

    def test_an_exception_allows_its_license_until_the_package_changes_it(self):
        exc = {"exceptions": {"epl": {"license": "EPL-2.0", "allow": ["EPL-2.0"], "why": "reviewed"}}}
        md, files = build([pkg("epl", declared="EPL-2.0")], exc)
        self.assertIn("| `epl` | 1.0.0 | EPL-2.0 |", md)
        self.assertIn("third-party-licenses/EPL-2.0.txt", files)
        with self.assertRaisesRegex(tpn.NoticeError, "now says 'GPL-3.0-only'"):
            build([pkg("epl", declared="GPL-3.0-only")], exc)
        # A package with no license found takes the exception's, for the files it was reviewed for.
        exc["exceptions"]["epl"]["sha256"] = tpn.files_sha256({"LICENSE": MIT.encode()})
        md, _ = build([pkg("epl", declared=None, unknown="x")], exc)
        self.assertIn("| `epl` | 1.0.0 | EPL-2.0 |", md)

    def test_an_exception_for_a_package_no_longer_there_fails(self):
        exc = {"exceptions": {"gone": {"license": "EPL-2.0", "allow": ["EPL-2.0"], "why": "reviewed"}}}
        with self.assertRaisesRegex(tpn.NoticeError, "no longer has: gone"):
            build([pkg("lib")], exc)

    def test_built_in_rows_need_an_allowed_license_and_its_text(self):
        row = {"name": "Runtime", "version": "the toolchain's", "license": "GFTC", "copyright": "Copyright X"}
        with self.assertRaisesRegex(tpn.NoticeError, "isn't allowed"):
            build([], {"built-in": [row]})
        md, files = build([], {"built-in": [dict(row, allow=["GFTC"], why="reviewed")]})
        self.assertIn("| Runtime | the toolchain's | GFTC | Copyright X |", md)
        self.assertIn("third-party-licenses/GFTC.txt", files)
        with self.assertRaisesRegex(tpn.NoticeError, "no text for Nope-1.0"):
            build([], {"built-in": [dict(row, license="Nope-1.0", allow=["Nope-1.0"], why="x")]})

    def test_the_output_is_the_same_whatever_the_order(self):
        a, b = pkg("a"), pkg("b", files={"LICENSE": MIT, "COPYING": MIT})
        self.assertEqual(build([a, b]), build([b, a]))


class SettingsTest(unittest.TestCase):
    def test_bad_settings_fail(self):
        cases = [
            ({"ecosystem": "pip"}, "ecosystem must be"),
            ({"ecosystem": "npm", "extra": 1}, "unknown keys"),
            ({"ecosystem": "npm", "exceptions": {"x": {"license": "EPL-2.0", "allow": ["EPL-2.0"]}}}, "needs a `why`"),
            ({"ecosystem": "npm", "exceptions": {"x": {"allow": ["EPL-2.0"], "why": "r"}}}, "needs the `license`"),
            ({"ecosystem": "npm", "built-in": [{"name": "x"}]}, "built-in row"),
            ({"ecosystem": "npm", "built-in": [{"name": "x", "version": "1", "license": "MIT", "copyright": "c",
                                                "allow": ["MIT"]}]}, "without a why"),
        ]
        for settings, message in cases:
            with self.subTest(message), tempfile.TemporaryDirectory() as root:
                project(root, settings=settings)
                with self.assertRaisesRegex(tpn.NoticeError, message):
                    tpn.load_settings(root, "cli")


class ReleaseTargetsTest(unittest.TestCase):
    """Every target the CLI release builds is one the notices were read for."""

    WORKFLOW = ("jobs:\n  build:\n    strategy:\n      matrix:\n        include:\n"
                "          - target: linux-amd64\n            runner: ubuntu-24.04\n"
                "          - target: linux-arm64\n            runner: ubuntu-24.04-arm\n")

    def check(self, settings):
        with tempfile.TemporaryDirectory() as root:
            write_tree(root, {".github/workflows/cli-release.yml": self.WORKFLOW})
            tpn.check_release_targets(root, "cli", settings)

    def test_targets_that_cover_the_release_pass(self):
        self.check({"ecosystem": "go", "targets": ["linux/amd64", "linux/arm64"]})
        self.check({"ecosystem": "cargo", "targets": ["x86_64-unknown-linux-musl", "aarch64-unknown-linux-musl"]})
        self.check({"ecosystem": "maven"})

    def test_a_release_target_the_notices_miss_fails(self):
        for settings in ({"ecosystem": "go", "targets": ["linux/amd64"]},
                         {"ecosystem": "cargo", "targets": ["x86_64-unknown-linux-musl"]},
                         {"ecosystem": "go"}):
            with self.subTest(settings), self.assertRaisesRegex(tpn.NoticeError, "linux-arm64"):
                self.check(settings)


class MainTest(unittest.TestCase):
    """`check` and `update` against a stand-in build, as CI and a developer run them."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        project(self.root)
        self.pkgs = [pkg("lib", files={"LICENSE": MIT, "COPYING": "Copyright 2020 Ada\n"})]

    def tearDown(self):
        self.tmp.cleanup()

    def gen(self, root, part):
        settings = tpn.load_settings(root, part)
        allowed, _ = tpn.load_allowlist(root)
        md, files = tpn.build(part, self.pkgs, settings, allowed, os.path.join(root, tpn.TEXTS))
        return md, files, len(self.pkgs)

    def path(self, *parts):
        return os.path.join(self.root, "cli", *parts)

    def test_check_passes_after_update_and_names_the_fix_when_out_of_date(self):
        code, out = run_main("check", "cli", root=self.root, gen=self.gen)
        self.assertEqual(1, code)
        self.assertIn("python3 -I scripts/third_party_notices.py update cli", out)
        self.assertEqual(0, run_main("update", root=self.root, gen=self.gen)[0])
        code, out = run_main("check", root=self.root, gen=self.gen)
        self.assertEqual((0, True), (code, "cli is up to date (1 package)" in out), out)

    def test_check_fails_on_a_changed_missing_or_no_longer_shipped_file(self):
        run_main("update", "cli", root=self.root, gen=self.gen)
        def append(path):
            with open(path, "a", encoding="utf-8") as f:
                f.write("x\n")

        cases = {
            "changed notices": lambda: append(self.path("THIRD-PARTY-NOTICES.md")),
            "changed copy": lambda: append(self.path("third-party-licenses", "lib@1.0.0", "LICENSE")),
            "missing copy": lambda: os.remove(self.path("third-party-licenses", "MIT.txt")),
            "extra copy": lambda: write_tree(self.root, {"cli/third-party-licenses/old@0.1/LICENSE": "old\n"}),
        }
        want = {"changed notices": "cli/THIRD-PARTY-NOTICES.md",
                "changed copy": "cli/third-party-licenses/lib@1.0.0/LICENSE (missing or changed)",
                "missing copy": "cli/third-party-licenses/MIT.txt (missing or changed)",
                "extra copy": "cli/third-party-licenses/old@0.1/LICENSE (no longer shipped)"}
        for name, change in cases.items():
            with self.subTest(name):
                change()
                code, out = run_main("check", "cli", root=self.root, gen=self.gen)
                self.assertEqual(1, code, out)
                self.assertIn(want[name], out)
                run_main("update", "cli", root=self.root, gen=self.gen)
                self.assertEqual(0, run_main("check", "cli", root=self.root, gen=self.gen)[0])

    def test_update_removes_what_is_no_longer_shipped(self):
        run_main("update", "cli", root=self.root, gen=self.gen)
        self.pkgs = [pkg("other", declared="Apache-2.0", files={"LICENSE-APACHE": read_text("Apache-2.0.txt")})]
        run_main("update", "cli", root=self.root, gen=self.gen)
        self.assertFalse(os.path.exists(self.path("third-party-licenses", "lib@1.0.0")))
        self.assertFalse(os.path.exists(self.path("third-party-licenses", "MIT.txt")))
        self.assertTrue(os.path.exists(self.path("third-party-licenses", "other@1.0.0", "LICENSE-APACHE")))

    def test_a_license_problem_fails_check_and_update_and_writes_nothing(self):
        self.pkgs = [pkg("gpl", declared="GPL-3.0-only")]
        for command in ("check", "update"):
            code, out = run_main(command, "cli", root=self.root, gen=self.gen)
            self.assertEqual(1, code)
            self.assertIn("gpl 1.0.0 is under GPL-3.0-only", out)
        self.assertFalse(os.path.exists(self.path("THIRD-PARTY-NOTICES.md")))

    def test_bad_usage(self):
        self.assertEqual(2, run_main(root=self.root, gen=self.gen)[0])
        self.assertEqual(2, run_main("check", "docs", root=self.root, gen=self.gen)[0])
        code, out = run_main("check", "backend", root=self.root, gen=self.gen)
        self.assertEqual((1, True), (code, "backend/third-party-notices.json is missing" in out))


def tool(name):
    return unittest.skipUnless(shutil.which(name), f"{name} isn't installed")


class EnvironmentTest(unittest.TestCase):
    """T12: the tools run with settings that pick the packages, never the caller's."""

    def test_go_and_cargo_drop_the_settings_that_change_the_list(self):
        env = {"GOFLAGS": "-tags=extra", "GOWORK": "/elsewhere/go.work", "PATH": "/bin", "CARGO_HOME": "/c",
               "CARGO_BUILD_TARGET": "wasm32-unknown-unknown", "CARGO_FEATURES": "x", "RUSTFLAGS": "--cfg x",
               "CARGO_NET_OFFLINE": "true", "MAVEN_ARGS": "-Pextra"}
        go = tpn.go_env(env, "linux", "arm64")
        self.assertEqual(("-mod=readonly", "off", "linux", "arm64", "0"),
                         (go["GOFLAGS"], go["GOWORK"], go["GOOS"], go["GOARCH"], go["CGO_ENABLED"]))
        cargo = tpn.cargo_env(env)
        self.assertEqual({"PATH": "/bin", "CARGO_HOME": "/c", "CARGO_NET_OFFLINE": "true", "GOFLAGS": "-tags=extra",
                          "GOWORK": "/elsewhere/go.work", "MAVEN_ARGS": "-Pextra"}, cargo)


class NpmReaderTest(unittest.TestCase):
    def tree(self, root, packages):
        lock = {"name": "app", "lockfileVersion": 3, "packages": {"": {"name": "app"}}}
        for key, meta in packages.items():
            lock["packages"][key] = {k: v for k, v in meta.items() if k in ("version", "dev", "devOptional", "link")}
            if not meta.get("link"):
                write_tree(root, {f"app/{key}/package.json": json.dumps(
                    {k: v for k, v in meta.items() if k in ("name", "version", "license", "author")}),
                    f"app/{key}/LICENSE": MIT})
        write_tree(root, {"app/package-lock.json": json.dumps(lock)})
        return os.path.join(root, "app")

    def test_only_packages_that_ship_are_listed(self):
        with tempfile.TemporaryDirectory() as root:
            app = self.tree(root, {
                "node_modules/react": {"name": "react", "version": "19.0.0", "license": "MIT"},
                "node_modules/@scope/kit": {"name": "@scope/kit", "version": "2.0.0", "license": "(MIT OR Zlib)"},
                "node_modules/react/node_modules/inner": {"name": "inner", "version": "0.1.0", "license": "ISC",
                                                          "author": "Ada <ada@example.invalid>"},
                "node_modules/vitest": {"name": "vitest", "version": "5.0.0", "license": "MIT", "dev": True},
                "node_modules/fsevents": {"name": "fsevents", "version": "2.0.0", "license": "MIT",
                                          "devOptional": True},
                "node_modules/local": {"version": "0.0.0", "link": True},
            })
            pkgs = tpn.read_npm(app, {})
            # T9: `npm ci --omit=dev` keeps a devOptional package, so it ships.
            self.assertEqual([("@scope/kit", "2.0.0", "(MIT OR Zlib)"), ("fsevents", "2.0.0", "MIT"),
                              ("inner", "0.1.0", "ISC"), ("react", "19.0.0", "MIT")],
                             [(p["ident"], p["version"], p["declared"]) for p in pkgs])
            self.assertEqual("Ada", pkgs[2]["holder"])
            _, files = tpn.build("frontend", pkgs, {}, ALLOWED | {"ISC"}, TEXTS)
            self.assertIn("third-party-licenses/@scope/kit@2.0.0/LICENSE", files)

    def test_a_package_not_installed_fails(self):
        with tempfile.TemporaryDirectory() as root:
            app = self.tree(root, {"node_modules/react": {"name": "react", "version": "19.0.0", "license": "MIT"}})
            shutil.rmtree(os.path.join(app, "node_modules"))
            with self.assertRaisesRegex(tpn.NoticeError, "isn't installed; run npm ci"):
                tpn.read_npm(app, {})

    def test_a_new_dependency_changes_the_output(self):
        with tempfile.TemporaryDirectory() as root:
            react = {"node_modules/react": {"name": "react", "version": "19.0.0", "license": "MIT"}}
            before = tpn.build("frontend", tpn.read_npm(self.tree(root, react), {}), {}, ALLOWED, TEXTS)
            more = dict(react, **{"node_modules/dom": {"name": "dom", "version": "1.0.0", "license": "MIT"}})
            after = tpn.build("frontend", tpn.read_npm(self.tree(root, more), {}), {}, ALLOWED, TEXTS)
            self.assertNotEqual(before, after)
            self.assertIn("| `dom` | 1.0.0 | MIT |", after[0])


@tool("go")
class GoReaderTest(unittest.TestCase):
    """A main module that imports a module served by a file-based proxy, so nothing is downloaded."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.env = {k: os.environ.get(k) for k in ("GOPROXY", "GOSUMDB", "GOMODCACHE", "GOCACHE", "GOFLAGS",
                                                   "GOTOOLCHAIN", "GOPATH")}
        os.environ.update(GOPROXY=f"file://{self.root}/proxy", GOSUMDB="off", GOFLAGS="-modcacherw",
                          GOMODCACHE=os.path.join(self.root, "modcache"), GOCACHE=os.path.join(self.root, "cache"),
                          GOTOOLCHAIN="local", GOPATH=os.path.join(self.root, "gopath"))

    def tearDown(self):
        for k, v in self.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def module(self, path, version, files):
        base = os.path.join(self.root, "proxy", *path.split("/"), "@v")
        os.makedirs(base, exist_ok=True)
        with open(os.path.join(base, "list"), "a", encoding="utf-8") as f:
            f.write(version + "\n")
        mod = f"module {path}\n\ngo 1.21\n"
        write_tree(base, {f"{version}.info": json.dumps({"Version": version}), f"{version}.mod": mod})
        with zipfile.ZipFile(os.path.join(base, f"{version}.zip"), "w") as z:
            for name, text in {"go.mod": mod, **files}.items():
                z.writestr(f"{path}@{version}/{name}", text)

    def app(self, imports):
        requires = "".join(f"require {m} v1.0.0\n" for m in imports)
        body = "".join(f'import _ "{m}"\n' for m in imports)
        write_tree(self.root, {"app/go.mod": f"module example.com/app\n\ngo 1.21\n\n{requires}",
                               "app/main.go": f"package main\n\n{body}\nfunc main() {{}}\n"})
        app = os.path.join(self.root, "app")
        subprocess.run(["go", "mod", "tidy"], cwd=app, check=True, capture_output=True)
        return app

    def test_linked_modules_with_their_license_and_files(self):
        self.module("example.com/bsd", "v1.0.0", {"LICENSE": BSD3, "bsd.go": "package bsd\n"})
        self.module("example.com/mit", "v1.0.0", {"LICENSE": MIT, "NOTICE": "Mit\n", "mit.go": "package mit\n"})
        app = self.app(["example.com/bsd", "example.com/mit"])
        pkgs = tpn.read_go(app, {"main": ".", "targets": ["linux/amd64", "darwin/arm64"]}, TEXTS)
        self.assertEqual([("example.com/bsd", "BSD-3-Clause"), ("example.com/mit", "MIT")],
                         [(p["ident"], p["declared"]) for p in pkgs])
        md, files = tpn.build("cli", pkgs, {}, ALLOWED, TEXTS)
        self.assertIn("third-party-licenses/example.com/bsd@v1.0.0/LICENSE", files)
        self.assertIn("### `example.com/mit` v1.0.0: `NOTICE`", md)

    def test_an_unknown_license_text_fails_until_an_exception(self):
        self.module("example.com/odd", "v1.0.0", {"LICENSE": "You may use this on Tuesdays.\n",
                                                  "odd.go": "package odd\n"})
        pkgs = tpn.read_go(self.app(["example.com/odd"]), {"main": "."}, TEXTS)
        with self.assertRaisesRegex(tpn.NoticeError, "isn't a license text this script knows"):
            tpn.build("cli", pkgs, {}, ALLOWED, TEXTS)
        exc = {"exceptions": {"example.com/odd": {"license": "MIT", "why": "the author relicensed it, see x",
                                                  "sha256": tpn.files_sha256(pkgs[0]["files"])}}}
        self.assertIn("| `example.com/odd` | v1.0.0 | MIT |", tpn.build("cli", pkgs, exc, ALLOWED, TEXTS)[0])

    def test_a_parent_go_work_does_not_hide_a_module(self):
        # T12: a go.work above the part made the module a workspace module, so it got no row.
        self.module("example.com/mit", "v1.0.0", {"LICENSE": MIT, "mit.go": "package mit\n"})
        app = self.app(["example.com/mit"])
        write_tree(self.root, {"lib/go.mod": "module example.com/mit\n\ngo 1.21\n", "lib/mit.go": "package mit\n",
                               "go.work": "go 1.21\n\nuse (\n\t./app\n\t./lib\n)\n"})
        self.assertEqual(["example.com/mit"], [p["ident"] for p in tpn.read_go(app, {}, TEXTS)])

    def test_a_new_dependency_changes_the_output(self):
        self.module("example.com/mit", "v1.0.0", {"LICENSE": MIT, "mit.go": "package mit\n"})
        self.module("example.com/bsd", "v1.0.0", {"LICENSE": BSD3, "bsd.go": "package bsd\n"})
        before = tpn.build("cli", tpn.read_go(self.app(["example.com/mit"]), {}, TEXTS), {}, ALLOWED, TEXTS)
        app = self.app(["example.com/mit", "example.com/bsd"])
        after = tpn.build("cli", tpn.read_go(app, {}, TEXTS), {}, ALLOWED, TEXTS)
        self.assertNotEqual(before, after)
        self.assertIn("`example.com/bsd`", after[0])


@tool("cargo")
class CargoReaderTest(unittest.TestCase):
    """A workspace with path crates: a normal, a dev, a build, a proc-macro and a Windows-only dependency."""

    def crate(self, root, name, license_="MIT", body="", lib=""):
        write_tree(root, {f"{name}/Cargo.toml": f'[package]\nname = "{name}"\nversion = "1.0.0"\nedition = "2021"\n'
                                                f'license = "{license_}"\n{lib}\n{body}',
                          f"{name}/src/lib.rs": "", f"{name}/LICENSE-MIT": MIT})

    def workspace(self, root, extra=""):
        for name in ("normal", "dev", "build", "win"):
            self.crate(root, name)
        self.crate(root, "derive", lib="[lib]\nproc-macro = true\n")
        self.crate(root, "deep", license_="MIT OR Apache-2.0")
        self.crate(root, "normal", body='[dependencies]\ndeep = { path = "../deep" }\n')
        write_tree(root, {"app/Cargo.toml": (
            '[package]\nname = "app"\nversion = "0.1.0"\nedition = "2021"\npublish = false\n\n'
            '[dependencies]\nnormal = { path = "../normal" }\nderive = { path = "../derive" }\n' + extra +
            '\n[dev-dependencies]\ndev = { path = "../dev" }\n\n[build-dependencies]\nbuild = { path = "../build" }\n'
            '\n[target.\'cfg(windows)\'.dependencies]\nwin = { path = "../win" }\n'),
            "app/src/main.rs": "fn main() {}\n"})
        app = os.path.join(root, "app")
        subprocess.run(["cargo", "generate-lockfile", "--offline"], cwd=app, check=True, capture_output=True)
        return app

    def test_only_normal_linked_crates_for_the_targets(self):
        with tempfile.TemporaryDirectory() as root:
            pkgs = tpn.read_cargo(self.workspace(root), {"targets": ["x86_64-unknown-linux-gnu"]})
            self.assertEqual([("deep", "MIT OR Apache-2.0"), ("normal", "MIT")],
                             [(p["ident"], p["declared"]) for p in pkgs])
            _, files = tpn.build("backend", pkgs, {}, ALLOWED, TEXTS)
            self.assertIn("third-party-licenses/deep@1.0.0/LICENSE-MIT", files)
            win = tpn.read_cargo(self.workspace(root), {"targets": ["x86_64-pc-windows-msvc"]})
            self.assertIn("win", [p["ident"] for p in win])

    def test_a_new_dependency_changes_the_output(self):
        with tempfile.TemporaryDirectory() as root:
            before = tpn.build("backend", tpn.read_cargo(self.workspace(root), {}), {}, ALLOWED, TEXTS)
            self.crate(root, "added")
            app = self.workspace(root, 'added = { path = "../added" }\n')
            after = tpn.build("backend", tpn.read_cargo(app, {}), {}, ALLOWED, TEXTS)
            self.assertNotEqual(before, after)
            self.assertIn("| `added` | 1.0.0 | MIT |", after[0])


class MavenReaderTest(unittest.TestCase):
    """A local repository with real POMs and jars, and a stand-in `mvn` that writes the list the plugin would."""

    POM = ('<?xml version="1.0"?>\n<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>{g}</groupId>'
           '<artifactId>{a}</artifactId><version>{v}</version>{rest}</project>\n')

    def artifact(self, repo, g, a, v, rest="", jar=None):
        write_tree(repo, {os.path.relpath(tpn.pom_path(repo, g, a, v), repo): self.POM.format(g=g, a=a, v=v,
                                                                                               rest=rest)})
        path = tpn.pom_path(repo, g, a, v)[:-4] + ".jar"
        with zipfile.ZipFile(path, "w") as z:
            for name, text in (jar or {}).items():
                z.writestr(name, text)
        return path

    def stand_in(self, root, jars, listing=None):
        if listing is None:
            listing = "The following files have been resolved:\n" + "".join(
                f"   {j[0]}:{j[1]}:jar:{j[3] + ':' if len(j) > 4 else ''}{j[2]}:compile:{j[-1]} -- module {j[1]}\n"
                for j in jars)
        write_tree(root, {"listing.txt": listing})
        script = os.path.join(root, "mvn")
        # A listing of "-" writes no file at all, as a goal that didn't run.
        write = "" if listing == "-" else (
            "out = next(a.split('=', 1)[1] for a in sys.argv if a.startswith('-DoutputFile='))\n"
            f"open(out, 'w').write(open({os.path.join(root, 'listing.txt')!r}).read())\n")
        write_tree(root, {"mvn": f"#!{sys.executable}\nimport sys\n{write}"})
        os.chmod(script, os.stat(script).st_mode | stat.S_IXUSR)
        return script

    def read(self, root, jars, listing=None):
        old = os.environ.get("MVN")
        os.environ["MVN"] = self.stand_in(root, jars, listing)
        try:
            names = {"the apache software license, version 2.0": "Apache-2.0", "mit license": "MIT"}
            return tpn.read_maven(root, {}, names)
        finally:
            if old is None:
                os.environ.pop("MVN")
            else:
                os.environ["MVN"] = old

    def test_licenses_through_parents_and_files_from_meta_inf(self):
        with tempfile.TemporaryDirectory() as root:
            repo = os.path.join(root, "repo")
            apache = ("<licenses><license><name>The Apache Software License, Version 2.0</name>"
                      "<url>https://www.apache.org/licenses/LICENSE-2.0.txt</url></license></licenses>"
                      "<organization><name>Example Org</name></organization>")
            self.artifact(repo, "org.example", "parent", "1", apache)
            lib = self.artifact(repo, "org.example", "lib", "1.0",
                                "<parent><groupId>org.example</groupId><artifactId>parent</artifactId>"
                                "<version>1</version></parent>",
                                {"META-INF/LICENSE.txt": "Copyright 2020 Example Org\n", "META-INF/NOTICE": "Lib\n",
                                 "META-INF/licenses/bundled.txt": MIT, "org/example/A.class": "x"})
            pkgs = self.read(root, [("org.example", "lib", "1.0", lib)])
            self.assertEqual([("org.example:lib", "Apache-2.0")], [(p["ident"], p["declared"]) for p in pkgs])
            md, files = tpn.build("backend", pkgs, {}, ALLOWED, TEXTS)
            self.assertIn("| `org.example:lib` | 1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) "
                          "| Copyright 2020 Example Org |", md)
            self.assertIn("### `org.example:lib` 1.0: `META-INF/NOTICE`", md)
            self.assertIn("third-party-licenses/org.example/lib@1.0/licenses/bundled.txt", files)

    def test_a_pom_with_no_license_fails_and_a_new_jar_changes_the_output(self):
        with tempfile.TemporaryDirectory() as root:
            repo = os.path.join(root, "repo")
            mit = "<licenses><license><name>MIT License</name></license></licenses>"
            a = self.artifact(repo, "org.example", "a", "1.0", mit, {"META-INF/LICENSE": MIT})
            b = self.artifact(repo, "org.example", "b", "1.0", mit, {"META-INF/LICENSE": MIT})
            bare = self.artifact(repo, "org.example", "bare", "1.0")
            before = tpn.build("backend", self.read(root, [("org.example", "a", "1.0", a)]), {}, ALLOWED, TEXTS)
            after = tpn.build("backend", self.read(root, [("org.example", "a", "1.0", a),
                                                          ("org.example", "b", "1.0", b)]), {}, ALLOWED, TEXTS)
            self.assertNotEqual(before, after)
            with self.assertRaisesRegex(tpn.NoticeError, "its POM names no license"):
                tpn.build("backend", self.read(root, [("org.example", "bare", "1.0", bare)]), {}, ALLOWED, TEXTS)


class MavenListTest(MavenReaderTest):
    """T1, T8, T10: what the Maven reader refuses, and classifiers."""

    def test_no_list_file_fails(self):
        with tempfile.TemporaryDirectory() as root, self.assertRaisesRegex(tpn.NoticeError, "wrote no list"):
            self.read(root, [], listing="-")

    def test_no_artifacts_while_the_pom_has_runtime_dependencies_fails(self):
        with tempfile.TemporaryDirectory() as root:
            write_tree(root, {"pom.xml": '<project xmlns="http://maven.apache.org/POM/4.0.0"><dependencies>'
                                         "<dependency><groupId>g</groupId><artifactId>t</artifactId>"
                                         "<scope>test</scope></dependency></dependencies></project>"})
            self.assertEqual([], self.read(root, [], listing="The following files have been resolved:\n   none\n"))
            write_tree(root, {"pom.xml": '<project xmlns="http://maven.apache.org/POM/4.0.0"><dependencies>'
                                         "<dependency><groupId>g</groupId><artifactId>a</artifactId></dependency>"
                                         "</dependencies></project>"})
            with self.assertRaisesRegex(tpn.NoticeError, "listed no runtime artifacts"):
                self.read(root, [], listing="The following files have been resolved:\n   none\n")

    def test_two_classifiers_of_one_artifact_are_two_rows(self):
        with tempfile.TemporaryDirectory() as root:
            repo = os.path.join(root, "repo")
            mit = "<licenses><license><name>MIT License</name></license></licenses>"
            self.artifact(repo, "org.example", "natives", "1.0", mit)
            base = tpn.pom_path(repo, "org.example", "natives", "1.0")[:-4]
            jars = []
            for c in ("linux", "macos"):
                with zipfile.ZipFile(f"{base}-{c}.jar", "w") as z:
                    z.writestr("META-INF/LICENSE", f"Copyright 2020 {c}\n" + MIT)
                jars.append(("org.example", "natives", "1.0", c, f"{base}-{c}.jar"))
            pkgs = self.read(root, jars)
            self.assertEqual(["org.example:natives:linux", "org.example:natives:macos"], [p["ident"] for p in pkgs])
            _, files = tpn.build("backend", pkgs, {}, ALLOWED, TEXTS)
            self.assertIn("third-party-licenses/org.example/natives/linux@1.0/LICENSE", files)
            self.assertIn("third-party-licenses/org.example/natives/macos@1.0/LICENSE", files)

    def test_a_jar_in_the_boot_jar_that_the_list_misses_fails(self):
        with tempfile.TemporaryDirectory() as root:
            repo = os.path.join(root, "repo")
            mit = "<licenses><license><name>MIT License</name></license></licenses>"
            a = self.artifact(repo, "org.example", "a", "1.0", mit, {"META-INF/LICENSE": MIT})
            os.makedirs(os.path.join(root, "target"))
            write_tree(root, {"pom.xml": '<project xmlns="http://maven.apache.org/POM/4.0.0"><artifactId>app'
                                         "</artifactId><version>0.1</version></project>",
                              "target/app-0.1.jar.original": ""})
            with zipfile.ZipFile(os.path.join(root, "target", "app-0.1.jar"), "w") as z:
                z.writestr("BOOT-INF/lib/a-1.0.jar", "")
            # N4: another jar in target/ (a test fixture, another build's output) isn't what ships.
            with zipfile.ZipFile(os.path.join(root, "target", "fixture.jar"), "w") as z:
                z.writestr("BOOT-INF/lib/unrelated-1.0.jar", "")
            self.assertEqual(1, len(self.read(root, [("org.example", "a", "1.0", a)])))
            with zipfile.ZipFile(os.path.join(root, "target", "app-0.1.jar"), "a") as z:
                z.writestr("BOOT-INF/lib/spring-boot-jarmode-tools-4.2.0.jar", "")
            with self.assertRaisesRegex(tpn.NoticeError, "spring-boot-jarmode-tools-4.2.0.jar"):
                self.read(root, [("org.example", "a", "1.0", a)])
            # Without its .jar.original beside it, a jar of that name isn't Spring Boot's repackaged jar.
            os.remove(os.path.join(root, "target", "app-0.1.jar.original"))
            self.assertEqual(1, len(self.read(root, [("org.example", "a", "1.0", a)])))


class BootJarTest(MavenReaderTest):
    """R3: the Boot jar is found by its .jar.original, whatever the version or finalName; a Spring Boot build without
    it fails instead of skipping the check."""

    BOOT_POM = ('<project xmlns="http://maven.apache.org/POM/4.0.0"><artifactId>app</artifactId>'
                "<version>${revision}</version><build><finalName>shipped</finalName><plugins><plugin>"
                "<groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId>"
                "</plugin></plugins></build></project>")
    PLAIN_POM = ('<project xmlns="http://maven.apache.org/POM/4.0.0"><artifactId>app</artifactId>'
                 "<version>1.0</version></project>")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        repo = os.path.join(self.root, "repo")
        mit = "<licenses><license><name>MIT License</name></license></licenses>"
        self.jars = [("org.example", "a", "1.0", self.artifact(repo, "org.example", "a", "1.0", mit,
                                                               {"META-INF/LICENSE": MIT}))]

    def tearDown(self):
        self.tmp.cleanup()

    def jar(self, name, entries=("BOOT-INF/lib/a-1.0.jar",)):
        os.makedirs(os.path.join(self.root, "target"), exist_ok=True)
        with zipfile.ZipFile(os.path.join(self.root, "target", name), "w") as z:
            for e in entries:
                z.writestr(e, "")

    def test_the_boot_jar_is_found_by_its_original_whatever_its_name(self):
        write_tree(self.root, {"pom.xml": self.BOOT_POM, "target/shipped.jar.original": ""})
        self.jar("shipped.jar", ("BOOT-INF/lib/a-1.0.jar", "BOOT-INF/lib/extra-2.0.jar"))
        with self.assertRaisesRegex(tpn.NoticeError, "shipped.jar: extra-2.0.jar"):
            self.read(self.root, self.jars)

    def test_a_spring_boot_build_without_its_boot_jar_fails(self):
        write_tree(self.root, {"pom.xml": self.BOOT_POM})
        self.jar("shipped.jar")
        with self.assertRaisesRegex(tpn.NoticeError, "no Spring Boot jar"):
            self.read(self.root, self.jars)

    def test_two_originals_fail(self):
        write_tree(self.root, {"pom.xml": self.BOOT_POM, "target/a.jar.original": "", "target/b.jar.original": ""})
        self.jar("a.jar")
        self.jar("b.jar")
        with self.assertRaisesRegex(tpn.NoticeError, "more than one"):
            self.read(self.root, self.jars)

    def test_no_build_and_a_plain_jar_are_not_checked(self):
        write_tree(self.root, {"pom.xml": self.BOOT_POM})
        self.assertEqual(1, len(self.read(self.root, self.jars)))
        write_tree(self.root, {"pom.xml": self.PLAIN_POM})
        self.jar("app-1.0.jar", ("BOOT-INF/lib/whatever.jar",))
        self.assertEqual(1, len(self.read(self.root, self.jars)))


if __name__ == "__main__":
    unittest.main()
