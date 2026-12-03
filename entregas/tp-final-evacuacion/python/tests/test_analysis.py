"""Pruebas del post-proceso con una salida sintética del motor."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tpfanalysis.io import iter_frames, read_run  # noqa: E402
from tpfanalysis.observables import (  # noqa: E402
    evacuation_time, flow, local_polarization, mode_counts, polarization, population, quantile_time, search_time,
    specific_flow, t90, unseen,
)
from tpfanalysis.stats import mean_ci95  # noqa: E402

SAMPLE = """# tpf evacuacion con SFM completo, manada y visibilidad
# scheme hybrid agents 3 side 10 door 0.8 desired_speed 1.5
# tau 0.5 kn 120000 kt 240000 noise 0 noise_time 0.1
agent 0 0.200000 69.220000
agent 1 0.210000 76.310000
agent 2 0.180000 56.060000
mode 0.000000000 0 1
mode 0.000000000 1 1
mode 0.000000000 2 0
frame 0.000000 3
0 1.0 2.0 0.0 -1.5 1
1 3.0 4.0 0.0 -1.5 1
2 5.0 1.0 0.0 -1.5 0
mode 1.500000000 0 0
exit 2.000000000 2
frame 2.000000 2
0 1.0 0.5 0.0 -1.0 0
1 3.0 1.0 0.0 -1.5 1
exit 3.000000000 0
exit 5.000000000 1
# end_time 5.000000000 exited 3 remaining 0 clogged 0 wall_seconds 0.010000
"""


class AnalysisTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "run.txt"
        self.path.write_text(SAMPLE)

    def tearDown(self):
        self.dir.cleanup()

    def test_read(self):
        run = read_run(self.path)
        self.assertEqual(run.agents, 3)
        self.assertEqual(run.scheme, "hybrid")
        self.assertEqual(run.frame_count, 2)
        self.assertTrue(run.finished)
        self.assertEqual(run.summary, {"end_time": 5.0, "exited": 3, "remaining": 0, "clogged": 0,
                                       "wall_seconds": 0.01})
        self.assertNotIn("end_time", run.params)
        self.assertAlmostEqual(run.mass[2], 56.06)

    def test_old_footer(self):
        # Corridas anteriores al 02/12: pie de tres renglones con los contadores del esquema.
        old = SAMPLE.replace("# end_time 5.000000000 exited 3 remaining 0 clogged 0 wall_seconds 0.010000\n",
                             "# end_time 5.000000000 steps 2500 events 3 agent_steps 6000 switches 1\n"
                             "# isolated_unrelaxed_steps 10 clogged 1\n"
                             "# exited 2 remaining 1 bound_violations 0 max_speed 1.500000 wall_seconds 0.010000\n")
        self.path.write_text(old)
        run = read_run(self.path)
        self.assertEqual((run.summary["clogged"], run.summary["exited"], run.summary["remaining"]), (1, 2, 1))
        self.assertFalse(run.finished)

    def test_population_and_evacuation(self):
        run = read_run(self.path)
        np.testing.assert_array_equal(population(run, np.array([0.0, 2.0, 4.0, 6.0])), [3, 2, 1, 0])
        self.assertEqual(evacuation_time(run), 5.0)
        self.assertGreater(flow(run, 0.0, 1.0), 0.0)

    def test_modes(self):
        run = read_run(self.path)
        ed, ts = mode_counts(run, np.array([0.0, 1.0, 1.6, 2.5, 4.0]))
        np.testing.assert_array_equal(ed, [2, 2, 1, 1, 1])
        np.testing.assert_array_equal(ts, [1, 1, 2, 1, 0])

    def test_frames(self):
        frames = list(iter_frames(self.path))
        self.assertEqual(len(frames), 2)
        np.testing.assert_array_equal(frames[1].ids, [0, 1])
        np.testing.assert_allclose(frames[1].position[0], [1.0, 0.5])
        self.assertEqual(frames[1].mode[1], 1)
        np.testing.assert_array_equal(frames[1].heading, np.zeros((2, 2)))  # salida sin dirección propia


# Diez agentes: 0 y 1 ven la puerta desde t = 0, los demás la ven más tarde (el 9, nunca).
SIGHT = """# tpf evacuacion con SFM completo, manada y visibilidad
# scheme tsdmd agents 10 side 10 door 0.8 desired_speed 1.5
# social_a 2000 social_b 0.08 social_cutoff 1 visibility 3 panic 0.5
""" + "".join(f"agent {i} 0.200000 70.000000\n" for i in range(10)) + """seen 0.000000 0
seen 0.000000 1
frame 0.000000 10
0 5.0 1.0 0.0 -1.5 0 0.0 0.0
1 5.5 1.0 0.0 -1.5 0 0.0 0.0
2 1.0 5.0 1.5 0.0 0 1.0 0.0
3 2.0 5.0 1.5 0.0 0 1.0 0.0
4 3.0 5.0 0.0 1.5 0 0.0 1.0
5 4.0 5.0 0.0 0.0 0 -1.0 0.0
6 1.0 8.0 1.5 0.0 0 1.0 0.0
7 2.0 8.0 1.5 0.0 0 1.0 0.0
8 3.0 8.0 1.5 0.0 0 1.0 0.0
9 4.0 8.0 1.5 0.0 0 1.0 0.0
""" + "".join(f"seen {t:.6f} {i}\n" for t, i in [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)]) + \
    "".join(f"exit {t:.9f} {i}\n" for t, i in [(2, 0), (3, 1), (4, 2), (5, 3), (6, 4), (7, 5), (8, 6), (9, 7), (10, 8)]) + """# end_time 20.000000000 exited 9 remaining 1 clogged 0 wall_seconds 0.010000
"""


class SightTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "run.txt.gz"
        import gzip
        with gzip.open(self.path, "wt") as fh:
            fh.write(SIGHT)

    def tearDown(self):
        self.dir.cleanup()

    def test_quantiles(self):
        run = read_run(self.path)  # comprimida
        self.assertEqual(len(run.seen), 9)
        self.assertEqual(t90(run), 10.0)               # la novena salida
        self.assertTrue(np.isnan(quantile_time(run, 1.0)))  # el 9 nunca salió
        self.assertEqual(search_time(run, 0.9), 7.0)   # la novena vista
        self.assertTrue(np.isnan(search_time(run, 1.0)))
        np.testing.assert_array_equal(unseen(run, np.array([0.0, 1.5, 7.0])), [8, 7, 1])

    def test_specific_flow(self):
        run = read_run(self.path)
        # Entre la salida 0 (t = 2) y la 9 (índice ceil(0,9 * 9) = 9, fuera de rango -> la 8, t = 10).
        self.assertAlmostEqual(specific_flow(run), flow(run) / 0.8)

    def test_polarization(self):
        run = read_run(self.path)
        times, va, count = polarization(self.path, run)
        self.assertEqual(count[0], 8)
        # 6 buscan hacia +x, 1 hacia +y y 1 quieto (no cuenta): |(6, 1)| / 7.
        self.assertAlmostEqual(va[0], np.hypot(6.0, 1.0) / 7.0)

    def test_heading(self):
        frame = next(iter_frames(self.path))
        np.testing.assert_array_equal(frame.heading[:2], np.zeros((2, 2)))  # 0 y 1 ven la puerta
        np.testing.assert_array_equal(frame.heading[5], [-1.0, 0.0])         # quieto, pero con dirección propia


class StatsTest(unittest.TestCase):
    def test_mean_ci95(self):
        # Desvío muestral 1 con n = 4: semiancho = t(0,975; 3 gl) / sqrt(4).
        mean, half, n = mean_ci95([1.0, 2.0, 2.0, 3.0, float("nan")])
        self.assertEqual((mean, n), (2.0, 4))
        self.assertAlmostEqual(half, 3.182 * np.std([1.0, 2.0, 2.0, 3.0], ddof=1) / 2.0)
        self.assertTrue(np.isnan(mean_ci95([5.0])[1]))



# Cinco agentes que buscan (d_vis = 3 m): 0 y 1 van hacia +x, 2 y 3 hacia -x a 10 m de ellos
# (como en lados opuestos de un anillo) y 4 está solo. 5 ya ve la puerta y no cuenta.
RING = """# tpf evacuacion con SFM completo, manada y visibilidad
# scheme tsdmd agents 6 side 20 door 0.8 desired_speed 1.5
# social_a 2000 social_b 0.08 social_cutoff 1 visibility 3 panic 0
""" + "".join(f"agent {i} 0.200000 70.000000\n" for i in range(6)) + """seen 0.000000 5
frame 0.000000 6
0 5.0 10.0 1.5 0.0 0 1.0 0.0
1 6.0 10.0 1.4 0.1 0 1.0 0.0
2 15.0 10.0 -1.5 0.0 0 -1.0 0.0
3 16.0 10.0 -1.5 0.0 0 -1.0 0.0
4 10.0 18.0 0.0 1.5 0 0.0 1.0
5 10.0 1.0 0.0 -1.5 0 0.0 0.0
exit 9.000000000 5
# end_time 10.000000000 exited 1 remaining 5 clogged 0 wall_seconds 0.010000
"""


class LocalPolarizationTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "ring.txt"
        self.path.write_text(RING)

    def tearDown(self):
        self.dir.cleanup()

    def test_ring(self):
        run = read_run(self.path)
        _, va, _ = polarization(self.path, run)
        self.assertLess(va[0], 0.25)  # global: los pares opuestos casi se cancelan
        times, phi, count = local_polarization(self.path, run)
        self.assertEqual(count[0], 4)  # el 4 no tiene vecinos y el 5 ve la puerta
        u1 = np.array([1.4, 0.1]) / np.hypot(1.4, 0.1)
        pair = np.linalg.norm(np.array([1.0, 0.0]) + u1) / 2
        self.assertAlmostEqual(phi[0], (pair + pair + 1.0 + 1.0) / 4)
        _, phi_wide, count_wide = local_polarization(self.path, run, radius=30.0)
        self.assertEqual(count_wide[0], 5)  # con un radio que abarca todo, es casi la global
        self.assertLess(phi_wide[0], 0.3)


if __name__ == "__main__":
    unittest.main()
