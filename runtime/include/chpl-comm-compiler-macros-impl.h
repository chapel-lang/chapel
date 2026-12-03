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

//
// Shared implementation of the communication dispatch functions.
//
// This file is intended to be included multiple times, once per interface.
// Each includer must first define:
//
//   CHPL_COMM_FN_NAME(op)       - the name of the dispatch function for 'op'
//                                 (e.g. chpl_gen_comm_##op).
//   CALL_COMM_FUNCTION(op, args) - a statement that performs the remote
//                                  communication for 'op' with the
//                                  parenthesized argument list 'args',
//                                  choosing between chpl_cache_comm_##op
//                                  and chpl_comm_##op.
//
// Both macros are undefined at the end of this file.
//
// The compiler-generated interface (chpl_gen_comm_*) is configured by the
// compiler during code generation. The runtime interface
// (chpl_cached_comm_*) is configured by chpl-cached-comm-macros.h.
//

#ifndef LAUNCHER

#ifndef _chpl_comm_compiler_macros_impl_h_
#define _chpl_comm_compiler_macros_impl_h_

#include "chpl-comm.h"
#include "chpl-mem.h"
#include "chpl-error.h"
#include "chpl-wide-ptr-fns.h"

#include "chpl-prefetch.h"  // for chpl_prefetch
#include "chpl-cache.h"     // chpl_cache_enabled, chpl_cache_comm_get etc
#include "chpl-gpu.h"       // for comm between device and host

#ifdef __cplusplus
extern "C" {
#endif

//
// Multi-locale macros used for compiler code generation
//
// Note: Macros starting with CHPL_COMM involve some kind of communication
//

#define CHPL_COMM_UNKNOWN_ID -1

// There is no ordinary remote prefetch, so prefetching remote data is a no-op
// when the cache is not selected.
static inline
void chpl_comm_prefetch(c_nodeid_t node, void* raddr, size_t size,
                        int32_t commID, int32_t ln, int32_t fn)
{ }

// Returns true if the given node ID matches the ID of the currently node,
// false otherwise.
static inline
chpl_bool chpl_is_node_local(c_nodeid_t node)
{ return node == chpl_nodeID; }

#ifdef HAS_GPU_LOCALE
static inline
chpl_bool chpl_is_local(chpl_localeID_t loc)
{
  return loc.node == chpl_nodeID &&
         loc.subloc == chpl_task_getRequestedSubloc();
}
#else
static inline
chpl_bool chpl_is_local(chpl_localeID_t loc)
{
  return loc.node == chpl_nodeID;
}

#endif

// Assert that the given node ID matches that of the currently-running image
// If not, format the given error message with the given filename and line number
// and then halt the current task.  (The exact behavior is dictated by
// chpl_rt_error()).
static inline
void chpl_check_local(c_nodeid_t node, int32_t ln, int32_t file, const char* error)
{
  if (! chpl_is_node_local(node))
    chpl_rt_error(error, ln, file);
}

static inline
void chpl_check_nil(const void* ptr, int32_t lineno, int32_t filename)
{
  if (ptr == nil)
    chpl_rt_error("attempt to dereference nil", lineno, filename);
}

#ifdef __cplusplus
}
#endif

#endif // _chpl_comm_compiler_macros_impl_h_

#if !defined(CHPL_COMM_FN_NAME) || !defined(CALL_COMM_FUNCTION)
#error "CHPL_COMM_FN_NAME and CALL_COMM_FUNCTION must be defined before " \
       "including chpl-comm-compiler-macros-impl.h"
#endif

// Without cache support, always use ordinary communication.
#ifndef HAS_CHPL_CACHE_FNS
#undef CALL_COMM_FUNCTION
#define CALL_COMM_FUNCTION(op, args) chpl_comm_##op args
#endif

// Don't warn about chpl_comm_get e.g. in this file.
#include "chpl-comm-no-warning-macros.h"

#ifdef __cplusplus
extern "C" {
#endif

static ___always_inline
void CHPL_COMM_FN_NAME(get)(void *addr, c_nodeid_t node, void* raddr,
                            size_t size, int32_t commID, int32_t ln, int32_t fn)
{
  if (size == 0) return;
  if (chpl_nodeID == node) {
    memmove(addr, raddr, size);
  } else {
    CALL_COMM_FUNCTION(get, (addr, node, raddr, size, commID, ln, fn));
  }
}
#ifdef HAS_GPU_LOCALE
static inline
void CHPL_COMM_FN_NAME(get_from_subloc)(void *addr, c_nodeid_t src_node,
                                        c_sublocid_t src_subloc, void* raddr,
                                        size_t size, int32_t commID,
                                        int32_t ln, int32_t fn)
{
  c_sublocid_t dst_subloc = chpl_task_getRequestedSubloc();

  if (chpl_nodeID == src_node) {
    chpl_gpu_memcpy(dst_subloc, addr, src_subloc, raddr, size, commID, ln, fn);
  } else if (dst_subloc >= 0 || src_subloc >= 0) {
    chpl_gpu_comm_get(dst_subloc, addr, src_node, src_subloc, raddr, size,
                      commID, ln, fn);
  } else {
    CALL_COMM_FUNCTION(get, (addr, src_node, raddr, size, commID, ln, fn));
  }
}
#endif // HAS_GPU_LOCALE

static inline
void CHPL_COMM_FN_NAME(prefetch)(c_nodeid_t node, void* raddr, size_t size,
                                 int32_t commID, int32_t ln, int32_t fn)
{
  const size_t MAX_BYTES_LOCAL_PREFETCH = 1024;
  size_t offset;

  if (chpl_nodeID == node) {
    // Prefetch only the first part since we don't want to blow
    // out a cache...
    for( offset = 0;
         offset < size && offset < MAX_BYTES_LOCAL_PREFETCH;
         offset += 64 ) {
      chpl_prefetch((unsigned char*)raddr + offset);
    }
  } else {
    // Can't do anything if we don't have a remote data cache
    // and the data is remote.
    CALL_COMM_FUNCTION(prefetch, (node, raddr, size, commID, ln, fn));
  }
}


static ___always_inline
void CHPL_COMM_FN_NAME(put)(void* addr, c_nodeid_t node, void* raddr,
                            size_t size, int32_t commID, int32_t ln, int32_t fn)
{
  if (size == 0) return;
  if (chpl_nodeID == node) {
    memmove(raddr, addr, size);
  } else {
    CALL_COMM_FUNCTION(put, (addr, node, raddr, size, commID, ln, fn));
  }
}
#ifdef HAS_GPU_LOCALE
static inline
void CHPL_COMM_FN_NAME(put_to_subloc)(void* addr,
                                      c_nodeid_t dst_node,
                                      c_sublocid_t dst_subloc,
                                      void* raddr, size_t size, int32_t commID,
                                      int32_t ln, int32_t fn)
{

  c_sublocid_t src_subloc = chpl_task_getRequestedSubloc();

  if (chpl_nodeID == dst_node) {
    chpl_gpu_memcpy(dst_subloc, raddr, src_subloc, addr, size, commID, ln, fn);
  } else if (dst_subloc >= 0 || src_subloc >= 0) {
    chpl_gpu_comm_put(dst_node, dst_subloc, raddr, src_subloc, addr, size,
                      commID, ln, fn);
  } else {
    CALL_COMM_FUNCTION(put, (addr, dst_node, raddr, size, commID, ln, fn));
  }
}
#endif // HAS_GPU_LOCALE

static inline
void CHPL_COMM_FN_NAME(get_strd)(void *addr, void *dststr, c_nodeid_t node,
                                 c_sublocid_t src_subloc, void *raddr,
                                 void *srcstr, void *count, int32_t strlevels,
                                 size_t elemSize, int32_t commID,
                                 int32_t ln, int32_t fn)
{
#ifdef HAS_GPU_LOCALE
  c_sublocid_t dst_subloc = chpl_task_getRequestedSubloc();

  if (dst_subloc >= 0 || src_subloc >= 0) {
    chpl_gpu_comm_get_strd(dst_subloc, addr, (size_t*)dststr,
                           node, src_subloc, raddr, (size_t*)srcstr,
                           (size_t*)count, strlevels, elemSize,
                           commID, ln, fn);
  } else
#endif // HAS_GPU_LOCALE
  {
    CALL_COMM_FUNCTION(get_strd, (addr, (size_t*)dststr, node, raddr,
                                  (size_t*)srcstr, (size_t*)count,
                                  strlevels, elemSize, commID, ln, fn));
  }
}

static inline
void CHPL_COMM_FN_NAME(put_strd)(void *addr, void *dststr, c_nodeid_t node,
                                 c_sublocid_t dst_subloc, void *raddr,
                                 void *srcstr, void *count, int32_t strlevels,
                                 size_t elemSize, int32_t commID,
                                 int32_t ln, int32_t fn)
{
#ifdef HAS_GPU_LOCALE
  c_sublocid_t src_subloc = chpl_task_getRequestedSubloc();

  if (dst_subloc >= 0 || src_subloc >= 0) {
    chpl_gpu_comm_put_strd(src_subloc, addr, (size_t*)dststr,
                           node, dst_subloc, raddr, (size_t*)srcstr,
                           (size_t*)count, strlevels, elemSize,
                           commID, ln, fn);
  } else
#endif // HAS_GPU_LOCALE
  {
    CALL_COMM_FUNCTION(put_strd, (addr, (size_t*)dststr, node, raddr,
                                  (size_t*)srcstr, (size_t*)count,
                                  strlevels, elemSize, commID, ln, fn));
  }
}


static inline
void CHPL_COMM_FN_NAME(get_unordered)(void *addr, c_nodeid_t node,
                                      void* raddr, size_t size, int32_t commID,
                                      int32_t ln, int32_t fn)
{
  CALL_COMM_FUNCTION(get_unordered, (addr, node, raddr, size, commID, ln, fn));
}

static inline
void CHPL_COMM_FN_NAME(put_unordered)(void* addr, c_nodeid_t node,
                                      void* raddr, size_t size, int32_t commID,
                                      int32_t ln, int32_t fn)
{
  CALL_COMM_FUNCTION(put_unordered, (addr, node, raddr, size, commID, ln, fn));
}

static inline
void CHPL_COMM_FN_NAME(getput_unordered)(c_nodeid_t dstnode, void* dstaddr,
                                         c_nodeid_t srcnode, void* srcaddr,
                                         size_t size, int32_t commID,
                                         int32_t ln, int32_t fn)
{
  CALL_COMM_FUNCTION(getput_unordered, (dstnode, dstaddr, srcnode, srcaddr,
                                         size, commID, ln, fn));
}

static inline
void CHPL_COMM_FN_NAME(getput_unordered_task_fence)(void)
{
  CALL_COMM_FUNCTION(getput_unordered_task_fence, ());
}

#ifdef __cplusplus
}
#endif

#endif // LAUNCHER

#undef CHPL_COMM_FN_NAME
#undef CALL_COMM_FUNCTION

// Turn warnings for chpl_comm_get back on
#include "chpl-comm-warning-macros.h"
