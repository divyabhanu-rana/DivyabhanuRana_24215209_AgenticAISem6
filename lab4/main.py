"""Run individual steps, the complete chain or a manual/automated comparison."""
import argparse
import asyncio
import json
from pathlib import Path
from plugins import analysis

ROOT = Path(__file__).resolve().parent


def manual_chain(csv_text, threshold):
    cleaned = analysis.clean_records(csv_text)
    analysed = analysis.analyse_deviation(cleaned, threshold)
    report = analysis.generate_report(analysed)
    return {'01_cleaned': json.loads(cleaned), '02_analysed': json.loads(analysed), '03_report': json.loads(report)}


async def run(args):
    csv_text = args.input.read_text(encoding='utf-8-sig')
    if args.mode == 'manual':
        results = manual_chain(csv_text, args.threshold)
    else:
        from service_wrapper import BellTraceService
        service = BellTraceService()
        if args.mode == 'individual':
            cleaned = await service.invoke('clean_records', csv_text=csv_text)
            print('Individual clean_records() result:')
            print(json.dumps(json.loads(cleaned), indent=2))
            analysed = await service.invoke('analyse_deviation', cleaned_json=cleaned, threshold_pct=args.threshold)
            print('Individual analyse_deviation() result:')
            print(json.dumps(json.loads(analysed), indent=2))
            report = await service.invoke('generate_report', analysed_json=analysed)
            results = {'01_cleaned': json.loads(cleaned), '02_analysed': json.loads(analysed), '03_report': json.loads(report)}
        else:
            results = await service.run_chain(csv_text, args.threshold)
        if args.mode == 'compare':
            if results != manual_chain(csv_text, args.threshold):
                raise RuntimeError('Manual and Semantic Kernel results differ.')
            print('PASS: manual and Semantic Kernel outputs match at all three stages.')
    args.output.mkdir(parents=True, exist_ok=True)
    for stage, value in results.items():
        print(f'\n--- {stage} ---')
        print(json.dumps(value, indent=2))
        (args.output / f'{stage}.json').write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
    print(f'\nCompleted {args.mode} mode. Results saved to {args.output}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT / 'data' / 'inspection.csv')
    parser.add_argument('--threshold', type=float, default=1.5)
    parser.add_argument('--mode', choices=['chain', 'individual', 'compare', 'manual'], default='chain')
    parser.add_argument('--output', type=Path, default=None)
    args = parser.parse_args()
    if args.output is None:
        args.output = ROOT / 'outputs' / args.mode
    try:
        asyncio.run(run(args))
    except Exception as exc:
        print(f'ERROR: {exc}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
