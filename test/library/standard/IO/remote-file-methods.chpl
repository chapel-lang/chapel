// Test that fileReader/fileWriter/file methods work when called from a
// remote locale (i.e. inside an `on` block).  Regression coverage for
// https://github.com/chapel-lang/chapel/issues/24426 -- methods that
// reach into the C IO layer must be `on`-safe.
use IO;

config const n = 10;

// Write from a remote locale using a fileWriter.
{
  var outfile = open("remote-methods.txt", ioMode.cw);
  on Locales[numLocales-1] {
    var myWriter = outfile.writer(locking=false);
    for i in 0..#n do myWriter.write(i, " ");
  }
}

// Read back from the last locale using a fileReader, exercising several
// methods (seek, read, .file) on the remote locale.
{
  var infile = open("remote-methods.txt", ioMode.r);
  on Locales[numLocales-1] {
    var myReader = infile.reader(locking=false);
    // .file should be callable from a remote locale.
    assert(myReader.file == infile);
    myReader.seek(0);
    var first = myReader.read(int);
    myReader.seek((n-1)*2..#2);
    var last = myReader.read(int);
    writeln((first, last));
  }
}
