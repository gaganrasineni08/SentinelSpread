import re
import sys
import markdown
from pathlib import Path

md_path = Path("SENTINELSPREAD_END_TO_END_EXPLANATION.md")
content = md_path.read_text(encoding="utf-8")

# Process GitHub alerts > [!NOTE], > [!IMPORTANT], etc.
def replace_alerts(match):
    alert_type = match.group(1).lower()
    text = match.group(2)
    return f'<div class="callout callout-{alert_type}"><div class="callout-title">{alert_type.upper()}</div><p>{text}</p></div>'

content = re.sub(r'>\s*\[!(NOTE|IMPORTANT|TIP|WARNING|CAUTION)\]\s*(.*?)(?=\n\n|\n[^\>]|$)', replace_alerts, content, flags=re.DOTALL)

# Convert Markdown to HTML with tables, fenced code, etc.
html_body = markdown.markdown(
    content,
    extensions=['tables', 'fenced_code', 'toc', 'sane_lists']
)

# Replace mermaid code blocks with <div class="mermaid">
html_body = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>', r'<div class="mermaid">\1</div>', html_body, flags=re.DOTALL)

html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>SentinelSpread: Complete End-to-End Technical Master Guide</title>
  
  <!-- MathJax for KaTeX/LaTeX math -->
  <script>
  window.MathJax = {{
    tex: {{
      inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
      displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]
    }},
    svg: {{ fontCache: 'global' }}
  }};
  </script>
  <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>

  <!-- Mermaid.js for Diagrams -->
  <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
  <script>
    mermaid.initialize({{
      startOnLoad: true,
      theme: 'neutral',
      flowchart: {{ useMaxWidth: true, htmlLabels: true, curve: 'basis' }}
    }});
  </script>

  <style>
    @page {{
      size: A4;
      margin: 16mm 14mm 18mm 14mm;
      @bottom-right {{
        content: "Page " counter(page) " of " counter(pages);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 8pt;
        color: #64748b;
      }}
      @bottom-left {{
        content: "SentinelSpread — Covert Communication System & Detector Suite";
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 8pt;
        color: #64748b;
      }}
    }}

    *, *:before, *:after {{
      box-sizing: border-box;
    }}

    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 10pt;
      line-height: 1.55;
      color: #1e293b;
      background: #ffffff;
      margin: 0;
      padding: 0;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}

    /* Title Cover Page Header */
    .doc-header {{
      border-bottom: 2px solid #0f172a;
      padding-bottom: 12px;
      margin-bottom: 20px;
    }}
    .doc-title {{
      font-size: 20pt;
      font-weight: 800;
      color: #0f172a;
      line-height: 1.2;
      margin: 0 0 6px 0;
      letter-spacing: -0.02em;
    }}
    .doc-subtitle {{
      font-size: 11pt;
      color: #2563eb;
      font-weight: 600;
      margin: 0 0 10px 0;
    }}
    .meta-badges {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      font-size: 8pt;
      font-weight: 600;
    }}
    .badge {{
      background: #f1f5f9;
      color: #334155;
      padding: 3px 8px;
      border-radius: 4px;
      border: 1px solid #e2e8f0;
    }}
    .badge-primary {{
      background: #eff6ff;
      color: #1d4ed8;
      border-color: #bfdbfe;
    }}
    .badge-success {{
      background: #ecfdf5;
      color: #047857;
      border-color: #a7f3d0;
    }}

    /* Headings */
    h1 {{
      font-size: 15pt;
      font-weight: 700;
      color: #0f172a;
      margin-top: 24px;
      margin-bottom: 10px;
      border-bottom: 1.5px solid #e2e8f0;
      padding-bottom: 4px;
      page-break-after: avoid;
    }}
    h2 {{
      font-size: 12pt;
      font-weight: 700;
      color: #1e293b;
      margin-top: 18px;
      margin-bottom: 8px;
      page-break-after: avoid;
    }}
    h3 {{
      font-size: 10.5pt;
      font-weight: 600;
      color: #334155;
      margin-top: 14px;
      margin-bottom: 6px;
      page-break-after: avoid;
    }}
    h4 {{
      font-size: 9.5pt;
      font-weight: 600;
      color: #475569;
      margin-top: 10px;
      margin-bottom: 4px;
      page-break-after: avoid;
    }}

    p {{
      margin: 0 0 9px 0;
      text-align: justify;
    }}

    /* Tables */
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0 16px 0;
      font-size: 8.5pt;
      page-break-inside: avoid;
    }}
    th, td {{
      padding: 6px 10px;
      text-align: left;
      border: 1px solid #cbd5e1;
      vertical-align: top;
    }}
    th {{
      background: #0f172a;
      color: #ffffff;
      font-weight: 600;
    }}
    tr:nth-child(even) {{
      background: #f8fafc;
    }}

    /* Code Blocks & Inlines */
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 8.5pt;
      background: #f1f5f9;
      color: #0f172a;
      padding: 1px 4px;
      border-radius: 3px;
    }}
    pre {{
      background: #0f172a;
      color: #f8fafc;
      padding: 10px 12px;
      border-radius: 6px;
      overflow-x: auto;
      font-size: 8pt;
      line-height: 1.45;
      margin: 10px 0;
      page-break-inside: avoid;
    }}
    pre code {{
      background: transparent;
      color: inherit;
      padding: 0;
    }}

    /* Callouts / Alerts */
    .callout {{
      border-left: 4px solid #2563eb;
      background: #eff6ff;
      padding: 9px 12px;
      border-radius: 0 6px 6px 0;
      margin: 12px 0;
      page-break-inside: avoid;
    }}
    .callout-title {{
      font-weight: 700;
      font-size: 8.5pt;
      color: #1e40af;
      margin-bottom: 4px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    .callout-important {{
      border-color: #dc2626;
      background: #fef2f2;
    }}
    .callout-important .callout-title {{
      color: #b91c1c;
    }}
    .callout-tip {{
      border-color: #059669;
      background: #f0fdf4;
    }}
    .callout-tip .callout-title {{
      color: #047857;
    }}

    blockquote {{
      border-left: 3px solid #94a3b8;
      margin: 8px 0;
      padding: 4px 12px;
      color: #475569;
      font-style: italic;
      background: #f8fafc;
      page-break-inside: avoid;
    }}

    /* Diagrams */
    .mermaid {{
      text-align: center;
      margin: 16px 0;
      page-break-inside: avoid;
      background: #f8fafc;
      padding: 10px;
      border: 1px solid #e2e8f0;
      border-radius: 6px;
    }}

    /* Lists */
    ul, ol {{
      margin: 0 0 10px 0;
      padding-left: 20px;
    }}
    li {{
      margin-bottom: 3px;
    }}

    hr {{
      border: none;
      border-top: 1px solid #e2e8f0;
      margin: 18px 0;
    }}

    /* Avoid breaking inside important blocks */
    .break-before {{
      page-break-before: always;
    }}
  </style>
</head>
<body>
  <div class="doc-header">
    <div class="doc-title">SentinelSpread: Technical Master Guide</div>
    <div class="doc-subtitle">Spread-Spectrum Covert Communication System & Detector Suite</div>
    <div class="meta-badges">
      <span class="badge badge-primary">SDR & DSP Pipeline</span>
      <span class="badge badge-primary">AES-256-GCM + RSA-2048-OAEP</span>
      <span class="badge badge-primary">DSSS Processing Gain (12..21 dB)</span>
      <span class="badge badge-primary">Despread-First Receiver</span>
      <span class="badge badge-success">87/87 Tests Passing</span>
      <span class="badge">GNU Radio 3.10 Compatible</span>
      <span class="badge">FastAPI & Three.js Web Workbench</span>
    </div>
  </div>

  {html_body}

</body>
</html>
"""

out_html = Path("stego_crypto_frontend/project_guide.html")
out_html.write_text(html_template, encoding="utf-8")
print(f"[+] Wrote styled HTML to {out_html} ({len(html_template)} bytes)")
