#!/usr/bin/env python3
"""
DFTracer Test Script - Analyze Traces with DFAnalyzer
This script demonstrates how to use DFAnalyzer for trace analysis.
"""

import os
import sys
from pathlib import Path

# Try importing DFAnalyzer components
try:
    import pandas as pd
    import numpy as np
except ImportError as e:
    print(f"Error: Missing dependency - {e}")
    print("Install with: pip install pandas numpy")
    sys.exit(1)


def analyze_trace_manual(trace_file: str) -> pd.DataFrame:
    """Manually load and analyze a trace file into a DataFrame."""
    import gzip
    import json

    events = []

    # Read the trace file
    if trace_file.endswith('.gz'):
        opener = gzip.open
        mode = 'rt'
    else:
        opener = open
        mode = 'r'

    with opener(trace_file, mode) as f:
        content = f.read()

        # Handle JSON array format
        if content.strip().startswith('['):
            content = content.strip()[1:-1] if content.strip().endswith(']') else content.strip()[1:]

        for line in content.strip().split('\n'):
            line = line.strip().rstrip(',')
            if line and not line.startswith('[') and not line.startswith(']'):
                try:
                    event = json.loads(line)
                    # Flatten the event for DataFrame
                    flat_event = {
                        'id': event.get('id'),
                        'name': event.get('name'),
                        'cat': event.get('cat'),
                        'pid': event.get('pid'),
                        'tid': event.get('tid'),
                        'ts': int(event.get('ts', 0)),
                        'dur': int(event.get('dur', 0)),
                        'ph': event.get('ph'),
                    }
                    # Add args as separate columns
                    if 'args' in event and isinstance(event['args'], dict):
                        for k, v in event['args'].items():
                            flat_event[f'arg_{k}'] = v
                    events.append(flat_event)
                except (json.JSONDecodeError, ValueError):
                    continue

    return pd.DataFrame(events)


def print_analysis(df: pd.DataFrame, trace_name: str):
    """Print analysis of trace DataFrame."""
    print("\n" + "=" * 70)
    print(f"TRACE ANALYSIS: {trace_name}")
    print("=" * 70)

    print(f"\nTotal Events: {len(df)}")

    # Events by category
    print("\n--- Events by Category ---")
    cat_counts = df['cat'].value_counts()
    print(cat_counts.to_string())

    # Events by name
    print("\n--- Top 10 Event Types ---")
    name_counts = df['name'].value_counts().head(10)
    print(name_counts.to_string())

    # Duration statistics
    print("\n--- Duration Statistics (microseconds) ---")
    dur_stats = df['dur'].describe()
    print(dur_stats.to_string())

    # Total time by category
    print("\n--- Total Duration by Category (ms) ---")
    dur_by_cat = df.groupby('cat')['dur'].sum() / 1000
    print(dur_by_cat.sort_values(ascending=False).to_string())

    # Total time by event name
    print("\n--- Top 10 Events by Total Duration (ms) ---")
    dur_by_name = df.groupby('name')['dur'].sum() / 1000
    print(dur_by_name.sort_values(ascending=False).head(10).to_string())

    # Process/Thread analysis
    print("\n--- Process/Thread Summary ---")
    print(f"Unique PIDs: {df['pid'].nunique()}")
    print(f"Unique TIDs: {df['tid'].nunique()}")

    # Timeline
    if len(df) > 0:
        print("\n--- Timeline ---")
        start_ts = df['ts'].min()
        end_ts = df['ts'].max() + df.loc[df['ts'].idxmax(), 'dur']
        total_duration = (end_ts - start_ts) / 1000
        print(f"Start timestamp: {start_ts} us")
        print(f"End timestamp: {end_ts} us")
        print(f"Total trace duration: {total_duration:.2f} ms")


def main():
    print("=" * 70)
    print("DFTracer - Trace Analysis with DataFrames")
    print("=" * 70)

    # Find trace files
    base_dir = Path(__file__).parent.parent
    trace_dir = base_dir / "traces"
    sample_dir = base_dir / "dftracer" / "examples"

    trace_files = []

    # Check generated traces
    if trace_dir.exists():
        trace_files.extend(trace_dir.glob("*.pfw"))
        trace_files.extend(trace_dir.glob("*.pfw.gz"))

    # Check sample traces
    if not trace_files:
        print("\nNo generated traces found. Using sample traces...")

        # Use the simple test trace
        simple_trace = sample_dir / "graph_visualization" / "test_data1.pfw"
        if simple_trace.exists():
            trace_files.append(simple_trace)

        # Use the main test trace (gzipped)
        main_trace = sample_dir / "dfanalyzer" / "test-trace.pfw.gz"
        if main_trace.exists():
            trace_files.append(main_trace)

    if not trace_files:
        print("No trace files found!")
        print("Run 01_generate_traces.py first, or check dftracer examples.")
        sys.exit(1)

    print(f"\nFound {len(trace_files)} trace file(s)")

    # Analyze each trace
    for trace_file in trace_files[:2]:  # Limit to 2 for demo
        print(f"\nLoading: {trace_file}")
        try:
            df = analyze_trace_manual(str(trace_file))
            if len(df) > 0:
                print_analysis(df, trace_file.name)

                # Save analysis to CSV
                output_dir = base_dir / "traces" / "analysis"
                output_dir.mkdir(parents=True, exist_ok=True)
                csv_path = output_dir / f"{trace_file.stem}_analysis.csv"
                df.to_csv(csv_path, index=False)
                print(f"\nSaved analysis to: {csv_path}")
            else:
                print("  No events found in trace file")
        except Exception as e:
            print(f"  Error analyzing: {e}")

    print("\n" + "=" * 70)
    print("Analysis complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
