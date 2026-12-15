import MemDiagnostics;

class C {
  param size: int;
  var x: size*uint(8);
}

class D {
  var size: int;
  var x: [1..size] uint(8);
}

// use a preallocated array to avoid allocations in the loop
config const maxAllocs = 1024;
var initAllocs, curAllocs: [0..<maxAllocs] 2*uint;
var numInitAllocs = -1;

proc main() {
  test();

  var c27 = new unmanaged C(27); // allocates 32 bytes

  test();

  var d45 = new unmanaged D(45); // allocates 45 bytes

  test();


  assert(c27.x[3]==0); // to keep the object alive
  delete c27;

  test();

  assert(d45.x[3]==0); // to keep the object alive
  delete d45;

  test();
}

proc test() {
  writeln("Allocations");

  var n = 0;
  // DO NOT ALLOCATE IN THIS LOOP
  // allocations in this loop cause variations in the output of allocations()
  for alloc in MemDiagnostics.allocations() {
    if n == maxAllocs then halt("too many allocations, increase maxAllocs");
    curAllocs[n] = alloc;
    n += 1;
  }

  if numInitAllocs < 0 {
    initAllocs = curAllocs;
    numInitAllocs = n;
  } else {
    for (addr, size) in curAllocs[0..<n] {
      var isInit = false;
      for i in 0..<numInitAllocs do
        if initAllocs[i] == (addr, size) then isInit = true;
      if !isInit then
        writef("Address: 0x%xu Size: %i\n", addr, size);
    }
  }
  writeln();
}

