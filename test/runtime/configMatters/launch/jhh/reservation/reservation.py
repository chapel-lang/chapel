#!/usr/bin/env python3

"""
Slurm reservation tests. Usage: ./reservation.py [COMPILER]. The -v flag prints
verbose output, the -f flag will cause testing to stop when the
first test fails.
"""

import subprocess
import os
import sys


sys.path.insert(0, os.path.join(
    os.environ.get("CHPL_TEST_UTIL_DIR") or
    os.path.join(os.environ["CHPL_HOME"], "util"), "test"))
import chpl_unittest as cu


def setUpModule():
    cu.skip_unless_chplenv(CHPL_LAUNCHER=["slurm-srun"])
    cu.skip_if(os.environ.get('CHPL_RT_LOCALES_PER_NODE', '1') != '1',
               "CHPL_RT_LOCALES_PER_NODE != 1")
    cu.skip_if(os.environ.get('SLURM_HINT') == 'nomultithread',
               "SLURM_HINT == nomultithread")
    cu.compile("hello.chpl")


class SrunTests(cu.ChapelTestCase):
    path_prepend = ["bin"]
    env_unset = ["CHPL_LAUNCHER_PARTITION", "CHPL_LAUNCHER_CORES_PER_LOCALE",
                 "CHPL_LAUNCHER_USE_SBATCH", "CHPL_TEST_SBATCH_LARGE_OUTPUT",
                 "CHPL_TEST_SINFO_LARGE_OUTPUT"]

    def test_00_base(self):
        """No partition nor reservation"""
        output = self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn('--cpus-per-task=256', output)

    # Partition tests, no reservation

    def test_01_part0(self):
        """SLURM_PARTITION specifies a partition"""
        self.env['SLURM_PARTITION'] = "foo"
        output = self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn('--cpus-per-task=128', output)
        self.assertIn('--partition=foo', output)

    def test_02_part1(self):
        """SLURM_PARTITION specifies a different partition"""
        self.env['SLURM_PARTITION'] = "bar"
        output = self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn('--cpus-per-task=96', output)
        self.assertIn('--partition=bar', output)

    def test_03_part2(self):
        """CHPL_LAUNCHER_PARTITION has precedence"""
        self.env['SLURM_PARTITION'] = "bar"
        self.env['CHPL_LAUNCHER_PARTITION'] = "foo"
        output = self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn('--cpus-per-task=128', output)
        self.assertIn('--partition=foo', output)

    def test_04_part3(self):
        """--partition has precedence"""
        self.env['CHPL_LAUNCHER_PARTITION'] = "bar"
        output = self.run_cmd("./hello -nl 1 -v --dry-run --partition=foo")
        self.assertIn('--cpus-per-task=128', output)
        self.assertIn('--partition=foo', output)

    def test_05_part4(self):
        """SLURM_JOB_PARTITION has precedence"""
        self.env['SLURM_JOB_PARTITION'] = "foo"
        output = self.run_cmd("./hello -nl 1 -v --dry-run --partition=bar")
        self.assertIn('--cpus-per-task=128', output)
        self.assertIn('--partition=foo', output)

    # Reservation tests

    def test_06_res_foo(self):
        """Inside a reservation"""
        self.env['SLURM_JOB_PARTITION'] = "foo"
        self.env['SLURM_RESERVATION'] = "res_foo"
        output = self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn('--cpus-per-task=64', output)
        self.assertIn('--partition=foo', output)

    def test_07_res_bar(self):
        """Inside a different reservation"""
        self.env['SLURM_JOB_PARTITION'] = "bar"
        self.env['SLURM_RESERVATION'] = "res_bar"
        output = self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn('--cpus-per-task=48', output)
        self.assertIn('--partition=bar', output)

    def test_08_large_sbatch_output(self):
        """Reject utility output that exceeds the version buffer"""
        if 'CHPL_LAUNCHER_USE_SBATCH' in self.env:
            self.skipTest("Test requires the interactive launcher")
        self.env['CHPL_TEST_SBATCH_LARGE_OUTPUT'] = '1'
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn("Unable to run 'sbatch' (output too large)",
                      cm.exception.stdout)

    def test_09_large_sinfo_stderr(self):
        """Drain oversized utility output from both pipes without overflowing"""
        if 'CHPL_LAUNCHER_USE_SBATCH' in self.env:
            self.skipTest("Test requires the interactive launcher")
        self.env['CHPL_TEST_SINFO_LARGE_OUTPUT'] = '1'
        with self.assertRaises(subprocess.CalledProcessError) as cm:
            self.run_cmd("./hello -nl 1 -v --dry-run")
        self.assertIn("Unable to run 'sinfo' (output too large)",
                      cm.exception.stdout)

class SbatchTests(SrunTests):
    env_set = {"CHPL_LAUNCHER_USE_SBATCH": "true"}

    def run_cmd(self, cmd, check=True):
        """Use the contents of the batch file as output"""
        output = super().run_cmd(cmd, check=check)
        batch = output.split()[-1]
        with open(batch) as fd:
            output = fd.read()
        os.unlink(batch)
        return output

if __name__ == '__main__':
    cu.main()

