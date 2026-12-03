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

#ifndef _CHPL_GEN_INCLUDES_H_
#define _CHPL_GEN_INCLUDES_H_

// chpl-gen-includes.h
//
// Inline functions used in code generation.
//
// TODO: Check if any of these are redundant with functions in chpl-wide-ptr-fns.h.
//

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
#include "chpl-locale-model.h"
#include "chpl-prginfo.h"
#include "chpl-tasks.h"
#include "chpltypes.h"

#ifdef __cplusplus
extern "C" {
#endif

//
// Call a function in the compiler-produced function table, passing it
// one argument.
//
static inline
void chpl_rt_ftable_call(chpl_rt_prginfo* prg, chpl_fn_int_t fid,
                         void* bundle) {
  CHPL_RT_PRGINFO_DECLARE(prg, chpl_ftable);
  const chpl_fn_p on_fn = chpl_ftable[fid];
  on_fn(bundle);
}

// used for converting between the Chapel idea of a locale ID: chpl_localeID_t
// and the runtime idea of a locale ID: c_localeid_t.
static inline
c_localeid_t id_pub2rt(chpl_localeID_t s) {
  return
    ((c_localeid_t) chpl_rt_nodeFromLocaleID(s) << 32) |
    ((c_localeid_t) chpl_rt_sublocFromLocaleID(s) & 0xffffffff);
}

static inline
chpl_localeID_t id_rt2pub(c_localeid_t i) {
  return chpl_rt_buildLocaleID(i >> 32, i & 0xffffffff);
}
extern void chpl_getLocaleID (chpl_localeID_t* localeID, int32_t _ln, int32_t _fn);
static inline
chpl_localeID_t chpl_gen_getLocaleID(void) {
  chpl_localeID_t localeID;
  chpl_getLocaleID(&localeID, 0, 0);
  return localeID;
}

#ifdef __cplusplus
}
#endif

#endif
