/*
 * Copyright 2020-2026 Hewlett Packard Enterprise Development LP
 * Copyright 2004-2019 Cray Inc.
 * Other additional copyright holders may be indicated within.
 *
 * The entirety of this work is licensed under the Apache License,
 * Version 2.0 (the "License"); you may not use this file except
 * in compliance with the License.
 *
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

#ifndef _stdchpl_H_
#define _stdchpl_H_

#include "chplrt.h"

#ifdef CHPL_RT_IS_BUILDING_RUNTIME
  #error "This header should not be included within runtime code!"
#endif

#include <errno.h>
#include <math.h>
#include <float.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/time.h>

#include <chpl_md.h>

#include "arg.h"
#include "config.h"
#include "chplcast.h"
#include "chpl-atomics.h"
#include "chpl-bitops.h"
#include "chpl-comm.h"
#include "chpl-comm-diags.h"
#include "chpl-const-arg-check.h"
#include "chpldirent.h"
#include "chpl-dynamic-loading.h"
#include "chplexit.h"
#include "chpl-export-wrappers.h"
#include "chpl-external-array.h"
#include "chpl-file-utils.h"
#include "chpl-gpu.h"
#include "chpl-gpu-diags.h"
#include "chplglob.h"
#include "chplio.h"
#include "chplmath.h"
#include "chpl-init.h"
#include "chpl-linefile-support.h"
#include "chpl-mem.h"
#include "chpl-mem-array.h"
#include "chplmemtrack.h"
#include "chpl-prefetch.h"
#include "chpl-privatization.h"
#include "chpl-string.h"
#include "chplsys.h"
#include "chpl-tasks.h"
#include "chpltimers.h"
#include "chpl-topo.h"
#include "chpltypes.h"
#include "chpl-visual-debug.h"
#include "chpl-error.h"
#include "chpl-prginfo-program-only-decls.h"

// TODO: Transitional; remove once the compiler selects this dispatch.
#ifndef CHPL_GEN_COMM_TRANSITIONAL_INSTANTIATED
#define CHPL_GEN_COMM_TRANSITIONAL_INSTANTIATED
#define CHPL_COMM_FN_NAME(op) chpl_gen_comm_##op
#define CALL_COMM_FUNCTION(op, args)              \
  do {                                            \
    if (chpl_cache_enabled_for_runtime())         \
      chpl_cache_comm_##op args;                  \
    else                                          \
      chpl_comm_##op args;                        \
  } while (0)
#include "chpl-comm-compiler-macros-impl.h"
#include "chpl-comm-compiler-llvm-support.h"
#endif
#include "chpl-wide-ptr-fns.h"
#include "chpl-mem-consistency.h"

// GPU code generation needs C++ device headers - plain C library clients don't.
#if defined(HAS_GPU_LOCALE) && (defined(GPU_RUNTIME_CPU) || defined(__cplusplus))
#include "chpl-gpu-gen-includes.h"
#endif

#if defined(__linux__) || defined(__APPLE__) || defined(__CYGWIN__)
#include "os-module-support/posix.h"
#endif

#endif
