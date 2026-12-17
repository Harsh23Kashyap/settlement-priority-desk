"""Spell member-template arguments and compile-time type access explicitly."""
from pathlib import Path
u=Path(__file__).resolve().parents[1]/'sources/upstream'
changes=[('lib/merkle_trie_toolkit/include/mtt/snapshot_trie/atomic_merkle_trie.h',b'root->template get_or_make_subnode_ref(',b'root->template get_or_make_subnode_ref<query_prefix_t>('),('lib/merkle_trie_toolkit/include/mtt/memcached_snapshot_trie/memcache_trie.h',b'root->template get_or_make_subnode_ref(',b'root->get_or_make_subnode_ref('),('lib/merkle_trie_toolkit/include/mtt/memcached_snapshot_trie/durable_interface.h',b'key.size_bytes() == KEY_LEN_BYTES',b'std::remove_cvref_t<decltype(key)>::size_bytes() == KEY_LEN_BYTES')]
for name,old,new in changes:
 p=u/name;b=p.read_bytes()
 if new in b:continue
 assert b.count(old)==1,name;p.write_bytes(b.replace(old,new))
print('Explicit template/type syntax applied; static key-length assertion retained.')
