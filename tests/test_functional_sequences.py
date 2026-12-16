#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/commoncode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

from array import array
import sys
from unittest import TestCase

from commoncode.functional import flatten
from commoncode.functional import memoize


class TestSequences(TestCase):
    def test_deep_flatten(self):
        data = ["end"]
        for _ in range(sys.getrecursionlimit() + 10):
            data = [data]
        self.assertEqual(flatten(data), ["end"])

    def test_generators_are_consumed_in_order(self):
        def chunks():
            items = [1]
            yield items
            items[:] = [2]
            yield items

        self.assertEqual(flatten([chunks()]), [1, 2])

    def test_recursive_sequence(self):
        data = []
        data.append(data)
        with self.assertRaises(RecursionError):
            flatten(data)

    def test_shared_subsequence(self):
        data = [1, 2]
        self.assertEqual(flatten([data, data]), [1, 2, 1, 2])


class TestCache(TestCase):
    def test_list_argument_preserves_its_api(self):
        @memoize
        def copy_items(items):
            return items.copy()

        self.assertEqual(copy_items(["abc"]), ["abc"])

    def test_mixed_sequence_keys(self):
        kind = memoize(type)
        self.assertIs(kind((1,)), tuple)
        self.assertIs(kind([1]), list)

    def test_array_typecode_is_not_discarded(self):
        @memoize
        def width(items):
            return items.itemsize

        small = array("b", [1])
        large = array("q", [1])
        self.assertEqual(width(small), small.itemsize)
        self.assertEqual(width(large), large.itemsize)

    def test_numeric_type_collisions(self):
        kind = memoize(type)
        self.assertIs(kind(1), int)
        self.assertIs(kind(True), bool)

    def test_nested_sequence_arguments(self):
        calls = []

        @memoize
        def total(items):
            calls.append(1)
            return sum(items[0])

        self.assertEqual(total([[1, 2]]), 3)
        self.assertEqual(total([[1, 2]]), 3)
        self.assertEqual(len(calls), 1)

    def test_cache_bypass_with_keywords(self):
        calls = []

        @memoize
        def record(value):
            calls.append(value)

        record(value=1)
        record(value=1)
        self.assertEqual(calls, [1, 1])
