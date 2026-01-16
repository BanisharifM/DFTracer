# DFTracer

Tools for I/O profiling and trace analysis using [DFTracer](https://github.com/LLNL/dftracer) from LLNL.

## Setup

```bash
python3 -m venv dftracer_env
source dftracer_env/bin/activate
pip install "dftracer[dfanalyzer]"
```

## Scripts

- `01_generate_traces.py` - Generate traces with DFTracer
- `02_load_traces.py` - Load and inspect .pfw files
- `03_analyze_traces.py` - DataFrame analysis
- `04_convert_traces.py` - Convert to TXT/CSV
- `05_generate_pdf_report.py` - Generate PDF reports

## Documentation

See [DFTRACER_DOCUMENTATION.md](DFTRACER_DOCUMENTATION.md) for full documentation and roadmap.
