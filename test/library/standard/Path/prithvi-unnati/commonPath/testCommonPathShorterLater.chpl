// A path shorter than the mismatch position that comes after the mismatch
// must still limit the common prefix.
use Path;

writeln(commonPath("/a/b/c", "/a/b/d", "/a"));
writeln(commonPath(["/a/b/c", "/a/b/d", "/a"]));
writeln(commonPath("a/b/c/d", "a/b/c/e", "a/b"));
writeln(commonPath(["a/b/c/d", "a/b/c/e", "a/b"]));
