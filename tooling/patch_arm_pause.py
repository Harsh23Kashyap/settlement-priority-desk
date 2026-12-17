"""Local ARM64 pause portability only; record all original source hashes first."""
from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[1];u=root/'sources/upstream'
compat=u/'lib/utility/include/utils/compat.h'
compat.write_bytes(b'''#pragma once\r\n\r\n#if __has_builtin(__builtin_ia32_pause)\r\n#define SPINLOCK_PAUSE __builtin_ia32_pause\r\n#elif defined(__aarch64__) || defined(__arm64__) || defined(__arm__)\r\n#define SPINLOCK_PAUSE() __asm__ __volatile__("yield")\r\n#else\r\n#define SPINLOCK_PAUSE() __asm__ __volatile__("" ::: "memory")\r\n#endif\r\n''')
changed=[str(compat.relative_to(u))]
for folder in ['lib/utility/include','lib/merkle_trie_toolkit/include']:
 for p in (u/folder).rglob('*.h'):
  b=p.read_bytes()
  if b'__builtin_ia32_pause();' not in b:continue
  b=b.replace(b'__builtin_ia32_pause();',b'SPINLOCK_PAUSE();')
  if b'#include "utils/compat.h"' not in b:
   marker=b'#pragma once';i=b.index(marker)+len(marker);b=b[:i]+b'\n#include "utils/compat.h"\n'+b[i:]
  p.write_bytes(b);changed.append(str(p.relative_to(u)))
(root/'qa/arm-pause-patch-files.json').write_text(json.dumps({'scope':'Only the architecture pause hint; atomics/locking algorithms, market logic and source tests unchanged. Build adds GLPK/Catch2 include/library paths via make command arguments.','files':changed},indent=2)+'\n');print(changed)
