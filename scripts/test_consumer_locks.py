import unittest,copy
import pathlib
import subprocess
import sys
from check_consumer_locks import validate, validate_triad
R='a'*40; C='b'*40
POLICY={'rune_commit':R,'rune_version':'0.0.1','rune_git_url':'https://example.invalid/rune','rune_components_git_url':'https://example.invalid/components','rune_components_git_commit':C,'rune_components_version':'0.1.0','rune_components_release_status':'released'}
LOCK={'package':[{'name':n,'version':v,'source':f'git+https://example.invalid/{repo}?rev={sha}#{sha}'} for n,v,repo,sha in [
    ('rune','0.0.1','rune',R),('rune-kit-core','0.0.1','rune',R),
    ('rune-components','0.1.0','components',C),('rune-component-contracts','0.1.0','components',C)]]}
class Gate(unittest.TestCase):
    def test_one_source(self): self.assertEqual(validate(LOCK,POLICY),validate(LOCK,POLICY))
    def test_wrong_pin(self):
        bad=copy.deepcopy(LOCK);bad['package'][0]['source']=bad['package'][0]['source'].replace(R,'c'*40)
        with self.assertRaises(ValueError): validate(bad,POLICY)
    def test_duplicate(self):
        bad=copy.deepcopy(LOCK);bad['package'].append(bad['package'][0])
        with self.assertRaises(ValueError): validate(bad,POLICY)
    def test_component_version(self):
        bad=copy.deepcopy(LOCK);bad['package'][2]['version']='0.2.0'
        with self.assertRaises(ValueError): validate(bad,POLICY)
    def test_wrong_repository(self):
        bad=copy.deepcopy(LOCK);bad['package'][0]['source']=bad['package'][0]['source'].replace('example.invalid','other.invalid')
        with self.assertRaises(ValueError): validate(bad,POLICY)
    def test_unreleased_gate(self):
        with self.assertRaises(ValueError): validate(LOCK,{**POLICY,'rune_components_release_status':'unreleased'})
        with self.assertRaises(ValueError): validate(LOCK,{**POLICY,'rune_components_git_commit':None})
class TriadGate(unittest.TestCase):
    def setUp(self):
        self.locks = {name:copy.deepcopy(LOCK) for name in ('Siftivra','RoamSend','PAP')}

    def test_all_three(self):
        validate_triad(self.locks, POLICY)

    def test_missing_pap(self):
        del self.locks['PAP']
        with self.assertRaisesRegex(ValueError,'exactly Siftivra, RoamSend and PAP'):
            validate_triad(self.locks,POLICY)

    def test_pap_old_component(self):
        self.locks['PAP']['package'][2]['source'] = self.locks['PAP']['package'][2]['source'].replace(C,'c'*40)
        with self.assertRaisesRegex(ValueError,'PAP.*immutable source mismatch'):
            validate_triad(self.locks,POLICY)

    def test_pap_no_contracts(self):
        self.locks['PAP']['package'].pop(3)
        with self.assertRaisesRegex(ValueError,'PAP.*rune-component-contracts'):
            validate_triad(self.locks,POLICY)

    def test_transitive_rune_different_pin(self):
        rev = 'c'*40
        self.locks['PAP']['package'].append({'name':'rune-el','version':'0.0.1','source':f'git+https://example.invalid/rune?rev={rev}#{rev}'})
        with self.assertRaisesRegex(ValueError,'PAP.*different Rune identity'):
            validate_triad(self.locks,POLICY)

    def test_feature_different_package_presence(self):
        self.locks['PAP']['package'].append({'name':'rune-el','version':'0.0.1','source':f'git+https://example.invalid/rune?rev={R}#{R}'})
        validate_triad(self.locks,POLICY)

    def test_duplicate_transitive_rune(self):
        item = {'name':'rune-el','version':'0.0.1','source':f'git+https://example.invalid/rune?rev={R}#{R}'}
        self.locks['PAP']['package'].extend([item,copy.deepcopy(item)])
        with self.assertRaisesRegex(ValueError,'PAP.*duplicate'):
            validate_triad(self.locks,POLICY)

    def test_unfrozen_rune(self):
        policy = {**POLICY,'rune_commit':R[:8]}
        with self.assertRaisesRegex(ValueError,'Rune commit is not frozen'):
            validate_triad(self.locks,policy)

    def test_unreleased_rejected(self):
        with self.assertRaisesRegex(ValueError,'component is not formally released'):
            validate_triad(self.locks,{**POLICY,'rune_components_release_status':'unreleased'})

    def test_prerelease_never_production(self):
        policy = {**POLICY,'rune_components_version':'0.1.0-rc.1'}
        for lock in self.locks.values():
            lock['package'][2]['version'] = lock['package'][3]['version'] = '0.1.0-rc.1'
        with self.assertRaisesRegex(ValueError,'not a stable formal version'):
            validate_triad(self.locks,policy)

class TriadCLI(unittest.TestCase):
    def run_cli(self, *arguments):
        script = pathlib.Path(__file__).with_name('check_consumer_locks.py')
        return subprocess.run([sys.executable,str(script),*arguments],capture_output=True,text=True)

    def test_pap_argument_required(self):
        result = self.run_cli('siftivra.lock','roamsend.lock')
        self.assertEqual(result.returncode,2)
        self.assertIn('pap',result.stderr)

    def test_distinct_lock_paths_required(self):
        result = self.run_cli('siftivra.lock','roamsend.lock','siftivra.lock')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('three distinct product lockfiles',result.stderr)

if __name__=='__main__': unittest.main()
