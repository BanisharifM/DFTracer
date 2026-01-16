#!/usr/bin/env python3
"""
DFTracer Test Script - Generate Traces
This script demonstrates how to use DFTracer to capture I/O and function-level events.
"""

import os
import sys
import numpy as np
from time import sleep

# Set up DFTracer environment variables before importing
trace_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "traces")
os.makedirs(trace_dir, exist_ok=True)

os.environ["DFTRACER_ENABLE"] = "1"
os.environ["DFTRACER_LOG_FILE"] = os.path.join(trace_dir, "test_trace")
os.environ["DFTRACER_DATA_DIR"] = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.environ["DFTRACER_INIT"] = "FUNCTION"

# Now import DFTracer
from dftracer.python import dftracer, dft_fn

# Initialize the logger
log_inst = dftracer.initialize_log(logfile=None, data_dir=None, process_id=-1)
compute_tracer = dft_fn("COMPUTE")
io_tracer = dft_fn("IO")


@compute_tracer.log
def simulate_compute(duration_ms: float = 10):
    """Simulate a compute operation."""
    sleep(duration_ms / 1000.0)


@io_tracer.log
def write_data(filepath: str, data: np.ndarray):
    """Write numpy data to file."""
    np.save(filepath, data)


@io_tracer.log
def read_data(filepath: str) -> np.ndarray:
    """Read numpy data from file."""
    return np.load(filepath)


@compute_tracer.log
def process_data(data: np.ndarray) -> np.ndarray:
    """Process data with some computation."""
    return data * 2 + 1


def main():
    print("=" * 60)
    print("DFTracer Test - Generating Traces")
    print("=" * 60)

    # Setup data directory
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)

    print(f"\nTrace output: {os.environ['DFTRACER_LOG_FILE']}")
    print(f"Data directory: {data_dir}")

    # Generate some test data
    print("\n[1/4] Generating test data...")
    test_data = np.random.rand(1000, 1000).astype(np.float32)

    # Write data to files
    print("[2/4] Writing data files...")
    for i in range(5):
        filepath = os.path.join(data_dir, f"test_file_{i}.npy")
        write_data(filepath, test_data)
        simulate_compute(5)  # Simulate some compute between writes

    # Read and process data
    print("[3/4] Reading and processing data...")
    for i in range(5):
        filepath = os.path.join(data_dir, f"test_file_{i}.npy")
        loaded_data = read_data(filepath)
        processed = process_data(loaded_data)
        simulate_compute(10)

    # Custom event logging
    print("[4/4] Logging custom events...")
    log_inst.enter_event()
    start = log_inst.get_time()
    sleep(0.05)  # 50ms custom operation
    end = log_inst.get_time()
    log_inst.log_event("custom_operation", "CUSTOM", start, end - start)
    log_inst.exit_event()

    # Finalize
    log_inst.finalize()

    print("\n" + "=" * 60)
    print("Trace generation complete!")
    print(f"Check traces in: {trace_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
