#!/usr/bin/env python3

"""
Co-locales command-line argument test.
Usage: ./co-locales.py [COMPILER].
The -v flag prints verbose output, the -f flag will cause testing to stop when
the first test fails.
"""

import subprocess
import os
import sys


sys.path.insert(0, os.path.join(
    os.environ.get("CHPL_TEST_UTIL_DIR") or
    os.path.join(os.environ["CHPL_HOME"], "util"), "test"))
import chpl_unittest as cu


def setUpModule():
    cu.skip_unless_chplenv(CHPL_LAUNCHER=["slurm-srun", "slurm-gasnetrun_ibv"],
                          CHPL_COMM=["ofi", "gasnet"])
    cu.compile("hello.chpl")


class ColocaleArgs(cu.ChapelTestCase):
    env_unset = ["CHPL_RT_LOCALES_PER_NODE"]
    env_set = {"CHPL_LAUNCHER_SLURM_VERSION": "slurm",
               "CHPL_LAUNCHER_CORES_PER_LOCALE": "256"}

    def test_00_base(self):
        """One locale per node"""
        output = self.run_cmd("./hello -nl 4 -v --dry-run")
        self.assertTrue('--nodes=4 ' in output or '-N 4 ' in output)
        self.assertIn('--ntasks=4 ', output)
        self.assertNotIn("CHPL_RT_LOCALES_PER_NODE", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_01_1x1(self):
        """Still one locale per node"""
        output = self.run_cmd("./hello -nl 1x1 -v --dry-run")
        self.assertTrue('--nodes=1 ' in output or '-N 1 ' in output)
        self.assertIn('--ntasks=1 ', output)
        self.assertIn("CHPL_RT_LOCALES_PER_NODE=1 ", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_02_3x2(self):
        """Three nodes, two locales per node"""
        output = self.run_cmd("./hello -nl 3x2 -v --dry-run")
        self.assertTrue('--nodes=3 ' in output or '-N 3 ' in output)
        self.assertIn('--ntasks=6 ', output)
        self.assertIn("CHPL_RT_LOCALES_PER_NODE=2 ", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_03_1xd1(self):
        """One node, locales-per-node defaults to 1"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = '1'
        output = self.run_cmd("./hello -nl 1x -v --dry-run")
        self.assertTrue('--nodes=1 ' in output or '-N 1 ' in output)
        self.assertIn('--ntasks=1 ', output)
        self.assertNotIn("CHPL_RT_LOCALES_PER_NODE", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_04_3xd1(self):
        """Three nodes, locales-per-node defaults to 1"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = '1'
        output = self.run_cmd("./hello -nl 3x -v --dry-run")
        self.assertTrue('--nodes=3 ' in output or '-N 3 ' in output)
        self.assertIn('--ntasks=3 ', output)
        self.assertNotIn("CHPL_RT_LOCALES_PER_NODE", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_05_3xd2(self):
        """Three nodes, locales-per-node defaults to 2"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        output = self.run_cmd("./hello -nl 3x -v --dry-run")
        self.assertTrue('--nodes=3 ' in output or '-N 3 ' in output)
        self.assertIn('--ntasks=6 ', output)
        self.assertNotIn("CHPL_RT_LOCALES_PER_NODE", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_06_3xd_1(self):
        """Three nodes, locales-per-node is negative"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl 3x-1 -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            "<command-line arg>:1: error: Number of locales per node must be > 0.")

    def test_07_3xd0(self):
        """Three nodes, locales-per-node is zero"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl 3x0 -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            "<command-line arg>:1: error: Number of locales per node must be > 0.")

    def test_08_3xZ(self):
        """Three nodes, locales-per-node is not a number"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl 3xZ -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            '<command-line arg>:1: error: "Z" is not a valid number of co-locales.')

    def test_09_no_default(self):
        """Three nodes, no locales-per-node default"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl 3x -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            "<command-line arg>:1: error: CHPL_RT_LOCALES_PER_NODE must be set.")

    def test_10_negative_default(self):
        """Three nodes, locales-per-node default is negative"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = '-2'
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl 3x -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            "<command-line arg>:1: error: CHPL_RT_LOCALES_PER_NODE must be > 0.")

    def test_11_bogus_default(self):
        """Three nodes, locales-per-node default is bogus"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = 'bogus'
        output = self.run_cmd("./hello -nl 3x -v --dry-run")
        self.assertIn('warning: CHPL_RT_LOCALES_PER_NODE improper int value "bogus", assuming 1',
                      output)

    def test_12__3x2(self):
        """Negative 3 nodes"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl -3x2 -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            "<command-line arg>:1: error: Number of nodes must be > 0.")

    def test_13_0x2(self):
        """Zero nodes"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl 0x2 -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            "<command-line arg>:1: error: Number of nodes must be > 0.")

    def test_14_Zx2(self):
        """Bogus nodes"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl Zx2 -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            '<command-line arg>:1: error: "Z" is not a valid number of nodes.')

    def test_15_env_override(self):
        """Arg overrides CHPL_RT_LOCALES_PER_NODE"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = '4'
        output = self.run_cmd("./hello -nl 3x2 -v --dry-run")
        self.assertTrue('--nodes=3 ' in output or '-N 3 ' in output)
        self.assertIn('--ntasks=6 ', output)
        self.assertIn("CHPL_RT_LOCALES_PER_NODE=2 ", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

    def test_16_valid_suffixes(self):
        """Allow valid suffixes"""
        suffixes = {'s':'socket', 'socket':'socket', 'numa':'numa',
                    'llc':'cache', 'c':'core', 'core':'core'}
        for (s, t) in suffixes.items():
            with self.subTest(s=s, t=t):
                output=self.run_cmd("./hello -nl 3x2%s -v --dry-run" % s)
                self.assertTrue('--nodes=3 ' in output or '-N 3 ' in output)
                self.assertIn('--ntasks=6 ', output)
                self.assertIn("CHPL_RT_LOCALES_PER_NODE=2 ", output)
                self.assertIn('CHPL_RT_COLOCALE_OBJ_TYPE=%s ' % t, output)

    def test_17_invalid_suffix(self):
        """Reject invalid suffix"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl -3x2z -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            '<command-line arg>:1: error: "z" is not a valid suffix.')

    def test_18_invalid_suffix2(self):
        """Reject invalid suffix that starts with a valid character"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl -3x2ss -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            '<command-line arg>:1: error: "ss" is not a valid suffix.')

    def test_19_invalid_suffix3(self):
        """Suffix must follow locales-per-node"""
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            output = self.run_cmd("./hello -nl -3xs -v --dry-run")
        self.assertEqual(cm.exception.stdout.strip(),
            '<command-line arg>:1: error: "s" is not a valid number of co-locales.')

    def test_20_env_override(self):
        """Arg Mx1 overrides CHPL_RT_LOCALES_PER_NODE"""
        self.env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        output = self.run_cmd("./hello -nl 3x1 -v --dry-run")
        self.assertTrue('--nodes=3 ' in output or '-N 3 ' in output)
        self.assertIn('--ntasks=3 ', output)
        self.assertIn("CHPL_RT_LOCALES_PER_NODE=1 ", output)
        self.assertNotIn("CHPL_RT_COLOCALE_OBJ_TYPE", output)

if __name__ == '__main__':
    cu.main()

