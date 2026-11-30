import json
import unittest
from host import contract


class CohortTest(unittest.TestCase):
    def setUp(self):
        self.c, self.sender, self.responses, self.scope = contract(
            'contracts/cohort_sieve.py', 'CohortSieve', 'owner'
        )
        self.rows = [['n','a','web',2],['n','a','desk',3],['s','a','web',5]]

    def test_maximum_resolution_and_infeasibility(self):
        result = self.scope['plan'](self.rows, {'minimum': 5, 'keep': ['region']})
        self.assertEqual(result['dimensions'], ['region','band'])
        self.assertEqual(result['groups'], [[['n','a'],5],[['s','a'],5]])
        impossible = self.scope['plan'](self.rows, {'minimum': 6, 'keep': ['region']})
        self.assertEqual(impossible['state'], 'WITHHELD')

    def test_consensus_and_namespace(self):
        args = ('demo', json.dumps(self.rows), 'Minimum five, retain region.')
        self.responses.extend([{'minimum': 5, 'keep': ['region']}, {'minimum': 6, 'keep': ['region']}])
        with self.assertRaisesRegex(ValueError, 'VALIDATORS_DISAGREE'):
            self.c.plan_report(*args)
        self.assertEqual(self.c.get_report('owner/demo'), '')
        self.responses.extend([{'minimum': 5, 'keep': ['region']}] * 2)
        self.c.plan_report(*args)
        prior = self.c.get_report('owner/demo')
        with self.assertRaisesRegex(ValueError, 'REPORT_ALREADY_PLANNED'):
            self.c.plan_report(*args)
        self.sender.sender_address = 'neighbor'
        self.responses.extend([{'minimum': 5, 'keep': ['region']}] * 2)
        self.c.plan_report(*args)
        self.assertEqual(self.c.get_report('owner/demo'), prior)
        self.assertTrue(self.c.get_report('neighbor/demo'))
