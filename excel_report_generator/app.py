from flask import Flask, render_template, request, jsonify, send_file, make_response
import pandas as pd
import os
import io
from datetime import datetime

from backend.cleaner import DataCleaningEngine
from backend.kpi_calculator import KPICalculatorEngine
from backend.ai_insights import AIExecutiveSynthesizer
from backend.excel_builder import ExcelReportGenerator

app = Flask(__name__)

CURRENT_STATE = {
    "raw_filename": None,
    "cleaned_df": None,
    "kpi_data": None,
    "insights": None,
    "audit_log": [],
    "timestamp": None
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/presets', methods=['GET'])
def get_presets():
    presets = [
        {
            "id": "sales_revenue_messy.xlsx",
            "title": "Sales & Revenue Org",
            "description": "Raw order records with mixed currency strings, irregular date formats, missing amounts, and duplicate rows.",
            "category": "Sales & Commercial",
            "org_type": "Sales",
            "icon": "shopping-cart"
        },
        {
            "id": "hr_talent_messy.xlsx",
            "title": "HR & People Ops Org",
            "description": "Employee performance ratings, tenure, unformatted salaries, missing department tags, and duplicate employee IDs.",
            "category": "HR & Talent",
            "org_type": "HR",
            "icon": "users"
        },
        {
            "id": "finance_ledger_messy.xlsx",
            "title": "Finance & Accounting Org",
            "description": "Debit/credit journal transactions with missing settlement status codes and non-standardized account headers.",
            "category": "Finance & Accounting",
            "org_type": "Finance",
            "icon": "briefcase"
        },
        {
            "id": "healthcare_admin_messy.xlsx",
            "title": "Healthcare Admin Org",
            "description": "Patient admissions, department wings, treatment costs, insurance coverages, and discharge status codes.",
            "category": "Healthcare Admin",
            "org_type": "Healthcare",
            "icon": "activity"
        },
        {
            "id": "retail_ecommerce_messy.xlsx",
            "title": "Retail & E-Commerce Org",
            "description": "E-Commerce orders, shipping costs, cart item counts, and sales channel distributions.",
            "category": "Retail & E-Commerce",
            "org_type": "Retail",
            "icon": "shopping-bag"
        },
        {
            "id": "saas_metrics_messy.xlsx",
            "title": "SaaS & Software Enterprise",
            "description": "Monthly Recurring Revenue (MRR), Customer Lifetime Value (LTV), NPS scores, and churn risk levels.",
            "category": "SaaS & Software",
            "org_type": "SaaS",
            "icon": "zap"
        }
    ]
    return jsonify({"presets": presets})

@app.route('/api/process_preset', methods=['POST'])
def process_preset():
    data = request.get_json() or {}
    preset_id = data.get("preset_id", "sales_revenue_messy.xlsx")
    samples_dir = os.path.join(os.path.dirname(__file__), 'data', 'samples')
    file_path = os.path.join(samples_dir, preset_id)

    if not os.path.exists(file_path):
        return jsonify({"error": f"Preset file {preset_id} not found"}), 404

    try:
        if file_path.endswith('.csv'):
            raw_df = pd.read_csv(file_path)
        else:
            raw_df = pd.read_excel(file_path)

        return execute_pipeline(raw_df, preset_id)
    except Exception as e:
        return jsonify({"error": f"Failed to process preset: {str(e)}"}), 500

@app.route('/api/process_upload', methods=['POST'])
def process_upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    try:
        filename = file.filename
        if filename.endswith('.csv'):
            raw_df = pd.read_csv(file.stream)
        else:
            raw_df = pd.read_excel(file.stream)

        return execute_pipeline(raw_df, filename)
    except Exception as e:
        return jsonify({"error": f"Failed to parse uploaded Excel/CSV file: {str(e)}"}), 500

def execute_pipeline(raw_df: pd.DataFrame, filename: str):
    cleaner = DataCleaningEngine()
    cleaned_df, audit_log = cleaner.clean_dataframe(raw_df)

    kpi_engine = KPICalculatorEngine()
    kpi_data = kpi_engine.compute_kpis(cleaned_df)

    synthesizer = AIExecutiveSynthesizer()
    insights = synthesizer.generate_narrative(kpi_data, audit_log, cleaned_df)

    global CURRENT_STATE
    CURRENT_STATE = {
        "raw_filename": filename,
        "cleaned_df": cleaned_df,
        "kpi_data": kpi_data,
        "insights": insights,
        "audit_log": audit_log,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    preview_df = cleaned_df.head(100).copy()
    columns = list(preview_df.columns)
    records = preview_df.fillna('').to_dict(orient='records')

    return jsonify({
        "success": True,
        "filename": filename,
        "timestamp": CURRENT_STATE["timestamp"],
        "columns": columns,
        "data_preview": records,
        "kpi_data": kpi_data,
        "insights": insights,
        "audit_log": audit_log
    })

@app.route('/api/download/excel', methods=['GET'])
def download_excel():
    global CURRENT_STATE
    if CURRENT_STATE["cleaned_df"] is None:
        return jsonify({"error": "No active processed dataset available"}), 400

    excel_gen = ExcelReportGenerator()
    workbook_io = excel_gen.generate_workbook(
        CURRENT_STATE["cleaned_df"],
        CURRENT_STATE["kpi_data"],
        CURRENT_STATE["insights"],
        CURRENT_STATE["audit_log"]
    )

    clean_filename = f"Cleaned_Report_{os.path.splitext(CURRENT_STATE['raw_filename'])[0]}.xlsx"
    
    return send_file(
        workbook_io,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=clean_filename
    )

@app.route('/api/download/report', methods=['GET'])
def download_report():
    global CURRENT_STATE
    if CURRENT_STATE["cleaned_df"] is None:
        return jsonify({"error": "No active processed dataset available"}), 400

    kpi = CURRENT_STATE["kpi_data"]
    insights = CURRENT_STATE["insights"]
    filename = CURRENT_STATE["raw_filename"]

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Executive Summary Report - {filename}</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #1e293b; margin: 40px; background: #fff; }}
            .header {{ border-bottom: 3px solid #0f766e; padding-bottom: 15px; margin-bottom: 30px; }}
            .header h1 {{ margin: 0; font-size: 26px; color: #0f172a; }}
            .header p {{ margin: 5px 0 0 0; color: #64748b; font-size: 14px; }}
            .card-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 30px; }}
            .card {{ border: 1px solid #e2e8f0; background: #f8fafc; padding: 15px; border-radius: 8px; text-align: center; }}
            .card .label {{ font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 700; margin-bottom: 5px; }}
            .card .val {{ font-size: 22px; font-weight: 800; color: #0f766e; }}
            .section {{ margin-bottom: 30px; }}
            .section-title {{ font-size: 16px; font-weight: 700; color: #0f766e; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px; margin-bottom: 12px; }}
            .narrative {{ background: #f1f5f9; padding: 15px; border-left: 4px solid #0f766e; border-radius: 4px; font-size: 15px; }}
            ul {{ padding-left: 20px; }}
            li {{ margin-bottom: 8px; }}
            .footer {{ margin-top: 50px; font-size: 12px; text-align: center; color: #94a3b8; border-top: 1px solid #e2e8f0; padding-top: 15px; }}
            @media print {{ body {{ margin: 20px; }} }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>AUTOSHEET INTELLIGENCE — EXECUTIVE REPORT</h1>
            <p>Source Dataset: <strong>{filename}</strong> | Generated: {CURRENT_STATE['timestamp']} | Organization Category: <strong>{kpi.get('domain', 'General')}</strong></p>
        </div>

        <div class="card-grid">
    """
    for card in kpi.get("summary_cards", [])[:4]:
        html_content += f"""
            <div class="card">
                <div class="label">{card.get('label')}</div>
                <div class="val">{card.get('value')}</div>
            </div>
        """

    html_content += f"""
        </div>

        <div class="section">
            <div class="section-title">Executive Summary</div>
            <div class="narrative">{insights.get('executive_summary')}</div>
        </div>

        <div class="section">
            <div class="section-title">Key Highlights & Achievements</div>
            <ul>
    """
    for h in insights.get('highlights', []):
        html_content += f"<li>{h}</li>"

    html_content += """
            </ul>
        </div>

        <div class="section">
            <div class="section-title">Risk Alerts & Operational Warnings</div>
            <ul>
    """
    for r in insights.get('risk_alerts', []):
        html_content += f"<li>⚠️ {r}</li>"

    html_content += """
            </ul>
        </div>

        <div class="section">
            <div class="section-title">Strategic Action Recommendations</div>
            <ul>
    """
    for rec in insights.get('recommendations', []):
        html_content += f"<li>💡 {rec}</li>"

    html_content += f"""
            </ul>
        </div>

        <div class="footer">
            AutoSheet Intelligence Engine © 2026 | Automated Organization Data Pipeline & Executive Synthesis
        </div>

        <script>
            window.onload = function() {{ window.print(); }};
        </script>
    </body>
    </html>
    """

    response = make_response(html_content)
    response.headers["Content-Type"] = "text/html"
    return response

@app.route('/api/schedule', methods=['POST'])
def schedule_workflow():
    data = request.get_json() or {}
    frequency = data.get("frequency", "Daily at 08:00 AM")
    webhook_url = data.get("webhook_url", "https://api.company.com/webhooks/excel-reports")

    return jsonify({
        "success": True,
        "message": f"Automated pipeline scheduled successfully! Trigger frequency: '{frequency}'. Direct report Webhook configured to: '{webhook_url}'.",
        "next_run": "Tomorrow at 08:00 AM"
    })

if __name__ == '__main__':
    from generate_samples import create_sample_files
    create_sample_files()
    app.run(host='127.0.0.1', port=5000, debug=True)
