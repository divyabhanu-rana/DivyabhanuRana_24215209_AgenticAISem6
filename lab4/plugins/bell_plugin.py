"""Expose reusable native functions as Semantic Kernel plugin methods."""
from typing import Annotated
from semantic_kernel.functions import kernel_function
from plugins import analysis


class BellInspectionPlugin:
    @kernel_function(name='clean_records', description='Validate acoustic inspection CSV and return cleaned JSON.')
    def clean_records(self, csv_text: Annotated[str, 'CSV text with bell_id, target_hz and measured_hz']) -> str:
        return analysis.clean_records(csv_text)

    @kernel_function(name='analyse_deviation', description='Calculate signed percentage deviations and review flags.')
    def analyse_deviation(self, cleaned_json: Annotated[str, 'JSON returned by clean_records'],
                          threshold_pct: Annotated[float, 'Absolute deviation threshold in percent'] = 1.5) -> str:
        return analysis.analyse_deviation(cleaned_json, threshold_pct)

    @kernel_function(name='generate_report', description='Summarise analysed bell records into a JSON report.')
    def generate_report(self, analysed_json: Annotated[str, 'JSON returned by analyse_deviation']) -> str:
        return analysis.generate_report(analysed_json)
