#!/usr/bin/env python3

"""
Heterogeneous core tests (different "kinds" of CPUs, in hwloc terminology).
Usage: ./cpuKinds.py. The -v flag prints verbose output, the -f flag will
cause testing to stop on the first test failure.
"""

import os
import sys
import shlex

sys.path.insert(
    0,
    os.path.join(
        os.environ.get("CHPL_TEST_UTIL_DIR")
        or os.path.join(os.environ["CHPL_HOME"], "util"),
        "test",
    ),
)
import chpl_unittest as cu


def setUpModule():
    cu.skip_unless_chplenv(CHPL_COMM=["none"])
    context = cu.ctx
    assert context is not None
    cu.skip_if(
        context.chplenv.get("CHPL_HWLOC", "none") == "none",
        "CHPL_HWLOC == none",
    )
    cu.compile("cpuKinds.chpl", library=True)
    compile_flags = shlex.split(cu.compileline("--compile"))
    library_flags = shlex.split(cu.compileline("--libraries"))
    cu.run(
        compile_flags
        + ["cpuKinds.c", "-Llib", "-lcpuKinds"]
        + library_flags
        + ["-o", "cpuKinds"]
    )


class SrunTests(cu.ChapelTestCase):
    env_set = {"HWLOC_XMLFILE": "alderLake.xml"}

    def run_cmd(self, cmd, check=False):
        return super().run_cmd(cmd, check=check)

    def test_00_base(self):
        """Use all cores on a homogeneous CPU"""
        self.env['HWLOC_XMLFILE'] = 'milan.xml'
        output = self.run_cmd("./cpuKinds")
        cpus = " ".join([ str(i) for i in range(0,128)])
        self.assertIn("Physical CPUs: " + cpus, output)
        cpus = " ".join([ str(i) for i in range(0,256)])
        self.assertIn("Logical CPUs: " + cpus, output)

    def test_01_base_mask(self):
        """Mask off one socket to verify that masking works"""
        self.env['HWLOC_XMLFILE'] = 'milan.xml'
        output = self.run_cmd("./cpuKinds -m 0-63,128-191")
        cpus = " ".join([ str(i) for i in range(0,64)])
        self.assertIn("Physical CPUs: " + cpus, output)
        cpus = " ".join([ str(i) for i in list(range(0,64)) + \
                        list(range(128,192))])
        self.assertIn("Logical CPUs: " + cpus, output)

    def test_02_performance(self):
        """Use only performance cores"""
        self.env['CHPL_RT_USE_PU_KIND'] = 'performance'
        output = self.run_cmd("./cpuKinds")
        self.assertIn("Physical CPUs: 0 2 4 6 8 10 12 14", output)
        self.assertIn("Logical CPUs: 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15",
                      output)

    def test_03_efficiency(self):
        """Use only efficiency cores"""
        self.env['CHPL_RT_USE_PU_KIND'] = 'efficiency'
        output = self.run_cmd("./cpuKinds")
        self.assertIn("Physical CPUs: 16 17 18 19 20 21 22 23", output)
        self.assertIn("Logical CPUs: 16 17 18 19 20 21 22 23", output)

    def test_04_all(self):
        """Use all cores"""
        self.env['CHPL_RT_USE_PU_KIND'] = 'all'
        output = self.run_cmd("./cpuKinds")
        self.assertIn(
            "Physical CPUs: 0 2 4 6 8 10 12 14 16 17 18 19 20 21 22 23",
            output)
        cpus = " ".join([ str(i) for i in range(0,24)])
        self.assertIn("Logical CPUs: " + cpus, output)

    def test_05_bogus(self):
        """Bogus core type"""
        self.env['CHPL_RT_USE_PU_KIND'] = 'bogus'
        output = self.run_cmd("./cpuKinds")
        self.assertIn(
            'error: "bogus" is not a valid value for CHPL_RT_USE_PU_KIND.',
            output)
        self.assertIn(
            'Must be one of "performance", "efficiency", or "all".',
            output)

    def test_06_no_accessible(self):
        """All of the desired type of cores are inaccessible"""
        self.env['CHPL_RT_USE_PU_KIND'] = 'performance'
        output = self.run_cmd("./cpuKinds -m 16-23")
        self.assertIn('error: No useable cores', output)

    def test_07_default(self):
        """Use performance cores by default"""
        self.env.pop('CHPL_RT_USE_PU_KIND', None)
        output = self.run_cmd("./cpuKinds")
        self.assertIn("Physical CPUs: 0 2 4 6 8 10 12 14", output)
        self.assertIn("Logical CPUs: 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15",
                      output)

if __name__ == "__main__":
    cu.main()
