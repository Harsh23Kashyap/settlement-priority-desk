#!/bin/sh
set -eu
project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
make -C "$project_root/sources/upstream" -j2 test \
  CPPFLAGS="-I/opt/homebrew/opt/glpk/include -I/opt/homebrew/opt/catch2/include -I$project_root/sources/upstream/lib/hotstuff -include $project_root/tooling/fyaml_cpp_boundary.h" \
  LDFLAGS='-L/opt/homebrew/opt/glpk/lib'
