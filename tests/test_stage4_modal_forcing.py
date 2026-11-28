"""Owner-run numerical checks; this file does not launch ANSYS."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/stage4"))
from analyse_modal_forcing import amplitude_spectrum
from response_suite.analysis import EvidenceError


class SpectrumTests(unittest.TestCase):
    def test_bin_centred_sine_recovers_frequency_and_amplitude(self):
        t = np.arange(1000) / 1000
        q = 3 * np.sin(2 * np.pi * 50 * t) + 8
        f, amplitude, meta = amplitude_spectrum(t, q)
        self.assertEqual(f[np.argmax(amplitude)], 50)
        self.assertAlmostEqual(amplitude[50], 3, places=4)
        self.assertAlmostEqual(meta["removed_mean"], 8)
        self.assertAlmostEqual(meta["bin_spacing_Hz"], 1)
        self.assertAlmostEqual(meta["record_span_s"], .999)

    def test_nyquist_is_not_doubled(self):
        n = np.arange(1000)
        f, amplitude, _ = amplitude_spectrum(n / 1000, 2 * (-1.0)**n)
        self.assertEqual(f[-1], 500)
        self.assertAlmostEqual(amplitude[-1], 2, places=10)

    def test_odd_record_retains_highest_positive_frequency_scaling(self):
        n = np.arange(1001)
        f, amplitude, _ = amplitude_spectrum(n / 1001, 4 * np.sin(2*np.pi*50*n/1001))
        self.assertAlmostEqual(f[np.argmax(amplitude)], 50)
        self.assertAlmostEqual(amplitude[50], 4, places=4)

    def test_constant_load_has_no_demeaned_spectrum(self):
        _, amplitude, _ = amplitude_spectrum(np.arange(16), np.full(16, 7.0))
        np.testing.assert_array_equal(amplitude, np.zeros(9))

    def test_bad_clocks_and_nonfinite_inputs_are_rejected(self):
        t = np.arange(16, dtype=float)
        for index, replacement in ((3, 2), (3, 3.2), (3, np.nan)):
            bad = t.copy(); bad[index] = replacement
            with self.assertRaises(EvidenceError):
                amplitude_spectrum(bad, np.zeros(16))
        with self.assertRaises(EvidenceError):
            amplitude_spectrum(t, np.full(16, np.inf))
        with self.assertRaises(EvidenceError):
            amplitude_spectrum(t[:7], np.zeros(7))


if __name__ == "__main__":
    unittest.main()
