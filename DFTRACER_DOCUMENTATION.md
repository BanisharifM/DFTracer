# DFTracer Documentation

## Overview

DFTracer (Dataflow Tracer) is a multi-level dataflow tracer developed by Lawrence Livermore National Laboratory (LLNL) for capturing I/O and function-level events in AI-driven scientific workflows. It provides low-overhead profiling with comprehensive analysis capabilities.

**Key Features:**
- Multi-level tracing (application, library, system call)
- Low overhead (1-5% typical)
- Scalable distributed analysis (DFAnalyzer)
- Chrome Tracing JSON format (compatible with Perfetto UI)
- Support for Python decorators and C/C++ instrumentation

## Architecture

```
+------------------+     +------------------+     +------------------+
| Application Code | --> | DFTracer Library | --> | Trace Files      |
| (Python/C/C++)   |     | (GOTCHA hooks)   |     | (.pfw/.pfw.gz)   |
+------------------+     +------------------+     +------------------+
                                                         |
                                                         v
                              +------------------------------------------+
                              | DFAnalyzer (Dask-based distributed)       |
                              | - Event aggregation                       |
                              | - Timeline analysis                       |
                              | - I/O pattern detection                   |
                              +------------------------------------------+
```

## Installation

### Prerequisites
- Python 3.8+
- pip or conda
- (Optional) Spack for HPC environments

### Quick Install
```bash
# Basic installation
pip install dftracer

# With analysis tools
pip install "dftracer[dfanalyzer]"
```

### Virtual Environment Setup
```bash
python3 -m venv dftracer_env
source dftracer_env/bin/activate
pip install --upgrade pip
pip install "dftracer[dfanalyzer]" typing_extensions
```

## Usage

### Python Decorator API

```python
from dftracer.python import dftracer, dft_fn

# Initialize logger
log_inst = dftracer.initialize_log(logfile=None, data_dir=None, process_id=-1)

# Create category tracer
io_tracer = dft_fn("IO")
compute_tracer = dft_fn("COMPUTE")

@io_tracer.log
def read_file(filepath):
    with open(filepath, 'r') as f:
        return f.read()

@compute_tracer.log
def process_data(data):
    return data.upper()

# Custom event logging
log_inst.enter_event()
start = log_inst.get_time()
# ... operation ...
end = log_inst.get_time()
log_inst.log_event("custom_op", "CUSTOM", start, end - start)
log_inst.exit_event()

# Finalize
log_inst.finalize()
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DFTRACER_ENABLE` | Enable/disable tracing | 0 |
| `DFTRACER_LOG_FILE` | Output trace file path | - |
| `DFTRACER_DATA_DIR` | Data directory to track | - |
| `DFTRACER_INIT` | Init mode (FUNCTION, PRELOAD) | FUNCTION |
| `DFTRACER_LOG_LEVEL` | Logging verbosity | INFO |

### Preload Mode (C/C++ Applications)
```bash
export DFTRACER_ENABLE=1
export DFTRACER_LOG_FILE=/path/to/trace
LD_PRELOAD=libdftracer_preload.so ./your_application
```

## Trace Format

DFTracer produces Chrome Tracing JSON format (.pfw files):

```json
{
  "id": "0",
  "name": "read",
  "cat": "POSIX",
  "pid": "1234",
  "tid": "5678",
  "ts": "1234567890",
  "dur": "100",
  "ph": "X",
  "args": {
    "fname": "/path/to/file",
    "mode": "511"
  }
}
```

### Event Categories
- **POSIX**: System-level I/O (open, read, write, close)
- **STDIO**: Standard I/O (fopen, fread, fwrite)
- **dftracer**: Metadata events (HH, SH, thread_name)
- **COMPUTE**: Application computation phases
- **IO**: Application I/O phases

## Analysis with DFAnalyzer

### Loading Traces
```python
import pandas as pd
import gzip
import json

def load_trace(filepath):
    events = []
    opener = gzip.open if filepath.endswith('.gz') else open
    mode = 'rt' if filepath.endswith('.gz') else 'r'

    with opener(filepath, mode) as f:
        content = f.read().strip()
        if content.startswith('['):
            content = content[1:-1] if content.endswith(']') else content[1:]

        for line in content.split('\n'):
            line = line.strip().rstrip(',')
            if line and not line.startswith('['):
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return pd.DataFrame(events)
```

### Basic Analysis
```python
df = load_trace('trace.pfw.gz')

# Events by category
print(df['cat'].value_counts())

# Duration statistics
print(df['dur'].describe())

# Top I/O operations
io_events = df[df['cat'] == 'POSIX']
print(io_events.groupby('name')['dur'].sum().sort_values(ascending=False))
```

## Visualization

### Perfetto UI
1. Open https://ui.perfetto.dev/
2. Drag and drop your .pfw file
3. Explore timeline, flame graphs, and statistics

### Chrome Tracing
1. Open Chrome browser
2. Navigate to `chrome://tracing`
3. Load your .pfw file

## Project Structure

```
AI_Workload/
├── dftracer/                  # Cloned DFTracer repo
├── dftracer_env/              # Python virtual environment
├── scripts/
│   ├── 01_generate_traces.py  # Generate sample traces
│   ├── 02_load_traces.py      # Load and inspect traces
│   └── 03_analyze_traces.py   # DataFrame analysis
├── traces/
│   └── analysis/              # CSV analysis outputs
├── data/                      # Test data files
├── SESSION_LOG.md             # Session progress log
├── DFTRACER_DOCUMENTATION.md  # This file
├── CLAUDE.md                  # Project context for Claude
└── .gitignore
```

## Roadmap

### Phase 1: Foundation (Completed)
- [x] Research DFTracer documentation and SC'24 paper
- [x] Install DFTracer with DFAnalyzer support
- [x] Clone and explore DFTracer repository
- [x] Create basic test scripts
- [x] Test trace loading and analysis

### Phase 2: Integration
- [ ] Integrate DFTracer with DLIO benchmark
- [ ] Profile real AI training workloads
- [ ] Implement distributed tracing with MPI
- [ ] Create custom analysis pipelines

### Phase 3: Advanced Analysis
- [ ] Build automated I/O bottleneck detection
- [ ] Implement trace comparison tools
- [ ] Create visualization dashboards
- [ ] Integrate with HPCToolkit/TAU

### Phase 4: Production
- [ ] Deploy on HPC clusters
- [ ] Establish continuous profiling workflows
- [ ] Create performance regression tests
- [ ] Document best practices

## References

- **GitHub**: https://github.com/llnl/dftracer
- **Documentation**: https://dftracer.readthedocs.io/
- **Paper**: SC'24 - "DFTracer: An Analysis-Friendly Data Flow Tracer for AI-Driven Workflows"
- **Perfetto UI**: https://ui.perfetto.dev/

## Related Tools

- **pydftracer**: Python bindings (https://github.com/hariharan-devarajan/pydftracer)
- **dftracer-utils**: Utilities (https://github.com/hariharan-devarajan/dftracer-utils)
- **DLIO Benchmark**: I/O benchmark for DL training
- **Darshan**: Alternative I/O profiler (higher overhead)

## Troubleshooting

### No traces generated
1. Ensure `DFTRACER_ENABLE=1` is set before import
2. Check `DFTRACER_LOG_FILE` path is writable
3. Use `DFTRACER_INIT=PRELOAD` for system I/O capture
4. Call `log_inst.finalize()` at end of program

### Import errors
```bash
pip install typing_extensions
pip install "dftracer[dfanalyzer]"
```

### Permission issues on HPC
- Check file system permissions
- Use project scratch space for trace output
- Ensure sufficient quota for large traces
