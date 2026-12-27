"""G5 lock-identity check for three actual consumer lockfiles and an approved release."""
import argparse,json,pathlib,tomllib,re
def validate(lock, policy):
    if policy.get('rune_components_release_status') != 'released':
        raise ValueError('component is not formally released')
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',policy.get('rune_components_version','')):
        raise ValueError('component is not a stable formal version')
    return validate_sources(lock, policy, policy.get('rune_components_git_commit'))
def validate_sources(lock, policy, component_commit):
    packages=lock.get('package',[])
    rune_commit=policy['rune_commit']
    if not rune_commit or not re.fullmatch(r'[0-9a-f]{40}',rune_commit):
        raise ValueError('Rune commit is not frozen')
    if not component_commit or not re.fullmatch(r'[0-9a-f]{40}',component_commit):
        raise ValueError('component commit is not frozen')
    def one(name, version=None, commit=None, url=None):
        found=[p for p in packages if p['name']==name]
        if len(found)!=1: raise ValueError(f'{name}: expected exactly one package, got {len(found)}')
        p=found[0]
        if version and p['version']!=version: raise ValueError(f'{name}: version mismatch')
        if p.get('source') != f'git+{url}?rev={commit}#{commit}':
            raise ValueError(f'{name}: immutable source mismatch')
        return p
    rune=one('rune',policy['rune_version'],rune_commit,policy['rune_git_url'])
    core=one('rune-kit-core',policy['rune_version'],rune_commit,policy['rune_git_url'])
    if rune['source']!=core['source']: raise ValueError('Rune and Kit Core sources differ')
    library=one('rune-components',policy['rune_components_version'],component_commit,policy['rune_components_git_url'])
    contracts=one('rune-component-contracts',policy['rune_components_version'],component_commit,policy['rune_components_git_url'])
    if library['source']!=contracts['source']: raise ValueError('component and contracts sources differ')
    # Shared Rune packages must not resolve independently through a different
    # URL, tag or revision. Feature sets may legitimately change which exist.
    seen = set()
    for package in packages:
        name = package['name']
        if name not in ('rune-components', 'rune-component-contracts') and (
            name == 'rune' or name.startswith('rune-')
        ):
            if name in seen or package.get('source') != rune['source']:
                raise ValueError(f'{name}: duplicate or different Rune identity')
            seen.add(name)
    return rune['source'],library['source']

def validate_triad(locks, policy):
    names = ('Siftivra', 'RoamSend', 'PAP')
    if set(locks) != set(names):
        raise ValueError('exactly Siftivra, RoamSend and PAP are required')
    sources = {}
    for name in names:
        try:
            sources[name] = validate(locks[name], policy)
        except (ValueError, KeyError, TypeError) as err:
            raise ValueError(f'{name}: {err}') from err
    if len(set(sources.values())) != 1:
        raise ValueError('the products resolve different sources')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('siftivra',type=pathlib.Path)
    p.add_argument('roamsend',type=pathlib.Path)
    p.add_argument('pap',type=pathlib.Path)
    p.add_argument('--policy',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1]/'compatibility-policy.json')
    a=p.parse_args()
    policy=json.loads(a.policy.read_text())
    paths = {'Siftivra': a.siftivra, 'RoamSend': a.roamsend, 'PAP': a.pap}
    if len({path.resolve() for path in paths.values()}) != len(paths):
        raise SystemExit('FAIL: provide three distinct product lockfiles')
    try:
        validate_triad({name:tomllib.loads(path.read_text()) for name,path in paths.items()},policy)
    except (ValueError, OSError) as err:
        raise SystemExit(f'FAIL: {err}') from err
    print('PASS: all three consumer locks resolve identical immutable Rune and component sources')
    print('Lock identity only; product and native acceptance are separate.')
if __name__=='__main__': main()
