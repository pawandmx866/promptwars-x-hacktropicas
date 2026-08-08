import pandas as pd
import numpy as np
from datetime import datetime

class KPICalculatorEngine:
    """
    Computes Domain-Aware KPIs for Organization Categories:
    - Sales & Commercial Revenue
    - HR & Talent Management
    - Financial Operations & Accounting
    - Healthcare & Hospital Administration
    - Retail & E-Commerce Operations
    - SaaS & Software Enterprise
    """
    def __init__(self):
        pass

    def compute_kpis(self, df: pd.DataFrame) -> dict:
        if df.empty:
            return {"error": "Empty dataset provided"}

        domain = self._detect_domain(df)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        date_cols = [col for col in df.columns if any(kw in col for kw in ['date', 'time', 'dt', 'day', 'admission', 'purchase', 'renewal'])]

        summary_cards = self._generate_summary_cards(df, domain, numeric_cols, date_cols)
        time_series = self._generate_time_series(df, numeric_cols, date_cols)
        breakdowns = self._generate_dimensional_breakdowns(df, numeric_cols)
        stats_summary = self._generate_stats_summary(df, numeric_cols)

        return {
            "domain": domain,
            "row_count": len(df),
            "col_count": len(df.columns),
            "summary_cards": summary_cards,
            "time_series": time_series,
            "breakdowns": breakdowns,
            "stats_summary": stats_summary
        }

    def _detect_domain(self, df: pd.DataFrame) -> str:
        cols_lower = [str(c).lower() for c in df.columns]
        
        scores = {
            "Healthcare & Hospital Admin": sum(1 for kw in ['patient', 'hospital', 'stay', 'treatment', 'insurance', 'discharge', 'wing'] if any(kw in c for c in cols_lower)),
            "SaaS & Tech Enterprise": sum(1 for kw in ['mrr', 'recurring', 'ltv', 'subscription', 'churn', 'nps', 'tier'] if any(kw in c for c in cols_lower)),
            "Retail & E-Commerce": sum(1 for kw in ['cart', 'shipping', 'ecom', 'channel', 'purchase', 'product'] if any(kw in c for c in cols_lower)),
            "Sales & Revenue": sum(1 for kw in ['sales', 'revenue', 'order', 'profit', 'price', 'customer'] if any(kw in c for c in cols_lower)),
            "HR & Talent Management": sum(1 for kw in ['employee', 'salary', 'department', 'tenure', 'performance', 'hired', 'turnover'] if any(kw in c for c in cols_lower)),
            "Financial Operations": sum(1 for kw in ['expense', 'budget', 'debit', 'credit', 'ledger', 'balance'] if any(kw in c for c in cols_lower))
        }

        best_domain = max(scores, key=scores.get)
        if scores[best_domain] > 0:
            return best_domain
        return "General Enterprise Operations"

    def _generate_summary_cards(self, df: pd.DataFrame, domain: str, numeric_cols: list, date_cols: list) -> list:
        cards = []

        # Domain Specific Card Formats
        if domain == "Healthcare & Hospital Admin":
            cost_col = next((c for c in numeric_cols if 'cost' in c or 'treatment' in c or 'amount' in c), None)
            stay_col = next((c for c in numeric_cols if 'stay' in c or 'days' in c), None)
            if cost_col:
                tot_cost = float(df[cost_col].sum())
                cards.append({
                    "id": "tot_treatment", "label": "Total Medical Costs", "value": self._format_currency(tot_cost),
                    "raw_value": round(tot_cost, 2), "badge": "Healthcare Ops", "badge_type": "primary", "icon": "activity"
                })
            if stay_col:
                avg_stay = float(df[stay_col].mean())
                cards.append({
                    "id": "avg_stay", "label": "Avg Length of Stay", "value": f"{avg_stay:.1f} Days",
                    "raw_value": round(avg_stay, 1), "badge": "Hospital Efficiency", "badge_type": "info", "icon": "clock"
                })

        elif domain == "SaaS & Tech Enterprise":
            mrr_col = next((c for c in numeric_cols if 'mrr' in c or 'recurring' in c), None)
            ltv_col = next((c for c in numeric_cols if 'ltv' in c), None)
            if mrr_col:
                tot_mrr = float(df[mrr_col].sum())
                cards.append({
                    "id": "tot_mrr", "label": "Total Monthly Revenue (MRR)", "value": self._format_currency(tot_mrr),
                    "raw_value": round(tot_mrr, 2), "badge": "SaaS Metric", "badge_type": "success", "icon": "zap"
                })
            if ltv_col:
                avg_ltv = float(df[ltv_col].mean())
                cards.append({
                    "id": "avg_ltv", "label": "Avg Customer LTV", "value": self._format_currency(avg_ltv),
                    "raw_value": round(avg_ltv, 2), "badge": "Lifetime Value", "badge_type": "primary", "icon": "award"
                })

        elif domain == "Retail & E-Commerce":
            val_col = next((c for c in numeric_cols if 'total' in c or 'order' in c or 'val' in c), None)
            ship_col = next((c for c in numeric_cols if 'shipping' in c or 'freight' in c), None)
            if val_col:
                tot_val = float(df[val_col].sum())
                cards.append({
                    "id": "tot_ecom", "label": "Total E-Commerce GMV", "value": self._format_currency(tot_val),
                    "raw_value": round(tot_val, 2), "badge": "E-Commerce", "badge_type": "primary", "icon": "shopping-bag"
                })
            if ship_col:
                tot_ship = float(df[ship_col].sum())
                cards.append({
                    "id": "tot_shipping", "label": "Total Logistics & Freight", "value": self._format_currency(tot_ship),
                    "raw_value": round(tot_ship, 2), "badge": "Shipping Cost", "badge_type": "info", "icon": "truck"
                })

        # Generic / Standard Primary Value Fallbacks if domain specific cards didn't fill 4 slots
        val_candidates = [c for c in numeric_cols if any(kw in c.lower() for kw in ['revenue', 'sales', 'amount', 'total', 'price', 'value', 'salary', 'expense', 'cost', 'mrr'])]
        primary_val_col = val_candidates[0] if val_candidates else (numeric_cols[0] if numeric_cols else None)

        if primary_val_col and len(cards) < 2:
            total_val = float(df[primary_val_col].sum())
            avg_val = float(df[primary_val_col].mean())
            val_title = primary_val_col.replace('_', ' ').title()
            
            cards.append({
                "id": "primary_total", "label": f"Total {val_title}", "value": self._format_currency(total_val),
                "raw_value": round(total_val, 2), "badge": "Key Metric", "badge_type": "primary", "icon": "dollar-sign"
            })
            cards.append({
                "id": "primary_avg", "label": f"Avg {val_title}", "value": self._format_currency(avg_val),
                "raw_value": round(avg_val, 2), "badge": "Average", "badge_type": "info", "icon": "trending-up"
            })

        # Record Count Card
        cards.append({
            "id": "total_records", "label": "Processed Org Records", "value": f"{len(df):,}",
            "raw_value": len(df), "badge": "Validated Data", "badge_type": "neutral", "icon": "file-text"
        })

        # MoM Growth Card
        if date_cols and primary_val_col:
            dcol = date_cols[0]
            try:
                temp_df = df.copy()
                temp_df['_dt'] = pd.to_datetime(temp_df[dcol], errors='coerce')
                temp_df = temp_df.dropna(subset=['_dt']).sort_values('_dt')
                if len(temp_df) > 1:
                    temp_df['_month'] = temp_df['_dt'].dt.to_period('M')
                    monthly = temp_df.groupby('_month')[primary_val_col].sum()
                    if len(monthly) >= 2:
                        last_m = float(monthly.iloc[-1])
                        prev_m = float(monthly.iloc[-2])
                        growth = ((last_m - prev_m) / prev_m * 100.0) if prev_m > 0 else 0
                        cards.append({
                            "id": "mom_growth", "label": "Period Trajectory", "value": f"{growth:+.1f}%",
                            "raw_value": round(growth, 2), "badge": "Org Performance",
                            "badge_type": "success" if growth >= 0 else "danger",
                            "icon": "arrow-up-right" if growth >= 0 else "arrow-down-right"
                        })
            except Exception:
                pass

        return cards

    def _generate_time_series(self, df: pd.DataFrame, numeric_cols: list, date_cols: list) -> dict:
        if not date_cols or not numeric_cols:
            return {}

        dcol = date_cols[0]
        val_col = next((c for c in numeric_cols if any(kw in c.lower() for kw in ['revenue', 'sales', 'amount', 'total', 'cost', 'mrr', 'salary'])), numeric_cols[0])

        try:
            temp_df = df.copy()
            temp_df['_dt'] = pd.to_datetime(temp_df[dcol], errors='coerce')
            temp_df = temp_df.dropna(subset=['_dt']).sort_values('_dt')
            temp_df['_month_str'] = temp_df['_dt'].dt.strftime('%Y-%m')

            monthly_agg = temp_df.groupby('_month_str')[val_col].sum().reset_index()
            return {
                "date_column": dcol, "value_column": val_col,
                "labels": monthly_agg['_month_str'].tolist(),
                "values": [round(float(v), 2) for v in monthly_agg[val_col].tolist()]
            }
        except Exception:
            return {}

    def _generate_dimensional_breakdowns(self, df: pd.DataFrame, numeric_cols: list) -> dict:
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        cat_cols = [c for c in cat_cols if not any(kw in c.lower() for kw in ['date', 'time', 'dt', 'id'])]

        val_col = next((c for c in numeric_cols if any(kw in c.lower() for kw in ['revenue', 'sales', 'amount', 'total', 'cost', 'mrr', 'salary'])), (numeric_cols[0] if numeric_cols else None))

        breakdowns = {}
        if not val_col or not cat_cols:
            return breakdowns

        for cat in cat_cols[:3]:
            if df[cat].nunique() <= 30:
                grouped = df.groupby(cat)[val_col].agg(['sum', 'count']).reset_index()
                grouped = grouped.sort_values(by='sum', ascending=False).head(10)
                
                total_sum = float(df[val_col].sum())
                items = []
                for _, row in grouped.iterrows():
                    v_sum = float(row['sum'])
                    share = (v_sum / total_sum * 100.0) if total_sum > 0 else 0
                    items.append({
                        "name": str(row[cat]), "value": round(v_sum, 2),
                        "formatted_value": self._format_currency(v_sum),
                        "count": int(row['count']), "share_pct": round(share, 1)
                    })
                
                breakdowns[cat] = {
                    "dimension": cat.replace('_', ' ').title(),
                    "items": items
                }

        return breakdowns

    def _generate_stats_summary(self, df: pd.DataFrame, numeric_cols: list) -> list:
        stats = []
        for col in numeric_cols:
            series = df[col].dropna()
            if len(series) > 0:
                stats.append({
                    "column": col.replace('_', ' ').title(),
                    "min": round(float(series.min()), 2),
                    "max": round(float(series.max()), 2),
                    "mean": round(float(series.mean()), 2),
                    "median": round(float(series.median()), 2),
                    "std": round(float(series.std()), 2) if len(series) > 1 else 0.0
                })
        return stats

    def _format_currency(self, val: float) -> str:
        if abs(val) >= 1_000_000:
            return f"${val / 1_000_000:.2f}M"
        elif abs(val) >= 1_000:
            return f"${val / 1_000:.1f}K"
        else:
            return f"${val:,.2f}"
