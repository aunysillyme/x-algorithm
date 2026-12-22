# SPDX-License-Identifier: Apache-2.0
import unittest

from xrex.utils.log_timer import duration


class DurationTest(unittest.TestCase):
    def test_units_and_sign(self):
        for seconds, expected in [
            (0, "0ms"),
            (0.125, "125ms"),
            (1, "1.00s"),
            (59.99, "59.99s"),
            (60, "1min0s"),
            (119.4, "1min59s"),
            (-3661, "-1h1min1s"),
        ]:
            with self.subTest(seconds=seconds):
                self.assertEqual(duration(seconds), expected)

    def test_rounded_values_carry_into_the_next_unit(self):
        for seconds, expected in [
            (0.9999, "1.00s"),
            (59.999, "1min0s"),
            (119.8, "2min0s"),
            (3599.9, "1h0min0s"),
            (-7199.9, "-2h0min0s"),
        ]:
            with self.subTest(seconds=seconds):
                self.assertEqual(duration(seconds), expected)
