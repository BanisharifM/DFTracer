#!/usr/bin/env python3
"""
DFTracer - Generate PDF Reports from Traces
"""

import os
import sys
import gzip
import json
from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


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
            content = content.strip()[1:-1] if content.strip().endswith(']') else content.strip()[1:]

        for line in content.strip().split('\n'):
            line = line.strip().rstrip(',')
            if line and not line.startswith('[') and not line.startswith(']'):
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return events


def generate_pdf_report(events: list, trace_name: str, output_path: str):
    """Generate a PDF report from trace events."""
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, spaceAfter=20)
    story.append(Paragraph(f"DFTracer Analysis Report", title_style))
    story.append(Paragraph(f"Trace: {trace_name}", styles['Heading2']))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 20))

    # Summary statistics
    story.append(Paragraph("Summary", styles['Heading2']))
    story.append(Paragraph(f"Total Events: {len(events)}", styles['Normal']))

    total_dur = sum(int(e.get('dur', 0)) for e in events)
    story.append(Paragraph(f"Total Duration: {total_dur / 1000:.2f} ms", styles['Normal']))
    story.append(Spacer(1, 15))

    # Events by category
    categories = {}
    for event in events:
        cat = event.get('cat', 'UNKNOWN')
        categories[cat] = categories.get(cat, 0) + 1

    story.append(Paragraph("Events by Category", styles['Heading2']))
    cat_data = [['Category', 'Count']]
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        cat_data.append([cat, str(count)])

    cat_table = Table(cat_data, colWidths=[200, 100])
    cat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(cat_table)
    story.append(Spacer(1, 15))

    # Top event types
    names = {}
    for event in events:
        name = event.get('name', 'UNKNOWN')
        names[name] = names.get(name, 0) + 1

    story.append(Paragraph("Top 10 Event Types", styles['Heading2']))
    name_data = [['Event Type', 'Count']]
    for name, count in sorted(names.items(), key=lambda x: -x[1])[:10]:
        name_data.append([name, str(count)])

    name_table = Table(name_data, colWidths=[300, 100])
    name_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(name_table)

    doc.build(story)


def main():
    print("=" * 60)
    print("DFTracer - Generate PDF Reports")
    print("=" * 60)

    base_dir = Path(__file__).parent.parent
    output_dir = base_dir / "traces" / "converted"
    output_dir.mkdir(parents=True, exist_ok=True)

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
        pdf_path = output_dir / f"{base_name}_report.pdf"
        generate_pdf_report(events, trace_file.name, str(pdf_path))
        print(f"  Created: {pdf_path.name}")

    print(f"\nPDF reports saved to: {output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
