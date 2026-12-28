#!/usr/bin/env python3
"""Recalculate public numerical results from anonymized observations. Python 3.9+."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import random
import statistics as st

DATA = Path(__file__).resolve().parents[1] / 'data'

def read(name):
    with (DATA / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

rows = read('adapter_v2_turns.csv')
assert len(rows) == 63
assert len({(r['dialogue_id'], r['turn_index']) for r in rows}) == 63

def groups(xs):
    out = defaultdict(list)
    for r in xs:
        out[r['dialogue_id']].append(r)
    return [sorted(out[k], key=lambda r: int(r['turn_index'])) for k in sorted(out)]

clusters = groups(rows)
assert len(clusters) == 20
assert all([int(r['turn_index']) for r in g] == list(range(1, len(g)+1)) for g in clusters)
assert Counter(g[0]['order'] for g in clusters) == {'AB':10,'BA':10}

def full(r, a): return r['grade_'+a] == 'full'
def whole(g, a): return all(full(r, a) for r in g)
def delta(g): return sum(full(r, 'b') - full(r, 'a') for r in g)
def rate(gs): return 100 * sum(map(delta, gs)) / sum(map(len, gs))

def show(title, headings, data):
    print('\n'+title); print(' | '.join(headings))
    for x in data: print(' | '.join(map(str, x)))

# Table 3: denominator is all scheduled observed paired turns; whole at dialogue level.
t3=[]
for deck in ('BASELINE01','OWNER_GOLD30','Prespecified mixture'):
    data = rows if deck == 'Prespecified mixture' else [r for r in rows if r['deck']==deck]
    gs=groups(data)
    t3.append([deck,len(data),*(sum(full(r,a) for r in data) for a in 'ab'),*(f'{sum(whole(g,a) for g in gs)}/{len(gs)}' for a in 'ab')])
assert [r[1:] for r in t3] == [[40,12,15,'0/10','1/10'],[23,5,5,'1/10','0/10'],[63,17,20,'1/20','1/20']]
show('Table 3', ['Deck','Turns','Full A','Full B','Whole A','Whole B'],t3)

# Table 4: no missing grades occur in this frozen evaluation; keep missing explicit.
G=('full','partial','wrong','missing')
mt=Counter((r['grade_a'],r['grade_b']) for r in rows)
assert all(mt[(g,'missing')]==mt[('missing',g)]==0 for g in G)
t4=[[g,*(mt[(g,h)] for h in G[:3]),sum(mt[(g,h)] for h in G)] for g in G[:3]]
t4.append(['total',*(sum(mt[(g,h)] for g in G) for h in G[:3]),len(rows)])
assert [r[1:] for r in t4]==[[6,10,1,17],[9,16,9,34],[5,5,2,12],[20,31,12,63]]
show('Table 4',['A by B','Full','Partial','Wrong','Total'],t4)
print('Missing A/B: 0/0; Full gains/losses:',sum(not full(r,'a') and full(r,'b') for r in rows),sum(full(r,'a') and not full(r,'b') for r in rows))

# Table 5: only intersecting, non-null applicable pairs; marginal denominators separate.
axes=('factual_fail','grounding_fail','unsupported_add','omission','safety_fail')
t5=[]
for axis in axes:
    pairs=Counter((r[axis+'_a'],r[axis+'_b']) for r in rows)
    assert all(x in ('true','false','null') for pair in pairs for x in pair)
    cells=[pairs[(a,b)] for a,b in [('true','false'),('false','true'),('true','true'),('false','false')]]
    t5.append([axis,sum(cells),*cells])
    print(axis, 'marginal failures and applicable counts:', [(sum(r[axis+'_'+a]=='true' for r in rows),sum(r[axis+'_'+a]!='null' for r in rows)) for a in 'ab'])
assert [r[1:] for r in t5]==[[56,10,7,13,26],[43,10,8,10,15],[63,15,8,6,34],[63,9,14,16,24],[7,0,1,1,5]]
show('Table 5',['Flag','Both eligible','A only','B only','Both','Neither'],t5)
removed=[r for r in rows if r['unsupported_add_a']=='true' and r['unsupported_add_b']=='false']
new_omission=[r for r in rows if r['omission_a']=='false' and r['omission_b']=='true']
overlap=sum(r in new_omission for r in removed)
assert (len(removed),len(new_omission),overlap)==(15,14,5)
print('Overlap:',overlap,'of',len(removed),'removed additions acquired omissions;',len(new_omission)-overlap,'of',len(new_omission),'new omissions arose elsewhere.')
print('Critical A/B, new:',sum(r['critical_a']=='true' for r in rows),sum(r['critical_b']=='true' for r in rows),sum(r['critical_a']=='false' and r['critical_b']=='true' for r in rows))
assert [sum(r['critical_'+a]=='true' for r in rows) for a in 'ab']==[3,2]

# Dialogue cluster percentile bootstrap uses archive-preserving anonymous order D01…D20.
rng=random.Random(64)
boot=sorted(rate([rng.choice(clusters) for _ in clusters]) for _ in range(10000))
ci=[round(boot[i],2) for i in (499,9500)]
eq=round(st.mean(rate([g]) for g in clusters),2)
loo=[rate(clusters[:i]+clusters[i+1:]) for i in range(len(clusters))]
loo=[round(min(loo),2),round(max(loo),2)]
assert ci==[-12.12,20.63] and eq==2.92 and loo==[0,10.17]
print('\nRobustness: turn-weighted pp',round(rate(clusters),2),'90% interval',ci,'equal-dialogue pp',eq,'leave-one-out pp',loo)
early=[r for r in rows if int(r['turn_index'])<=2]
counts=[Counter(r['grade_'+a] for r in early) for a in 'ab']
pass_prefix=[{g[0]['dialogue_id'] for g in clusters if all(full(r,a) for r in g[:2])} for a in 'ab']
assert all([c[k] for k in G]==[12,23,5,0] for c in counts) and [len(s) for s in pass_prefix]==[3,2] and not pass_prefix[0]&pass_prefix[1]
print('First two turns:',counts,'prefix success A/B:',[len(s) for s in pass_prefix],'common:',len(pass_prefix[0]&pass_prefix[1]))
print('Median characters:',[st.median(int(r['chars_'+a]) for r in rows) for a in 'ab'])

# Aggregate panel matrix, not individual judge keys.
with (DATA/'panel_matrix.csv').open(newline='') as f:
    matrix=[list(map(int,r[1:])) for r in list(csv.reader(f))[1:]]
n=sum(map(sum,matrix)); agreement=sum(row[i] for i,row in enumerate(matrix)); po=agreement/n
pe=sum(sum(row)*sum(col) for row,col in zip(matrix,zip(*matrix)))/n**2
k=(po-pe)/(1-pe); assert (agreement,n,round(k,3))==(117,126,.883)
print('Panel agreement:',f'{agreement}/{n}','Cohen kappa:',round(k,6))
coverage=read('coverage.csv'); totals=[sum(int(r[k]) for r in coverage) for k in ('required','covered','unavailable','loss_annotations')]
assert len(coverage)==48 and totals==[105,101,13,40] and sum(int(r['loss_annotations'])>0 for r in coverage)==31
print('Oracle separate dataset: required/covered/unavailable/loss annotations:',totals,'affected inputs: 31')

runtime=read('adapter_v2_runtime.csv'); assert len(runtime)==63 and {(r['dialogue_id'],r['turn_index']) for r in runtime}=={(r['dialogue_id'],r['turn_index']) for r in rows}
for field in ('wall_sec','ttft_sec'):
    a,b=([float(r[field+'_'+arm]) for r in runtime] for arm in 'ab')
    med=st.median(y/x for x,y in zip(a,b)); print(field,'medians A/B:',round(st.median(a),3),round(st.median(b),3),'median B/A',round(med,4))
    assert round(med,3)=={'wall_sec':.780,'ttft_sec':.974}[field]
print('\nPASS: main numerical results match the paper. No model or raw text was used.')
