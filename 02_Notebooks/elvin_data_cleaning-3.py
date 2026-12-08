import pandas as pd
import re

ops = pd.read_csv('SCAD_OPs_South_Africa.csv', low_memory=False)
events = pd.read_csv('scad_events_clean.csv', low_memory=False)
dd = pd.read_csv('SCAD_South_Africa_Data_Dictionary.csv', low_memory=False)

print("Data dictionary rows:")
for idx, r in dd.iterrows():
    print(f"{idx}: {r['Variable']} | {r['Meaning']} | {r['Use / interpretation']}")

actor_cols = ['actor1id', 'actor2id', 'actor3id']
target_cols = ['target1id', 'target2id']
coh_cols = ['actor1coherent', 'actor2coherent', 'actor3coherent', 'target1coherent', 'target2coherent']

def extract_dom(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    m = re.match(r'^560\.(\d{2})', s)
    return m.group(1) if m else None

def is_valid_org_code(val):
    if pd.isna(val):
        return False
    s = str(val).strip()
    return bool(re.match(r'^560\.\d+', s))

domains = sorted({
    extract_dom(v)
    for col in actor_cols + target_cols
    for v in ops[col].dropna()
    if extract_dom(v) is not None
})

agg_rows = []
for _, r in ops.iterrows():
    a_doms = [extract_dom(r[c]) for c in actor_cols]
    t_doms = [extract_dom(r[c]) for c in target_cols]
    a_valid = [is_valid_org_code(r[c]) for c in actor_cols]
    t_valid = [is_valid_org_code(r[c]) for c in target_cols]
    
    a_coh_vals = [r[c] for c in ['actor1coherent', 'actor2coherent', 'actor3coherent'] if pd.notna(r[c])]
    t_coh_vals = [r[c] for c in ['target1coherent', 'target2coherent'] if pd.notna(r[c])]
    all_coh_vals = a_coh_vals + t_coh_vals
    
    rec = {
        'eventid': int(r['eventid']),
        'ops_linked_records': 1,
        'ops_actor_org_count': int(sum(a_valid)),
        'ops_target_org_count': int(sum(t_valid)),
        'ops_total_org_count': int(sum(a_valid) + sum(t_valid)),
        'ops_actor_domain_mentions': int(sum(1 for x in a_doms if x is not None)),
        'ops_target_domain_mentions': int(sum(1 for x in t_doms if x is not None)),
        'ops_total_domain_mentions': int(sum(1 for x in (a_doms + t_doms) if x is not None)),
        'ops_unique_domain_count': int(len({x for x in (a_doms + t_doms) if x is not None})),
        'ops_actor_mean_coherence': float(pd.Series(a_coh_vals).mean()) if len(a_coh_vals) > 0 else float('nan'),
        'ops_target_mean_coherence': float(pd.Series(t_coh_vals).mean()) if len(t_coh_vals) > 0 else float('nan'),
        'ops_any_coherent': int(any(float(x) == 1.0 for x in all_coh_vals)) if len(all_coh_vals) > 0 else 0,
    }
    for d in domains:
        ac = sum(1 for x in a_doms if x == d)
        tc = sum(1 for x in t_doms if x == d)
        rec[f'ops_dom{d}_actor_cnt'] = int(ac)
        rec[f'ops_dom{d}_target_cnt'] = int(tc)
        rec[f'ops_dom{d}_any_cnt'] = int(ac + tc)
        rec[f'ops_dom{d}_actor'] = int(ac > 0)
        rec[f'ops_dom{d}_target'] = int(tc > 0)
        rec[f'ops_dom{d}_any'] = int((ac + tc) > 0)
    agg_rows.append(rec)

ops_agg_v2 = pd.DataFrame(agg_rows)

# Verify deduplicated clean events where sublocal == 1
events_sub1 = events[events['sublocal'] == 1].drop_duplicates(subset=['eventid']).copy()
print("events_sub1 shape:", events_sub1.shape)

joined_v2 = events_sub1.merge(ops_agg_v2, on='eventid', how='left')
joined_v2['has_ops_match'] = joined_v2['ops_linked_records'].notna().astype(int)

zero_fill_cols = [c for c in ops_agg_v2.columns if c not in ['eventid', 'ops_actor_mean_coherence', 'ops_target_mean_coherence']]
for c in zero_fill_cols:
    joined_v2[c] = joined_v2[c].fillna(0).astype(int)

joined_v2.to_csv('scad_events_with_ops-v2.csv', index=False)
print("Saved scad_events_with_ops-v2.csv shape:", joined_v2.shape)
print("Total rows:", len(joined_v2), "Matched:", joined_v2['has_ops_match'].sum(), "Unmatched:", (joined_v2['has_ops_match'] == 0).sum())
print("Domain 09 any count:", joined_v2['ops_dom09_any'].sum(), "actor:", joined_v2['ops_dom09_actor'].sum(), "target:", joined_v2['ops_dom09_target'].sum())
