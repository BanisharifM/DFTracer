#!/usr/bin/env python3
"""
DFTracer - Convert Traces to Different Formats
Converts .pfw trace files to TXT, CSV, and summary reports.
"""

import os
import sys
import gzip
import json
from pathlib import Path
from datetime import datetime

def read_pfw_file(filepath: str) -> list:
    """Read a .pfw or .pfw.gz trace file."""
    events = []

    if filepath.endswith('.gz'):
        opener = gzip.open
        mode = 'rt'
    else:
        opener = open
        mode = 'r'

    with opener(filepath, mode) as f:
        content = f.read()
        if content.strip().startswith('['):
            content = content.strip()
            if content.startswith('['):
                content = content[1:]
            if content.endswith(']'):
                content = content[:-1]

        for line in content.strip().split('\n'):
            line = line.strip().rstrip(',')
            if line and not line.startswith('[') and not line.startswith(']'):
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return events


def convert_to_txt(events: list, output_path: str):
    """Convert events to readable text format."""
    with open(output_path, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("DFTracer Trace - Text Export\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Events: {len(events)}\n")
        f.write("=" * 80 + "\n\n")

        for i, event in enumerate(events):
            f.write(f"Event {i+1}:\n")
            f.write(f"  Name: {event.get('name', 'N/A')}\n")
            f.write(f"  Category: {event.get('cat', 'N/A')}\n")
            f.write(f"  PID: {event.get('pid', 'N/A')}, TID: {event.get('tid', 'N/A')}\n")
            f.write(f"  Timestamp: {event.get('ts', 'N/A')} us\n")
            f.write(f"  Duration: {event.get('dur', 'N/A')} us\n")
            if 'args' in event:
                f.write(f"  Args: {event.get('args')}\n")
            f.write("\n")


def convert_to_csv(events: list, output_path: str):
    """Convert events to CSV format."""
    import pandas as pd

    flat_events = []
    for event in events:
        flat = {
            'id': event.get('id'),
            'name': event.get('name'),
            'cat': event.get('cat'),
            'pid': event.get('pid'),
            'tid': event.get('tid'),
            'ts': event.get('ts'),
            'dur': event.get('dur'),
            'ph': event.get('ph'),
        }
        if 'args' in event and isinstance(event['args'], dict):
            for k, v in event['args'].items():
                flat[f'arg_{k}'] = v
        flat_events.append(flat)

    df = pd.DataFrame(flat_events)
    df.to_csv(output_path, index=False)


def generate_summary_report(events: list, trace_name: str, output_path: str):
    """Generate a summary report."""
    # Count categories
    categories = {}
    names = {}
    total_dur = 0

    for event in events:
        cat = event.get('cat', 'UNKNOWN')
        name = event.get('name', 'UNKNOWN')
        dur = int(event.get('dur', 0))

        categories[cat] = categories.get(cat, 0) + 1
        names[name] = names.get(name, 0) + 1
        total_dur += dur

    with open(output_path, 'w') as f:
        f.write("=" * 60 + "\n")
        f.write(f"TRACE SUMMARY REPORT: {trace_name}\n")
        f.write("=" * 60 + "\n\n")

        f.write(f"Total Events: {len(events)}\n")
        f.write(f"Total Duration: {total_dur / 1000:.2f} ms\n\n")

        f.write("Events by Category:\n")
        for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
            f.write(f"  {cat}: {count}\n")

        f.write("\nTop 15 Event Types:\n")
        for name, count in sorted(names.items(), key=lambda x: -x[1])[:15]:
            f.write(f"  {name}: {count}\n")


def main():
    print("=" * 60)
    print("DFTracer - Convert Traces")
    print("=" * 60)

    base_dir = Path(__file__).parent.parent
    output_dir = base_dir / "traces" / "converted"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Find sample traces
    sample_traces = [
        base_dir / "dftracer" / "examples" / "graph_visualization" / "test_data1.pfw",
        base_dir / "dftracer" / "examples" / "dfanalyzer" / "test-trace.pfw.gz",
    ]

    for trace_file in sample_traces:
        if not trace_file.exists():
            print(f"Skipping: {trace_file} (not found)")
            continue

        print(f"\nProcessing: {trace_file.name}")
        events = read_pfw_file(str(trace_file))

        base_name = trace_file.stem.replace('.pfw', '')

        # Convert to TXT
        txt_path = output_dir / f"{base_name}.txt"
        convert_to_txt(events, str(txt_path))
        print(f"  Created: {txt_path.name}")

        # Convert to CSV
        csv_path = output_dir / f"{base_name}.csv"
        convert_to_csv(events, str(csv_path))
        print(f"  Created: {csv_path.name}")

        # Generate summary report
        report_path = output_dir / f"{base_name}_summary.txt"
        generate_summary_report(events, trace_file.name, str(report_path))
        print(f"  Created: {report_path.name}")

    print(f"\nAll converted files saved to: {output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
