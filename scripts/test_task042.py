"""Small Windows ReplaceFileW tests. Every input is synthesized under the workspace."""
import contextlib,io,tempfile,unittest,json,shutil
from pathlib import Path
from unittest.mock import patch
import task041_install as d
import task042_evidence as qa

class Recovery(unittest.TestCase):
    def setUp(self):
        stack=contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.errors=stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.root=Path(stack.enter_context(tempfile.TemporaryDirectory(dir=d.root/'artifacts')))
        def files(name,values):
            p=self.root/name
            p.mkdir()
            for i,data in enumerate(values):(p/str(i)).write_bytes(data*32)
            return p
        self.van=files('van',[b'a']*5)
        self.old=files('previous',[b'b']*5)
        self.new=files('candidate',[b'c']*3+[b'b']*2)
        self.live=files('fixture',[b'b']*5)
        self.logs=files('logs',[])
        def hashes(p):return {q.name:d.t.w.digest(q) for q in sorted(p.iterdir())}
        self.hashes=hashes
        self.original=hashes(self.van)
        self.candidate=hashes(self.new)
        guard=self.root/'guard'
        guard.write_bytes(b'companion')
        def bind(module,**kw):
            for k,v in kw.items():stack.enter_context(patch.object(module,k,v,create=True))
        bind(d,logs=self.logs,original=self.original,old=hashes(self.old),new=self.candidate,
             pkg=self.new,oldpkg=self.old,backup=self.van)
        bind(d.t,game=self.live,companion=guard,closed=lambda:None,original=self.original,
             logs=self.logs,pkg=self.new,backup=self.van,candidate=self.candidate)
        bind(d.t.prev,companions=[d.t.w.digest(guard)])
        bind(d.t.w,**{k:getattr(d.t.w,k) for k in ('TARGET','ASSETS','COMPANION','GAME','SIZE','closed','REP')})

    def test_normal(self):
        d.transition(self.live)
        self.assertEqual(self.hashes(self.live),self.candidate)
        events=[qa.read(p) for p in self.logs.glob('deploy41-*.json')]
        self.assertEqual([v['status'] for v in events],['VERIFIED']*3)
        d.restore(self.live)
        self.assertEqual(self.hashes(self.live),self.original)

    def test_log_loss(self):
        with patch.object(Path,'write_text',side_effect=OSError(28,'disk full')),patch.object(d,'save',side_effect=OSError(28,'disk full')):
            d.transition(self.live)
            self.assertEqual(self.hashes(self.live),self.candidate)
            d.restore(self.live)
            self.assertEqual(self.hashes(self.live),self.original)
        self.assertEqual(self.errors.getvalue().count('VERIFIED log failed'),8)
        self.assertIn('original log failed',self.errors.getvalue())

    def test_copy_failure_with_persistent_log_loss(self):
        cause=OSError(5,'injected copy failure')
        copy=shutil.copyfileobj
        def fault(src,dst,*args):
            if Path(src.name)==self.new/'1':raise cause
            return copy(src,dst,*args)
        with patch.object(Path,'write_text',side_effect=OSError(28,'disk full')),patch.object(d,'save',side_effect=OSError(28,'disk full')),patch.object(shutil,'copyfileobj',fault):
            with self.assertRaises(OSError) as error:d.transition(self.live)
        self.assertIs(error.exception,cause)
        self.assertIn('ERROR log failed',self.errors.getvalue())
        self.assertEqual(self.errors.getvalue().count('restore29'),5)
        self.assertEqual(self.hashes(self.live),self.original)

    def test_failed_restore_is_not_success(self):
        with patch.object(shutil,'copyfileobj',side_effect=OSError('restore failed')),patch.object(Path,'write_text',side_effect=OSError('log failed')):
            with self.assertRaisesRegex(OSError,'restore failed'):d.restore(self.live)
        self.assertFalse(list(self.logs.glob('original-*.json')))
        self.assertNotEqual(self.hashes(self.live),self.original)

    def test_bad_integrity_and_log_failure(self):
        copy=shutil.copyfileobj
        def corrupt(src,dst,*args):
            if Path(src.name)==self.new/'1':dst.write(b'invalid')
            else:copy(src,dst,*args)
        with patch.object(Path,'write_text',side_effect=OSError('log failed')),patch.object(shutil,'copyfileobj',corrupt):
            with self.assertRaisesRegex(RuntimeError,'Temporary copy failed verification'):d.transition(self.live)
        self.assertEqual(self.hashes(self.live),self.original)

    def test_post_replace_mismatch(self):
        # Simulate a bad read after the real fixture replacement, not before it.
        digest=d.t.w.digest
        target=self.live/'0'
        def once(path):
            h=digest(path)
            if path==target and h==self.candidate['0'] and not mismatches:
                mismatches.append(path)
                return 'unexpected'
            return h
        mismatches=[]
        with patch.object(d.t.w,'digest',once),patch.object(Path,'write_text',side_effect=OSError('log failed')):
            with self.assertRaisesRegex(RuntimeError,'Post-replacement verification failed'):d.transition(self.live)
        self.assertEqual(mismatches,[target])
        self.assertEqual(self.hashes(self.live),self.original)

    def test_retry(self):
        copy=shutil.copyfile
        for stop in (2,8):
            count=0
            def fault(src,dst):
                nonlocal count
                count+=1
                if count==stop:
                    dst.write_bytes(b'partial')
                    raise InterruptedError('injected')
                return copy(src,dst)
            with patch.object(shutil,'copyfile',fault):
                with self.assertRaisesRegex(InterruptedError,'injected'):d.rehearse()
            prior={p:p.read_bytes() for p in self.logs.glob('rehearsal-*/*')}
            self.assertIn(b'partial',prior.values())
            self.assertIn(b'b'*32,prior.values())
            trial=self.logs/d.rehearse()
            self.assertEqual(self.hashes(trial),self.original)
            self.assertTrue(all(p.read_bytes()==v for p,v in prior.items()))

    def test_unknown(self):
        (self.live/'2').write_bytes(b'unknown')
        before=self.hashes(self.live)
        with self.assertRaisesRegex(RuntimeError,'Unknown'):d.restore(self.live)
        with self.assertRaisesRegex(RuntimeError,'Expected'):d.transition(self.live)
        self.assertEqual(self.hashes(self.live),before)
        (self.old/'0').write_bytes(b'unknown')
        with self.assertRaisesRegex(RuntimeError,'Expected'):d.rehearse()

    def test_evidence(self):
        folder=self.root/'task040'
        folder.mkdir()
        run=self.root/'40-review'
        run.mkdir()
        build=folder/'build.json'
        build.write_text('{}')
        args=(folder,self.candidate,self.original,'review',self.root)
        def publish(binding):
            (run/'bound.json').write_text(json.dumps({'binding':binding}))
        b=dict(task=40,kind='review',candidate=self.candidate,before=self.original,build=qa.sha(build),images={})
        publish(b)
        qa.evidence(*args)
        for bad in ({},dict(b,candidate=self.original),dict(b,kind='combat'),dict(b,before=self.candidate)):
            publish(bad)
            with self.assertRaises(ValueError):qa.evidence(*args)
        publish(b)
        build.write_text('{"changed":true}')
        with self.assertRaises(ValueError):qa.evidence(*args)

    def test_rollback_binding(self):
        self.assertIn((39,'audit'),qa.JOBS)
        folder=self.root/'task039'
        work=self.root/'39-audit'
        folder.mkdir()
        work.mkdir()
        files={}
        for n in ('sharedassets2.assets','sharedassets2.assets.resS'):
            delta=folder/(n+'.undo')
            delta.write_bytes(n.encode())
            files[n]={'undo':qa.sha(delta)}
        build=folder/'build.json'
        build.write_text(json.dumps(dict(files=files)))
        record=work/'bound.json'
        args=(folder,self.candidate,self.original,'audit',self.root)
        binding=dict(task=39,kind='audit',candidate=self.candidate,before=self.original,
                     build=qa.sha(build),images={})
        valid=dict(binding=binding,restored=self.original)
        record.write_text(json.dumps(valid))
        self.assertEqual(qa.evidence(*args),valid)
        for key in ('candidate','before','build','kind','task'):
            missing={k:v for k,v in binding.items() if k!=key}
            record.write_text(json.dumps(dict(valid,binding=missing)))
            with self.assertRaisesRegex(ValueError,'missing or stale'):qa.evidence(*args)
        record.write_text(json.dumps(dict(restored=self.original)))
        with self.assertRaises(ValueError):qa.evidence(*args)
        record.write_text(json.dumps(dict(valid,restored=self.candidate)))
        with self.assertRaisesRegex(ValueError,'parent mismatch'):qa.evidence(*args)
        record.write_text(json.dumps(valid))
        changed=dict(self.candidate,extra='different')
        with self.assertRaisesRegex(ValueError,'stale candidate'):
            qa.evidence(folder,changed,self.original,'audit',self.root)
        with self.assertRaisesRegex(ValueError,'stale before'):
            qa.evidence(folder,self.candidate,changed,'audit',self.root)
        delta.write_bytes(b'bad delta')
        with self.assertRaisesRegex(ValueError,'rollback delta'):qa.evidence(*args)
        build.write_text('{}')
        with self.assertRaisesRegex(ValueError,'stale build'):qa.evidence(*args)

    def test_diagnostic_import(self):
        import importlib,sys
        script=Path(__file__).with_name('task028_mesh_diagnostic.py')
        self.assertFalse(script.with_name('task028_test.py').exists())
        self.assertFalse(script.match('test_*.py') or script.match('*_test.py'))
        with patch('runpy.run_path') as run,patch.object(sys,'argv',[str(script)]):
            diagnostic=importlib.reload(importlib.import_module(script.stem))
            with self.assertRaises(SystemExit) as stop:diagnostic.main()
            self.assertEqual(stop.exception.code,2)
            run.assert_not_called()
            sys.argv.append('--rebuild')
            run.return_value={'pl':[]}
            diagnostic.main()
            run.assert_called_once_with(str(script.resolve().with_name('task028.py')))

    def test_changed_candidate_and_build(self):
        folder=self.root/'task040'
        folder.mkdir()
        shutil.copytree(self.new,folder/'package')
        shutil.copytree(self.old,self.root/'task039/package')
        build=folder/'build.json'
        files={n:dict(candidate=h,before=self.hashes(self.old)[n]) for n,h in self.candidate.items()}
        build.write_text(json.dumps(dict(files=files)))
        identity=qa.inputs(folder)
        evidence=dict(binding=dict(task=40,kind='combat',**identity))
        (folder/'package/0').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'Package mismatch'):qa.inputs(folder)
        files['0']['candidate']=qa.sha(folder/'package/0')
        build.write_text(json.dumps(dict(files=files)))
        current=qa.inputs(folder)
        with self.assertRaisesRegex(ValueError,'stale build'):
            qa.validate(evidence,40,'combat',current['build'],current['candidate'],current['before'])

if __name__=='__main__':unittest.main(verbosity=2)
