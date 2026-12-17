"""Accept the released decimal cycle scores and initialize exactly sizes 2..max."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'sources/upstream/synthetic_data_generator/synthetic_data_gen_options.cc'
b=p.read_bytes()
replacements=[(b'"experiment/cycle_size_dist/%u %%u"',b'"experiment/cycle_size_dist/%u %%lf"'),(b'uint32_t val;',b'double val;'),(b'if (val == 0)',b'if (!(val > 0))'),(b'create_acc_probabilities(individual_scores, distribution_size);',b'create_acc_probabilities(individual_scores, distribution_size - 1);')]
for old,new in replacements:
 if new in b:continue
 assert b.count(old)==1,old
 b=b.replace(old,new)
p.write_bytes(b)
