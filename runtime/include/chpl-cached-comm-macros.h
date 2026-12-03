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

#ifndef _chpl_cached_comm_macros_h_
#define _chpl_cached_comm_macros_h_

//
// Communication functions for use by the runtime (chpl_cached_comm_*).
//
// These have the same signatures and behavior as the compiler-generated
// chpl_gen_comm_* functions, but decide whether to use the remote cache at
// execution time, based on whether the program was compiled with
// --cache-remote and whether the cache can be used safely.
//

#define CHPL_COMM_FN_NAME(op) chpl_cached_comm_##op

#define CALL_COMM_FUNCTION(op, args)              \
  do {                                            \
    if (chpl_cache_enabled_for_runtime())         \
      chpl_cache_comm_##op args;                  \
    else                                          \
      chpl_comm_##op args;                        \
  } while (0)

// Undefines CHPL_COMM_FN_NAME and CALL_COMM_FUNCTION.
#include "chpl-comm-compiler-macros-impl.h"

#endif
