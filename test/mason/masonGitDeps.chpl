use Package;
use BuildInfo;
use IO;
import ThirdParty.Pathlib.path;
use ThirdParty.Pathlib.IOHelpers;

proc main() {
  const cwd = path.cwd();
  var m = MasonPackage.fromLock(openReader(cwd / "gitTest.lock"), cwd);
  writeln("Package name: ", m);
  const sources = m.getSourceFiles();
  writeln("Compilation options: ", sources);
  // ensure the git path to the two dependencies exist
  writeln(sources.find("/git/DummyRepo-master/src/DummyRepo.chpl") > 0);
  writeln(sources.find("/git/SecondRepo-test-branch/src/SecondRepo.chpl") > 0);
}
