"""Reuse the successful upstream test link; replace only its Catch main/test objects."""
from pathlib import Path
import shlex, subprocess, sys
root=Path(__file__).resolve().parents[1]
u=root/'sources/upstream'
name=sys.argv[1] if len(sys.argv)>1 else 'export_native'
assert name in ('export_native','check_cycle_distribution')
log_path=root/'qa/upstream-make-test-tenth.log'
log=(log_path if log_path.exists() else root/'reproduction/native-test-link.txt').read_text()
link=next(line for line in log.splitlines() if line.startswith('g++ ') and ' -o test ' in line)
args=shlex.split(link)
objects=[v for v in args if v.endswith('.o') and '/tests/' not in v and v not in ('main/test.o','synthetic_data_generator/synthetic_data_gen.o')]
flags=['-std=gnu++2a','-fwrapv','-march=native','-O3','-flto=auto','-pthread']
includes=['.','lib/xdrpp','lib/merkle_trie_toolkit/include','lib/hotstuff/include','lib/utility/include','lib/hotstuff','/opt/homebrew/include','/opt/homebrew/opt/glpk/include']
compile=['g++',*flags,*[f'-I{p}' for p in includes],'-include',str(root/'tooling/fyaml_cpp_boundary.h'),'-c',str(root/f'research/{name}.cc'),'-o',str(root/f'qa/{name}.o')]
subprocess.run(compile,cwd=u,check=True)
# Keep the pinned library and system library arguments from the successful link.
start=args.index(next(v for v in args if v.endswith('libxdrpp.a')))
libraries=[v for v in args[start:] if v!='-lCatch2']
subprocess.run(['g++',*flags,'-L/opt/homebrew/opt/glpk/lib','-o',str(root/f'qa/{name}'),str(root/f'qa/{name}.o'),*objects,*libraries],cwd=u,check=True)
