import unittest
from test.fixtures import fixture_hed_path
from unittest import mock

import matplotlib.pyplot as plt
import numpy as np

from pyMEA import detect_peak_neg, read_MEA
from pyMEA.presentation.plot import waveform

CH = 32


class TestPlotPeaksPosition(unittest.TestCase):
    """plotPeaks のピーク印が start/end によらず波形上の正しい位置に描かれることを保証する。"""

    @classmethod
    def setUpClass(cls):
        path = fixture_hed_path("cardio").__str__()
        cls.mea = read_MEA(path, 0, 3, 450)
        cls.peaks = detect_peak_neg(cls.mea.data)
        cls.mea_offset = read_MEA(path, 1, 3, 450)
        cls.peaks_offset = detect_peak_neg(cls.mea_offset.data)

    def _plot_markers(self, mea, peaks, start, end):
        """plotPeaks を実行し、ピーク印として描かれた (x, y) を返す"""
        with mock.patch.object(waveform.plt, "plot", wraps=plt.plot) as plot:
            mea.fig.plotPeaks(CH, peaks, start=start, end=end, isBuf=True)
        markers = [c.args for c in plot.call_args_list if c.args[2:3] == (".",)]
        self.assertEqual(1, len(markers))
        return np.asarray(markers[0][0]), np.asarray(markers[0][1])

    def _expected(self, mea, peaks, start, end):
        """窓内のピークについて、波形上の (時刻, 電位) を返す"""
        fs = mea.data.SAMPLING_RATE
        start_frame = int((start - mea.data.start) * fs)
        end_frame = int((end - mea.data.start) * fs)
        p = peaks[CH]
        p = p[(start_frame <= p) & (p < end_frame)]
        return mea.data[0][p], mea.data[CH][p]

    def _assert_markers(self, mea, peaks, start, end):
        x, y = self._plot_markers(mea, peaks, start, end)
        expected_x, expected_y = self._expected(mea, peaks, start, end)
        self.assertGreater(len(expected_x), 0)
        np.testing.assert_array_equal(expected_x, x)
        np.testing.assert_array_equal(expected_y, y)

    def test_startがデータ先頭なら検出位置に印が出る(self):
        self._assert_markers(self.mea, self.peaks, 0, 3)

    def test_startを途中にしても範囲外参照せず正しい位置に印が出る(self):
        # 修正前は IndexError になっていたケース
        self._assert_markers(self.mea, self.peaks, 2, 3)

    def test_startを途中にしても印がstart分ずれない(self):
        # 修正前はエラーにならず印だけ後ろにずれていたケース
        self._assert_markers(self.mea, self.peaks, 0.3, 2.6)

    def test_読み込み開始時刻が0でないデータでも正しい位置に印が出る(self):
        self._assert_markers(self.mea_offset, self.peaks_offset, 1.5, 3)

    def test_窓の先頭ちょうどのピークも描かれる(self):
        fs = self.mea.data.SAMPLING_RATE
        first = self.peaks[CH][1]
        start = first / fs
        self.assertEqual(first, int(start * fs))

        x, _ = self._plot_markers(self.mea, self.peaks, start, 3)
        self.assertEqual(self.mea.data[0][first], x[0])


if __name__ == "__main__":
    unittest.main()
