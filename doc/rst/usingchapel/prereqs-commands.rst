  * Alma Linux 8::

      sudo dnf upgrade
      sudo dnf install epel-release
      sudo dnf install gcc-toolset-10 gcc-toolset-10-gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install llvm-devel clang clang-devel
      source /opt/rh/gcc-toolset-10/enable


  * Alma Linux 9, 10::

      sudo dnf upgrade
      sudo dnf install epel-release
      sudo dnf install gcc gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install llvm-devel clang clang-devel


  * Alpine 3.22, 3.23, 3.24::

      sudo apk add gcc g++ m4 perl python3 python3-dev bash make gawk git cmake libunwind-dev coreutils
      sudo apk add llvm-dev clang-dev clang-static llvm-static


  * Amazon Linux 2023::

      sudo dnf upgrade
      sudo dnf install gcc gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install clang clang-devel llvm-devel


  * Arch::

      sudo pacman -Syu
      sudo pacman -S base-devel
      sudo pacman -S cmake git python libunwind
      sudo pacman -S llvm clang


  * CentOS Stream 9, 10::

      sudo dnf upgrade
      sudo dnf install epel-release
      sudo dnf install gcc gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install llvm-devel clang clang-devel


  * Debian 12 "Bookworm"::

      sudo apt-get update
      sudo apt-get install gcc g++ m4 perl python3 python3-dev bash make mawk git pkg-config cmake libunwind-dev
      sudo apt-get install llvm-16-dev llvm-16 llvm-16-tools clang-16 libclang-16-dev libclang-cpp16-dev libedit-dev


  * Debian 13 "Trixie"::

      sudo apt-get update
      sudo apt-get install gcc g++ m4 perl python3 python3-dev bash make mawk git pkg-config cmake libunwind-dev
      sudo apt-get install llvm-dev llvm clang libclang-dev libclang-cpp-dev libedit-dev


  * Fedora 44, 45::

      sudo dnf upgrade
      sudo dnf install gcc gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install llvm-devel clang clang-devel


  * FreeBSD 14.5, 15.1::

      sudo pkg install gcc m4 perl5 python3 bash gmake gawk git pkgconf cmake libunwind
      sudo pkg install llvm


  * OpenSuse Leap 16.0, 16.1::

      sudo zypper install gcc gcc-c++ m4 perl python3 python3-devel bash make gawk git pkg-config cmake libunwind-devel
      sudo zypper install findutils diffutils
      sudo zypper install llvm-devel clang-devel clang


  * Rocky Linux 8::

      sudo dnf upgrade
      sudo dnf install epel-release
      sudo dnf install gcc-toolset-10 gcc-toolset-10-gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install llvm-devel clang clang-devel
      source /opt/rh/gcc-toolset-10/enable


  * Rocky Linux 9, 10::

      sudo dnf upgrade
      sudo dnf install epel-release
      sudo dnf install gcc gcc-c++ m4 perl python3 python3-devel bash make gawk git cmake libunwind-devel
      sudo dnf install which diffutils
      sudo dnf install llvm-devel clang clang-devel


  * Ubuntu 22.04 "Jammy Jellyfish"::

      sudo apt-get update
      sudo apt-get install gcc g++ m4 perl python3 python3-dev bash make mawk git pkg-config cmake libunwind-dev
      sudo apt-get install llvm-15-dev llvm-15 llvm-15-tools clang-15 libclang-15-dev libclang-cpp15-dev libedit-dev


  * Ubuntu 24.04 "Noble Numbat", 26.04 "Resolute Raccoon", 26.10 "Stonking Stingray"::

      sudo apt-get update
      sudo apt-get install gcc g++ m4 perl python3 python3-dev bash make mawk git pkg-config cmake libunwind-dev
      sudo apt-get install llvm-dev llvm clang libclang-dev libclang-cpp-dev libedit-dev


