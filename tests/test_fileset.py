#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/commoncode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import os

import commoncode.testcase
from commoncode import fileset


class FilesetTest(commoncode.testcase.FileBasedTesting):
    test_data_dir = os.path.join(os.path.dirname(__file__), "data")

    def test_load(self):
        irf = self.get_test_loc("fileset/scancodeignore.lst")
        result = fileset.load(irf)
        assert result == ["/foo/*", "!/foobar/*", "bar/*", "#comment"]

    def test_is_included_basic(self):
        assert fileset.is_included("/common/src/", {}, {})
        assert fileset.is_included("/common/src/", None, None)
        assert not fileset.is_included(None, None, None)

    def test_is_included_in_fileset(self):
        incs = {"/common/src/*": ".scanignore"}
        excs = {"/common/src/*.so": ".scanignore"}
        assert not fileset.is_included(None, incs, excs)
        assert not fileset.is_included("", incs, excs)
        assert not fileset.is_included("/", incs, excs)
        assert fileset.is_included("/common/src/", incs, excs)
        assert not fileset.is_included("/common/bin/", incs, excs)

    def test_is_included_in_fileset_2(self):
        incs = {"src*": ".scanignore"}
        excs = {"src/ab": ".scanignore"}
        assert not fileset.is_included(None, incs, excs)
        assert not fileset.is_included("", incs, excs)
        assert not fileset.is_included("/", incs, excs)
        assert fileset.is_included("/common/src/", incs, excs)
        assert not fileset.is_included("src/ab", incs, excs)
        assert fileset.is_included("src/abbab", incs, excs)

    def test_is_included_is_included_exclusions(self):
        incs = {"/src/*": ".scanignore"}
        excs = {"/src/*.so": ".scanignore"}
        assert not fileset.is_included("/src/dist/build/mylib.so", incs, excs)

    def test_is_included_is_included_exclusions_2(self):
        incs = {"src": ".scanignore"}
        excs = {"src/*.so": ".scanignore"}
        assert fileset.is_included("/some/src/this/that", incs, excs)
        assert not fileset.is_included("/src/dist/build/mylib.so", incs, excs)

    def test_is_included_empty_exclusions(self):
        incs = {"/src/*": ".scanignore"}
        excs = {"": ".scanignore"}
        assert fileset.is_included("/src/dist/build/mylib.so", incs, excs)

    def test_is_included_sources(self):
        incs = {"/home/elf/elf-0.5/*": ".scanignore"}
        excs = {
            "/home/elf/elf-0.5/src/elf": ".scanignore",
            "/home/elf/elf-0.5/src/elf.o": ".scanignore",
        }
        assert not fileset.is_included("/home/elf/elf-0.5/src/elf", incs, excs)

    def test_is_included_dot_svn(self):
        incs = {"*/.svn/*": ".scanignore"}
        excs = {}
        assert fileset.is_included("home/common/tools/elf/.svn/", incs, excs)
        assert fileset.is_included("home/common/tools/.svn/this", incs, excs)
        assert not fileset.is_included("home/common/tools/this", incs, excs)

    def test_is_included_dot_svn_with_excludes(self):
        incs = {"*/.svn/*": ".scanignore"}
        excs = {"*/.git/*": ".scanignore"}
        assert fileset.is_included("home/common/tools/elf/.svn/", incs, excs)
        assert fileset.is_included("home/common/tools/.svn/this", incs, excs)
        assert not fileset.is_included("home/common/.git/this", incs, excs)

    def test_get_matches(self):
        patterns = {"*/.svn/*": ".scanignore"}
        assert fileset.get_matches("home/common/tools/elf/.svn/", patterns)
        assert fileset.get_matches("home/common/tools/.svn/this", patterns)
        assert not fileset.get_matches("home/common/.git/this", patterns)

    def test_get_matches_accepts_a_list_or_tuple(self):
        patterns = ["*/.svn/*"]
        assert fileset.get_matches("home/common/tools/elf/.svn/", patterns)

        patterns = ("*/.svn/*",)
        assert fileset.get_matches("home/common/tools/elf/.svn/", patterns)

    def test_positive_and_negative_patterns_from_config(self):
        patterns = [" # generated", " src/* ", "!src/build/*", " "]
        inc, exc = fileset.includes_excludes(patterns, "config")
        assert inc == {"src/*": "config"}
        assert exc == {"src/build/*": "config"}
        assert fileset.is_included("src/main.py", inc, exc)
        assert not fileset.is_included("src/build/generated.py", inc, exc)

    def test_matching_does_not_require_a_nonempty_message(self):
        assert fileset.is_included("src/a.py", includes={"*.py": ""})
        assert not fileset.is_included("src/a.py", excludes={"*.py": None})
        assert fileset.get_matches("a.py", {"*.py": ""}) == ""

    def test_leading_zeros_belong_to_first_segment(self):
        assert fileset.get_matches("/0/src/a", ["0/src/*"]) == "0/src/*"
        assert not fileset.get_matches("/01/src/a", ["1/src/*"])
        assert fileset.get_matches("0", ["0"]) == "0"

    def test_all_matches_is_a_list_even_without_candidates(self):
        assert fileset.get_matches("/", ["*"], all_matches=True) == []
        assert fileset.get_matches("src", {}, all_matches=True) == []
        assert fileset.get_matches(None, ["*"], all_matches=True) == []
