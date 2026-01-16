#!/usr/bin/env python3
"""
DFTracer Test Script - Load and Read Traces
This script demonstrates how to load and inspect DFTracer trace files.
"""

import os
import sys
import gzip
import json
from pathlib import Path


def read_pfw_file(filepath: str) -> list:
    """Read a .pfw or .pfw.gz trace file and return list of events."""
    events = []

    # Determine if file is gzipped
    if filepath.endswith('.gz'):
        opener = gzip.open
        mode = 'rt'
    else:
        opener = open
        mode = 'r'

    with opener(filepath, mode) as f:
        content = f.read()

        # Handle JSON array format (starts with '[')
        if content.strip().startswith('['):
            # Remove leading '[' and trailing ']' if present
            content = content.strip()
            if content.startswith('['):
                content = content[1:]
            if content.endswith(']'):
                content = content[:-1]

        # Parse each JSON line
        for line in content.strip().split('\n'):
            line = line.strip()
            if line and not line.startswith('[') and not line.startswith(']'):
                # Remove trailing comma if present
                if line.endswith(','):
                    line = line[:-1]
                try:
                    event = json.loads(line)
                    events.append(event)
                except json.JSONDecodeError as e:
                    print(f"Warning: Could not parse line: {line[:50]}... Error: {e}")

    return events


def print_event_summary(events: list):
    """Print a summary of trace events."""
    print("\n" + "=" * 60)
    print("TRACE SUMMARY")
    print("=" * 60)

    print(f"\nTotal events: {len(events)}")

    # Count by category
    categories = {}
    for event in events:
        cat = event.get('cat', 'UNKNOWN')
        categories[cat] = categories.get(cat, 0) + 1

    print("\nEvents by category:")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")

    # Count by event name
    names = {}
    for event in events:
        name = event.get('name', 'UNKNOWN')
        names[name] = names.get(name, 0) + 1

    print("\nTop 10 event types:")
    for name, count in sorted(names.items(), key=lambda x: -x[1])[:10]:
        print(f"  {name}: {count}")

    # Calculate total duration
    total_duration_us = sum(int(event.get('dur', 0)) for event in events)
    print(f"\nTotal traced duration: {total_duration_us / 1000:.2f} ms")

    # Show sample events
    print("\n" + "-" * 60)
    print("SAMPLE EVENTS (first 5):")
    print("-" * 60)
    for i, event in enumerate(events[:5]):
        print(f"\nEvent {i+1}:")
        print(f"  Name: {event.get('name')}")
        print(f"  Category: {event.get('cat')}")
        print(f"  PID: {event.get('pid')}, TID: {event.get('tid')}")
        print(f"  Timestamp: {event.get('ts')} us")
        print(f"  Duration: {event.get('dur')} us")
        if 'args' in event:
            print(f"  Args: {event.get('args')}")


def find_trace_files(directory: str) -> list:
    """Find all trace files in a directory."""
    trace_files = []
    for ext in ['*.pfw', '*.pfw.gz']:
        trace_files.extend(Path(directory).glob(ext))
        trace_files.extend(Path(directory).glob(f'**/{ext}'))
    return sorted(trace_files)


def main():
    print("=" * 60)
    print("DFTracer - Load and Read Traces")
    print("=" * 60)

    # Determine trace directory
    base_dir = Path(__file__).parent.parent
    trace_dir = base_dir / "traces"
    sample_traces_dir = base_dir / "dftracer" / "examples"

    # Look for trace files
    trace_files = []

    # First check our generated traces
    if trace_dir.exists():
        trace_files.extend(find_trace_files(str(trace_dir)))

    # If no traces found, use sample traces from dftracer repo
    if not trace_files and sample_traces_dir.exists():
        print(f"\nNo generated traces found. Using sample traces from dftracer repo...")
        trace_files.extend(find_trace_files(str(sample_traces_dir)))

    if not trace_files:
        print("\nNo trace files found!")
        print(f"Checked directories:")
        print(f"  - {trace_dir}")
        print(f"  - {sample_traces_dir}")
        print("\nRun 01_generate_traces.py first to create traces.")
        sys.exit(1)

    print(f"\nFound {len(trace_files)} trace file(s)")
    print("-" * 60)

    # Process each trace file (limit to first 3 for demo)
    for i, trace_file in enumerate(trace_files[:3]):
        print(f"\n[{i+1}] Processing: {trace_file.name}")
        print(f"    Path: {trace_file}")
        print(f"    Size: {trace_file.stat().st_size / 1024:.2f} KB")

        try:
            events = read_pfw_file(str(trace_file))
            print_event_summary(events)
        except Exception as e:
            print(f"    Error reading file: {e}")

    if len(trace_files) > 3:
        print(f"\n... and {len(trace_files) - 3} more trace files")

    print("\n" + "=" * 60)
    print("Trace loading complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
