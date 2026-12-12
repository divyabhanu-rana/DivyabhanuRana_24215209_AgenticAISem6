"""Deterministic acoustic-record processing, independent of Semantic Kernel."""
import csv
import io
import json
import math
import pandas as pd

REQUIRED = {'bell_id', 'target_hz', 'measured_hz'}


def dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def clean_records(csv_text: str) -> str:
    """Return usable records and a transparent record of excluded rows."""
    if not isinstance(csv_text, str) or not csv_text.strip():
        raise ValueError('CSV input must not be empty.')
    try:
        rows = list(csv.reader(io.StringIO(csv_text), strict=True))
    except csv.Error as exc:
        raise ValueError('Malformed CSV input.') from exc
    if not rows or not REQUIRED.issubset(rows[0]) or len(set(rows[0])) != len(rows[0]):
        raise ValueError('CSV must contain unique headers bell_id, target_hz, measured_hz.')
    if any(len(row) != len(rows[0]) for row in rows[1:] if row):
        raise ValueError('CSV rows must match the number of headers.')
    df = pd.read_csv(io.StringIO(csv_text), dtype=str, keep_default_na=False)
    if df.empty:
        raise ValueError('CSV contains no data records.')
    accepted, rejected, seen = [], [], set()
    for i, row in enumerate(df.to_dict('records'), 1):
        bell = row['bell_id'].strip()
        target, measured = row['target_hz'].strip(), row['measured_hz'].strip()
        reason = None
        if not bell or not target or not measured:
            reason = 'missing value'
        else:
            try:
                t, m = float(target), float(measured)
                if not (math.isfinite(t) and math.isfinite(m) and t > 0 and m > 0):
                    reason = 'frequency must be finite and positive'
                elif bell in seen:
                    reason = 'duplicate bell ID'
            except ValueError:
                reason = 'non-numeric frequency'
        if reason:
            rejected.append({'record': i, 'bell_id': bell, 'reason': reason})
        else:
            accepted.append({'bell_id': bell, 'target_hz': t, 'measured_hz': m})
            seen.add(bell)
    if not accepted:
        raise ValueError('No valid inspection records remain after cleaning.')
    return dump({'total': len(df), 'records': accepted, 'excluded': rejected})


def analyse_deviation(cleaned_json: str, threshold_pct: float = 1.5) -> str:
    """Calculate signed percentage deviations; flag absolute deviations above threshold."""
    if isinstance(threshold_pct, bool) or not isinstance(threshold_pct, (float, int)) or not math.isfinite(threshold_pct) or threshold_pct < 0:
        raise ValueError('Threshold must be a finite non-negative number.')
    try:
        data = json.loads(cleaned_json)
        records = data['records']
        if not isinstance(records, list) or not records:
            raise ValueError('No cleaned records.')
        analysed = []
        for row in records:
            t, m = float(row['target_hz']), float(row['measured_hz'])
            if not (math.isfinite(t) and math.isfinite(m) and t > 0 and m > 0):
                raise ValueError('Invalid cleaned frequency.')
            deviation = (m - t) / t * 100
            if not math.isfinite(deviation):
                raise ValueError('Frequency deviation is outside numerical limits.')
            analysed.append({**row, 'deviation_pct': round(deviation, 6),
                             'flagged': abs(deviation) > threshold_pct})
        return dump({**data, 'records': analysed, 'threshold_pct': threshold_pct})
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f'Invalid cleaned input: {exc}') from exc


def generate_report(analysed_json: str) -> str:
    """Summarise the calculated measurements using Pandas."""
    try:
        data = json.loads(analysed_json)
        records = data['records']
        if not isinstance(records, list) or not records:
            raise ValueError('No analysed records.')
        frame = pd.DataFrame(records)
        if not frame['flagged'].map(lambda x: isinstance(x, bool)).all():
            raise ValueError('Invalid flag values.')
        deviations = frame['deviation_pct'].astype(float)
        if not deviations.map(math.isfinite).all():
            raise ValueError('Non-finite deviation.')
        flagged = frame.loc[frame['flagged'], 'bell_id'].tolist()
        report = {'total_records': data['total'], 'valid_records': len(frame),
                  'excluded_records': len(data['excluded']), 'threshold_pct': data['threshold_pct'],
                  'flagged_count': len(flagged), 'flagged_ids': flagged,
                  'flagged_pct_of_valid': round(len(flagged) / len(frame) * 100, 4),
                  'mean_signed_deviation_pct': round(float(deviations.mean()), 6),
                  'mean_absolute_deviation_pct': round(float(deviations.abs().mean()), 6),
                  'max_absolute_deviation_pct': round(float(deviations.abs().max()), 6),
                  'note': 'Synthetic teaching data; flags indicate review, not a restoration diagnosis.'}
        return dump(report)
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f'Invalid analysed input: {exc}') from exc
