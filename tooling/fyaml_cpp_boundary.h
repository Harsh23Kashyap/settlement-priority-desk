#pragma once
// Load C++ atomic declarations before libfyaml's C compatibility macros.
// The linked library and its compiled atomic operations are unchanged.
#include <atomic>
#include <memory>
#include <functional>
#include <compare>
#include <libfyaml.h>
// SPEEDEX uses the YAML document API, not these C atomic helper macros.
// Keep the dependency's generic macro names out of later C++ headers.
#undef atomic_load
#undef atomic_store
#undef atomic_exchange
#undef atomic_compare_exchange_strong
#undef atomic_compare_exchange_weak
#undef atomic_fetch_add
#undef atomic_fetch_sub
#undef atomic_fetch_or
#undef atomic_fetch_xor
#undef atomic_fetch_and
#undef atomic_flag_clear
#undef atomic_flag_set
#undef atomic_flag_test_and_set
#ifdef _Atomic
#undef _Atomic
#endif
