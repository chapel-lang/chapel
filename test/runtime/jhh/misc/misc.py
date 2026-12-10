#!/usr/bin/env python3

"""
Miscellaneous runtime tests
Usage: ./misc.py [options] compiler
The -v flag prints verbose output, the -f flag will cause testing to stop when
the first test fails.
"""

import os
import sys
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
    cu.make("clean")
    cu.make()

def stringify(lst):
    return " ".join([str(i) for i in lst])

class AccessibleTests(cu.ChapelTestCase):
    """
    Tests handling of inaccessible cores and threads.
    """

    env_set = {"HWLOC_XMLFILE": "../topos/ex2.xml"}

    def run_cmd(self, cmd, check=False):
        return super().run_cmd(cmd, check=check)

    def setUp(self):
        super().setUp()
        self.sockets = 2
        self.numas = 4
        self.cores = 64
        self.threads = 2

    def getCores(self, base=0):
        return list(range(base, self.sockets * self.cores))

    def getLowThreads(self, base=0):
        return self.getCores(base)

    def getHighThreads(self, base=0):
        return [i+128 for i in self.getCores(base)]

    def getThreads(self, base=0):
        return self.getLowThreads(base) + self.getHighThreads(base)

    def test_00_base(self):
        """
        All cores and threads are accessible.
        """
        output = self.run_cmd("./tester")
        cpus = stringify(self.getCores())
        self.assertIn("Physical CPUs: %s\n" % cpus, output)
        cpus = stringify(self.getThreads())
        self.assertIn("Logical CPUs: %s\n" % cpus, output)

    def test_01_high_threads_inaccessible(self):
        """
        All cores and low-numbered threads are accessible.
        """
        output = self.run_cmd("./tester -m 0-127")
        cpus = stringify(self.getCores())
        self.assertIn("Physical CPUs: %s\n" % cpus, output)
        cpus = stringify(self.getLowThreads())
        self.assertIn("Logical CPUs: %s\n" % cpus, output)

    def test_02_low_threads_inaccessible(self):
        """
        All cores and high-numbered threads are accessible.
        """
        output = self.run_cmd("./tester -m 128-255")
        cpus = stringify(self.getCores())
        self.assertIn("Physical CPUs: %s\n" % cpus, output)
        cpus = stringify(self.getHighThreads())
        self.assertIn("Logical CPUs: %s\n" % cpus, output)

    def test_03_one_core_inaccessible(self):
        """
        All threads are inaccessible on core 0.
        """
        output = self.run_cmd("./tester -m 1-127,129-255")
        cpus = stringify(self.getCores(1))
        self.assertIn("Physical CPUs: %s\n" % cpus, output)
        cpus = stringify(self.getThreads(1))
        self.assertIn("Logical CPUs: %s\n" % cpus, output)

if __name__ == "__main__":
    cu.main()
