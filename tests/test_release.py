import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from main import audit, ROOT, DEFAULT
sys.path.insert(0, str(ROOT/'vendor/hgp'))
from store import ProcedureRule
from state_trajectory import StateTrajectoryGraph


class ReleaseTests(unittest.TestCase):
    def test_published_metrics(self):
        self.assertEqual(audit(), ([5, 7, 10], 7, [978, 1415]))

    def test_changed_output_is_detected(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(DEFAULT, d, dirs_exist_ok=True)
            p = Path(d)/'02_前五.txt'
            p.write_text(p.read_text(encoding='utf8').split('Qwen：')[0]+'Qwen：1', encoding='utf8')
            with self.assertRaises(ValueError):
                audit(Path(d))

    def test_procedure_order(self):
        rule = json.loads((ROOT/'results/procedure/02_规则.json').read_text(encoding='utf8'))
        tree = rule.pop('tree')
        self.assertEqual(ProcedureRule.from_dict(rule).tree, tree)

    def test_persistent_timeline(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'states.json'
            graph = StateTrajectoryGraph(path, event_id='tea')
            for hour, state in [('09','待购买'),('12','已购买未送达'),('14','已送达')]:
                graph.add_state(state, f'2026-12-21T{hour}:00:00', hour, {})
            saved = StateTrajectoryGraph(path, event_id='tea')
            self.assertEqual(saved.query_at_time('2026-12-21T13:00:00').state_name,'已购买未送达')
            self.assertEqual(saved.get_current_state().state_name,'已送达')
