"""Explicit sequential orchestration using real Semantic Kernel invocation."""
import json
from semantic_kernel import Kernel
from semantic_kernel.functions import KernelArguments
from plugins.bell_plugin import BellInspectionPlugin


class BellTraceService:
    def __init__(self):
        self.kernel = Kernel()
        self.plugin = self.kernel.add_plugin(BellInspectionPlugin(), plugin_name='BellInspection')

    async def invoke(self, function_name: str, **kwargs) -> str:
        """Invoke one registered function and validate the returned JSON text."""
        try:
            result = await self.kernel.invoke(self.plugin[function_name], arguments=KernelArguments(**kwargs))
            if result is None or not isinstance(result.value, str):
                raise ValueError('Kernel returned no JSON text.')
            json.loads(result.value)
            return result.value
        except Exception as exc:
            raise RuntimeError(f'{function_name} failed: {exc}') from exc

    async def run_chain(self, csv_text: str, threshold_pct: float = 1.5) -> dict:
        cleaned = await self.invoke('clean_records', csv_text=csv_text)
        analysed = await self.invoke('analyse_deviation', cleaned_json=cleaned, threshold_pct=threshold_pct)
        report = await self.invoke('generate_report', analysed_json=analysed)
        return {'01_cleaned': json.loads(cleaned), '02_analysed': json.loads(analysed), '03_report': json.loads(report)}
