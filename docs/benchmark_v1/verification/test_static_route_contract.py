"""Test the existing generic static route only; never import the host package.

All served bodies are TEST_ONLY files in TSN scratch, never old host/S06 assets.
The host source read is server.py generic HTTP controller, not simulation code.
"""
import ast
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[3]
HOST=ROOT.parent.parent/'beijing_emit'
VER=ROOT/'docs/benchmark_v1/verification'


def static_get(web):
    source=(HOST/'server.py').read_text(encoding='utf-8')
    tree=ast.parse(source)
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Handler')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='do_GET')
    start=next(i for i,n in enumerate(method.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='path' for t in n.targets))
    # Only the final static-file branch; no preceding /api or scenario code.
    method.body=method.body[start:]
    assert not any(isinstance(n,(ast.Import,ast.ImportFrom)) for n in ast.walk(method))
    module=ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[]))
    ns={'WEB':web}
    exec(compile(module,'<existing generic static route>','exec'),ns)
    return ns['do_GET']


class Response:
    def __init__(self,path):
        self.path=path;self.status=None;self.headers={};self.wfile=io.BytesIO()
    def send_response(self,status): self.status=status
    def send_header(self,key,value): self.headers[key]=value
    def end_headers(self): pass
    def respond(self,status,payload):
        self.status=status;self.wfile.write(json.dumps(payload).encode('utf-8'))


class TestExistingStaticContract(unittest.TestCase):
    def setUp(self):
        scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=scratch)
        self.web=Path(self.temp.name)/'web';self.web.mkdir()
        (self.web/'index.html').write_text('TEST_ONLY index')
        (self.web/'story.html').write_text('TEST_ONLY story')
        module=self.web/'story/tsn-sim';module.mkdir(parents=True)
        for name in ['index.html','app.js','state.js','styles.css','frozen-data.js','snapshot-info.js']:
            (module/name).write_text('TEST_ONLY '+name)
        self.get=static_get(self.web)
    def tearDown(self): self.temp.cleanup()
    def request(self,path):
        response=Response(path);self.get(response);return response
    def test_generic_router_bytes_match_pre_integration_snapshot(self):
        before=json.loads((VER/'HOST_BOUNDARY_BEFORE.json').read_text(encoding='utf-8'))
        self.assertEqual(hashlib.sha256((HOST/'server.py').read_bytes()).hexdigest(),before['generic_routing_document_hashes']['server.py'])
    def test_existing_index_aliases_keep_fixture_dispatch(self):
        for route in ['/','/index.html','/lab']:
            r=self.request(route);self.assertEqual((r.status,r.wfile.getvalue()),(200,b'TEST_ONLY index'))
    def test_existing_story_aliases_keep_fixture_dispatch(self):
        for route in ['/story','/story.html']:
            r=self.request(route);self.assertEqual((r.status,r.wfile.getvalue()),(200,b'TEST_ONLY story'))
    def test_new_namespace_uses_already_existing_static_route(self):
        for name in ['index.html','app.js','state.js','styles.css','frozen-data.js','snapshot-info.js']:
            r=self.request('/story/tsn-sim/'+name)
            self.assertEqual(r.status,200,name)
            self.assertEqual(r.wfile.getvalue(),('TEST_ONLY '+name).encode(),name)
            self.assertEqual(r.headers['Cache-Control'],'no-store')
    def test_javascript_data_and_manifest_have_supported_mime(self):
        for name in ['frozen-data.js','snapshot-info.js']:
            self.assertEqual(self.request('/story/tsn-sim/'+name).headers['Content-Type'],'text/javascript; charset=utf-8')
    def test_query_string_uses_same_static_file(self):
        r=self.request('/story/tsn-sim/index.html?scenario=E2')
        self.assertEqual((r.status,r.wfile.getvalue()),(200,b'TEST_ONLY index.html'))
    def test_directory_is_not_an_existing_index_alias(self):
        self.assertEqual(self.request('/story/tsn-sim/').status,404)
    def test_no_new_root_alias_or_parent_escape(self):
        for route in ['/tsn-sim/index.html','/story/tsn-sim/../../../../secret.html']:
            self.assertEqual(self.request(route).status,404)


if __name__=='__main__': unittest.main()
