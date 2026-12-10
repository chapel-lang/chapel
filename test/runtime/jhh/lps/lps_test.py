#!/usr/bin/env python3

"""
Locale-per-socket tests. Usage: ./lps_test.py. The -v flag prints
verbose output, the -f flag will cause testing to stop when the
first test fails.
"""

import os
import sys
import unittest

sys.path.insert(
    0,
    os.path.join(
        os.environ.get("CHPL_TEST_UTIL_DIR")
        or os.path.join(os.environ["CHPL_HOME"], "util"),
        "test",
    ),
)
import chpl_unittest as cu


launcher = None
comm = None


def setUpModule():
    global launcher, comm
    cu.skip_unless_chplenv(
        CHPL_LAUNCHER=["slurm-srun", "slurm-gasnetrun_ibv"],
        CHPL_COMM=["ofi", "gasnet"],
    )
    context = cu.ctx
    assert context is not None
    launcher = context.chplenv["CHPL_LAUNCHER"]
    comm = context.chplenv["CHPL_COMM"]
    cu.compile("lps_test.chpl")

class LocalePerSocket(cu.ChapelTestCase):
    @classmethod
    def setUpClass(cls):
        v = cu.run("sinfo --version").split()[1]
        fields = v.split('.')
        major = int(fields[0])
        if major < 23:
            # older versions of sinfo do not support %i
            fmt = "%X %Y %Z"
        else:
            fmt = "%X %Y %Z %i"
        cmd = ["sinfo", "--format=" + fmt, "--noheader", "--exact"]
        partition = os.environ.get('CHPL_LAUNCHER_PARTITION')
        if partition is not None:
            cmd += ["--partition", partition]

        output = cu.run(cmd)
        for line in output.splitlines():
            fields = line.split()
            # skip lines with reservation info
            if len(fields) == 3:
                (cls.sockets, cls.cores, cls.threads) = \
                    [int(i) for i in fields]
                break

    env_set = {"QTHREAD_INFO": "2"}
    env_unset = ["CHPL_RT_LOCALES_PER_NODE"]

    def getCores(self, socket, reserved = 0):
        if socket == "all":
            return ':'.join([self.getCores(i)
                            for i in range(0,self.sockets)])
        else:
            return ':'.join([str(i + (socket * self.cores))
                            for i in range(0,self.cores-reserved)])

    def getThreads(self, socket, reserved = 0):
        if socket == "all":
            return ':'.join([self.getCores(i, reserved)
                        for i in range(0,self.sockets * self.threads)])
        return ':'.join([self.getCores(socket + i * self.sockets,
                        reserved) for i in range(0, self.threads)])

    # Check standard srun arguments
    def checkArgs(self, nodes, tasks, tasksPerNode, cpusPerTask,
                  cpuBind, output):
        self.assertTrue('--nodes=%d' % nodes in output or '-N %d' % nodes in output)
        self.assertIn('--ntasks=%d' % tasks, output)
        if launcher != 'slurm-gasnetrun_ibv':
            self.assertIn('--cpus-per-task=%d' % cpusPerTask, output)
            if (cpuBind != None):
                self.assertIn('--cpu-bind=%s' % cpuBind, output)
            else:
                self.assertNotIn('--cpu-bind', output)
        self.assertNotIn('--ntasks-per-node', output)

    def mrAllocatedRequired(self):
        output = cu.run("srun fi_info -v")
        for line in output.splitlines():
            if "mr_mode" in line:
                if "FI_MR_ALLOCATED" in line:
                    return True
                else:
                    break
        return False

    def test_00_base(self):
        global cls
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(2, 2, 1, self.sockets * self.cores * self.threads,
                       None, output)
        self.assertIn('oversubscribed = False', output)
        self.assertIn('Using %d Shepherds' % (self.sockets * self.cores),
                      output)
        self.assertIn("QT_CPUBIND = " + self.getCores("all"),
                      output)

    def test_01_oversubscribed_env(self):
        # Being oversubscribed should have no effect on the number
        # of shepherds.
        if self.mrAllocatedRequired():
            self.skipTest("FI_MR_ALLOCATED is required by provider")
        env = self.env
        env['CHPL_RT_OVERSUBSCRIBED'] = 'true'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(2, 2, 1, self.sockets * self.cores * self.threads,
                       None, output)
        self.assertIn('oversubscribed = True', output)
        self.assertIn('Using %s Shepherds' % (self.sockets * self.cores),
                      output)
        self.assertIn("QT_CPUBIND = " + self.getCores("all"), output)

    def test_02_two_lpn(self):
        # One locale per socket. Each locale only uses the cores in
        # its socket.
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.sockets * self.cores, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('Using %s Shepherds' % self.cores, output)
        self.assertIn("QT_CPUBIND = " + self.getCores(0), output)
        self.assertIn("QT_CPUBIND = " + self.getCores(1), output)

    def test_03_four_lpn(self):
        # Four locales per node is an error if CHPL_RT_LOCALES_PER_NODE
        # is set.
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '4'
        output = self.run_cmd(['./lps_test', '-nl', '4', '-v'])
        self.assertIn('error: The number of locales on the node is '
                      'greater than the number of sockets (4 > 2).',
                      output)

    def test_04_one_locale(self):
        # One locale uses only the cores in its socket.
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        output = self.run_cmd(['./lps_test', '-nl', '1', '-v'])
        self.checkArgs(1, 1, 2, self.sockets * self.cores * self.threads,
                       'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('Using %s Shepherds' % self.cores, output)
        self.assertIn("QT_CPUBIND = " + self.getCores(0), output)

    def test_05_two_lpn_oversubscribed(self):
        # CHPL_RT_OVERSUBSCRIBED should have no effect when there is
        # one locale per socket
        if self.mrAllocatedRequired():
            self.skipTest("FI_MR_ALLOCATED is required by provider")
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        env['CHPL_RT_OVERSUBSCRIBED'] = 'true'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.sockets * self.cores, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('oversubscribed = True', output)
        self.assertIn('Using %s Shepherds' % self.cores, output)
        self.assertIn("QT_CPUBIND = " + self.getCores(0), output)
        self.assertIn("QT_CPUBIND = " + self.getCores(1), output)

    def test_06_no_ht(self):
        # If SLURM_HINT=nomultithread then the launcher should request
        # only one PU per core and the locales should only use the
        # same.
        env = self.env
        env['SLURM_HINT'] = 'nomultithread'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(2, 2, 1, self.sockets * self.cores, None, output)
        self.assertNotIn('using socket', output)
        self.assertNotIn('using socket', output)
        self.assertIn('Using %s Shepherds' % (self.sockets * self.cores),
                      output)
        self.assertIn("QT_CPUBIND = " + self.getCores("all"), output)

    def test_07_two_lpn_no_ht(self):
        # If SLURM_HINT=nomultithread then each locale should only use one
        # PU per core.
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        env['SLURM_HINT'] = 'nomultithread'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.sockets * self.cores, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('Using %s Shepherds' % self.cores, output)
        self.assertIn("QT_CPUBIND = " + self.getCores(0), output)
        self.assertIn("QT_CPUBIND = " + self.getCores(1), output)

    def test_08_ht_shepherds(self):
        # One worker per PU with hyperthreading.
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        env['CHPL_RT_NUM_THREADS_PER_LOCALE'] = \
            '%s' % (self.sockets * self.cores)
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.sockets * self.cores, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('Using %s Shepherds' % (self.cores * self.threads),
                      output)
        self.assertIn("QT_CPUBIND = " + self.getThreads(0), output)
        self.assertIn("QT_CPUBIND = " + self.getThreads(1), output)

    def test_09_no_ht_ht_shepherds(self):
        # When SLURM_HINT=nomultithread and
        # CHPL_RT_NUM_THREADS_PER_LOCALE indicates to use
        # hyperthreading, the number of threads/shepherds should be
        # reduced to the number of cores.
        if launcher == 'slurm-gasnetrun_ibv':
            self.skipTest('slurm-gasnetrun_ibv does not implement SLURM_HINT=nomultithread')
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        env['CHPL_RT_NUM_THREADS_PER_LOCALE'] = str(self.sockets * self.cores)
        env['SLURM_HINT'] = 'nomultithread'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.cores * self.threads, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('Using %s Shepherds' % self.cores, output)
        self.assertIn("QT_CPUBIND = " + self.getCores(0), output)
        self.assertIn("QT_CPUBIND = " + self.getCores(1), output)

    def test_10_reserved(self):
        # One core is reserved for the AM handler thread
        if comm == 'gasnet':
            self.skipTest("CHPL_COMM=gasnet does not support dedicated progress thread")
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        env['CHPL_RT_COMM_OFI_DEDICATED_AMH_CORES'] = 'true'
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.sockets * self.cores, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('Using %s Shepherds' % (self.cores - 1), output)
        self.assertIn("QT_CPUBIND = " + self.getCores(0,1), output)
        self.assertIn("QT_CPUBIND = " + self.getCores(1,1), output)

    def test_11_ht_reserved(self):
        # One core is reserved for the AM handler thread when using
        # hyperthreading.
        if comm == 'gasnet':
            self.skipTest("CHPL_COMM=gasnet does not support dedicated progress thread")
        env = self.env
        env['CHPL_RT_LOCALES_PER_NODE'] = '2'
        env['CHPL_RT_COMM_OFI_DEDICATED_AMH_CORES'] = 'true'
        env['CHPL_RT_NUM_THREADS_PER_LOCALE'] = str(self.sockets * self.cores)
        output = self.run_cmd("./lps_test -nl 2 -v")
        self.checkArgs(1, 2, 2, self.sockets * self.cores, 'none', output)
        self.assertIn('using socket 0', output)
        self.assertIn('using socket 1', output)
        self.assertIn('Using %d Shepherds' % (self.sockets * self.cores - 2),
                      output)
        self.assertIn("QT_CPUBIND = " + self.getThreads(0,1),
                      output)
        self.assertIn("QT_CPUBIND = " + self.getThreads(1,1),
                      output)

    @unittest.skip("should not be considered oversubscribed")
    def test_12_oversubscribed_no_env(self):
        # Detect and allow oversubscription w/out CHPL_RT_OVERSUBSCRIBED
        # and CHPL_RT_LOCALES_PER_NODE set.
        env = self.env
        env['PMI_MAX_KVS_ENTRIES'] = '20'
        env['PMI_NO_PREINITIALIZE'] = 'y'
        output = self.run_cmd(['srun', '-l', '--quiet', '--nodes=1',
                    '--ntasks=3',
                    '--ntasks-per-node=3', '--cpus-per-task=16',
                    '--exclusive', '--kill-on-bad-exit',
                    './lps_test_real', '-nl', '3', '-v'])
        self.assertIn('oversubscribed = True', output)
        self.assertIn('Using 8 Shepherds', output)

if __name__ == "__main__":
    cu.main()
