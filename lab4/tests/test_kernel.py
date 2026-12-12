"""Real framework tests; require semantic-kernel to be installed."""
import unittest
import json
from pathlib import Path
from main import manual_chain
from service_wrapper import BellTraceService

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = (ROOT / 'data/inspection.csv').read_text()


class KernelTests(unittest.IsolatedAsyncioTestCase):
    async def test_registered_functions(self):
        service = BellTraceService()
        for name in ('clean_records', 'analyse_deviation', 'generate_report'):
            self.assertIsNotNone(service.plugin[name])

    async def test_individual(self):
        service = BellTraceService()
        result = await service.invoke('clean_records', csv_text=SAMPLE)
        self.assertEqual(len(json.loads(result)['records']), 4)

    async def test_full_chain(self):
        self.assertEqual(await BellTraceService().run_chain(SAMPLE), manual_chain(SAMPLE, 1.5))

    async def test_alternate_threshold(self):
        sample = (ROOT / 'data/alternate.csv').read_text()
        self.assertEqual(await BellTraceService().run_chain(sample, 3), manual_chain(sample, 3))

    async def test_invalid_input(self):
        with self.assertRaises(RuntimeError):
            await BellTraceService().run_chain('')

    async def test_invalid_threshold(self):
        with self.assertRaises(RuntimeError):
            await BellTraceService().run_chain(SAMPLE, -1)
