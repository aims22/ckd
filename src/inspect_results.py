import json, os
p='results.json'
if not os.path.exists(p):
    print('results.json not found')
    raise SystemExit(1)
with open(p) as f:
    r=json.load(f)
best=r.get('best',{})
retrained=best.get('retrained',{})
print('Full features:', retrained.get('full_features'))
print('Reduced features:', retrained.get('reduced_features'))
print('\nFull feature count:', len(retrained.get('full_features',[])))
print('Reduced count:', retrained.get('reduced_feature_count'))
if 'feature_names' in r:
    print('\nFeature names mapping available:')
    print(r['feature_names'])
else:
    print('\nNo explicit feature mapping in results.json')
