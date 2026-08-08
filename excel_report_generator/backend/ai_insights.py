import pandas as pd
import numpy as np

class AIExecutiveSynthesizer:
    """
    Analyzes dataset KPIs, statistical trends, and audit logs to generate
    an executive narrative summary, key operational highlights, risk warnings,
    and strategic recommendations.
    """
    def __init__(self):
        pass

    def generate_narrative(self, kpi_data: dict, audit_log: list, df: pd.DataFrame) -> dict:
        """
        Returns structured executive insights:
        {
            "executive_summary": str,
            "highlights": list,
            "risk_alerts": list,
            "recommendations": list
        }
        """
        domain = kpi_data.get("domain", "General Enterprise Analytics")
        summary_cards = kpi_data.get("summary_cards", [])
        breakdowns = kpi_data.get("breakdowns", {})
        time_series = kpi_data.get("time_series", {})

        # Extract primary metrics
        primary_card = next((c for c in summary_cards if c.get("id") == "primary_total"), None)
        profit_card = next((c for c in summary_cards if c.get("id") == "total_profit"), None)
        margin_card = next((c for c in summary_cards if c.get("id") == "profit_margin"), None)
        growth_card = next((c for c in summary_cards if c.get("id") == "mom_growth"), None)

        primary_val_str = primary_card.get("value", "$0") if primary_card else "N/A"
        
        # 1. Executive Summary Paragraph
        exec_summary = (
            f"The automated data pipeline successfully processed and validated {kpi_data.get('row_count', 0):,} records "
            f"across {kpi_data.get('col_count', 0)} variables within the **{domain}** domain. "
            f"Key metrics reflect a cumulative overall value of **{primary_val_str}**."
        )

        if margin_card:
            exec_summary += f" The dataset demonstrates a healthy overall profit margin of **{margin_card['value']}**."
        
        if growth_card:
            exec_summary += f" Recent temporal trajectory shows a **{growth_card['value']}** month-over-month performance trend."

        # 2. Key Highlights
        highlights = []
        if primary_card:
            highlights.append(f"Recorded **{primary_card['value']}** in total volume across clean operational dataset.")
        
        if profit_card:
            highlights.append(f"Net financial yield reached **{profit_card['value']}**.")

        # Top breakdown highlights
        for cat_name, bdata in breakdowns.items():
            items = bdata.get("items", [])
            if items:
                top_item = items[0]
                highlights.append(
                    f"Leading {bdata['dimension']} segment is **'{top_item['name']}'** "
                    f"accounting for **{top_item['formatted_value']}** ({top_item['share_pct']}% total market share)."
                )

        if time_series and time_series.get("values"):
            vals = time_series["values"]
            labels = time_series["labels"]
            max_idx = int(np.argmax(vals))
            highlights.append(f"Peak temporal output recorded in **{labels[max_idx]}** with **${vals[max_idx]:,.2f}**.")

        # 3. Risk Alerts & Anomalies
        risk_alerts = []
        
        # Audit log data cleaning warnings
        warning_logs = [log for log in audit_log if log.get("severity") == "warning"]
        if warning_logs:
            num_warns = len(warning_logs)
            risk_alerts.append(
                f"Data Hygiene Warning: Identified {num_warns} data quality issues during ingestion, "
                f"including missing values, unstandardized headers, or outliers that required automated correction."
            )

        if growth_card and "-" in growth_card.get("value", ""):
            risk_alerts.append(f"Growth Contraction Alert: MoM velocity declined by **{growth_card['value']}**. Immediate market retention analysis recommended.")

        if margin_card and float(margin_card.get("raw_value", 20)) < 15.0:
            risk_alerts.append(f"Margin Compression Flag: Overall profit margin is low at **{margin_card['value']}**, below the target 15.0% threshold.")

        if not risk_alerts:
            risk_alerts.append("No critical operational risks or severe statistical anomalies detected in this reporting cycle.")

        # 4. Strategic Recommendations
        recommendations = []
        
        if breakdowns:
            first_cat = list(breakdowns.keys())[0]
            items = breakdowns[first_cat].get("items", [])
            if len(items) >= 2:
                top_item = items[0]
                sec_item = items[1]
                recommendations.append(
                    f"Resource Allocation: Focus expansion strategies on high-performing '{top_item['name']}', while evaluating growth levers for '{sec_item['name']}' ({sec_item['share_pct']}% share)."
                )

        recommendations.append(
            "Automated Workflow Integration: Deploy this report's underlying cleaning rules into automated scheduled ingestion pipelines to maintain continuous real-time data hygiene."
        )

        recommendations.append(
            "Executive Dashboard Review: Monitor MoM metric trends via the live dashboard and schedule weekly report distribution to key administrative stakeholders."
        )

        return {
            "executive_summary": exec_summary,
            "highlights": highlights,
            "risk_alerts": risk_alerts,
            "recommendations": recommendations
        }
