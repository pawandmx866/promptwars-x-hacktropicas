import pandas as pd
import numpy as np
import re
from datetime import datetime

class DataCleaningEngine:
    """
    Automated Data Cleaning Engine for raw Excel/CSV spreadsheets.
    Performs header normalization, data type conversion, currency parsing,
    date standardization, missing value imputation, deduplication, and outlier detection.
    Generates a step-by-step structured audit log.
    """
    def __init__(self):
        self.audit_log = []

    def log_action(self, category, title, description, severity="info", affected_count=0):
        self.audit_log.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "category": category,
            "title": title,
            "description": description,
            "severity": severity,  # info, warning, success
            "affected_count": int(affected_count) if affected_count is not None else 0
        })

    def clean_dataframe(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list]:
        """
        Executes end-to-end cleaning pipeline on input DataFrame.
        Returns (cleaned_df, audit_log).
        """
        self.audit_log = []
        original_rows, original_cols = df.shape

        self.log_action(
            "Ingestion", 
            "File Ingested", 
            f"Successfully loaded raw dataset containing {original_rows} rows and {original_cols} columns.",
            "info"
        )

        df = df.copy()

        # Step 1: Standardize Column Headers
        df = self._standardize_headers(df)

        # Step 2: Remove Empty Rows and Columns
        df = self._remove_empty_rows_cols(df)

        # Step 3: Trim Whitespace & Clean String Values
        df = self._clean_strings_and_currency(df)

        # Step 4: Standardize Date Columns
        df = self._standardize_dates(df)

        # Step 5: Handle Missing Values
        df = self._impute_missing_values(df)

        # Step 6: Deduplicate Rows
        df = self._remove_duplicates(df)

        # Step 7: Detect Outliers
        self._detect_outliers(df)

        final_rows, final_cols = df.shape
        self.log_action(
            "Summary", 
            "Pipeline Complete", 
            f"Cleaning finished. Final dataset: {final_rows} rows, {final_cols} columns ({original_rows - final_rows} rows cleaned/removed).",
            "success"
        )

        return df, self.audit_log

    def _standardize_headers(self, df: pd.DataFrame) -> pd.DataFrame:
        old_headers = list(df.columns)
        new_headers = []

        for h in old_headers:
            h_str = str(h).strip()
            # Remove special characters except spaces/underscores
            h_clean = re.sub(r'[^\w\s-]', '', h_str)
            # Convert spaces/hyphens to underscore and lowercase
            h_clean = re.sub(r'[\s-]+', '_', h_clean).lower().strip('_')
            if not h_clean:
                h_clean = "unnamed_column"
            new_headers.append(h_clean)

        # Ensure unique column names
        seen = {}
        unique_headers = []
        for h in new_headers:
            if h in seen:
                seen[h] += 1
                unique_headers.append(f"{h}_{seen[h]}")
            else:
                seen[h] = 0
                unique_headers.append(h)

        df.columns = unique_headers

        renamed_count = sum(1 for old, new in zip(old_headers, unique_headers) if str(old) != new)
        if renamed_count > 0:
            self.log_action(
                "Header Normalization",
                "Standardized Headers",
                f"Converted {renamed_count} column headers to snake_case format.",
                "info",
                affected_count=renamed_count
            )
        return df

    def _remove_empty_rows_cols(self, df: pd.DataFrame) -> pd.DataFrame:
        initial_rows = len(df)
        initial_cols = len(df.columns)

        # Drop entirely empty rows
        df = df.dropna(how='all')
        rows_dropped = initial_rows - len(df)

        # Drop entirely empty columns
        df = df.dropna(how='all', axis=1)
        cols_dropped = initial_cols - len(df.columns)

        if rows_dropped > 0 or cols_dropped > 0:
            self.log_action(
                "Structure Cleanup",
                "Removed Blank Rows/Cols",
                f"Dropped {rows_dropped} completely blank rows and {cols_dropped} completely empty columns.",
                "warning",
                affected_count=rows_dropped + cols_dropped
            )
        return df

    def _clean_strings_and_currency(self, df: pd.DataFrame) -> pd.DataFrame:
        for col in df.columns:
            if df[col].dtype == 'object':
                # Strip leading/trailing whitespace
                series_str = df[col].astype(str).str.strip()
                
                # Check if column represents numeric/currency values (e.g. $1,250.00, €450, 15%)
                sample_non_null = series_str[series_str.notna() & (series_str != 'nan') & (series_str != '')]
                
                if len(sample_non_null) > 0:
                    currency_pattern = re.compile(r'^\s*[\$€₹£]?\s*-?\s*[\d,]+(?:\.\d+)?\s*%?\s*$')
                    match_ratio = sample_non_null.apply(lambda x: bool(currency_pattern.match(str(x)))).mean()

                    if match_ratio > 0.6:
                        # Clean currency / percentage strings to numeric floats
                        cleaned_series = series_str.apply(self._parse_numeric_str)
                        if cleaned_series.notna().sum() > 0:
                            df[col] = cleaned_series
                            self.log_action(
                                "Type Conversion",
                                f"Parsed Numeric Column '{col}'",
                                f"Converted currency/formatted string values in '{col}' to numeric float format.",
                                "info",
                                affected_count=cleaned_series.notna().sum()
                            )
                    else:
                        # Replace string 'nan', 'null', 'None' with actual NaNs
                        df[col] = df[col].apply(lambda x: np.nan if str(x).strip().lower() in ['nan', 'null', 'none', 'n/a', 'na', ''] else str(x).strip())
        return df

    def _parse_numeric_str(self, val):
        if pd.isna(val) or str(val).strip().lower() in ['nan', 'null', 'none', 'n/a', 'na', '']:
            return np.nan
        s = str(val).strip()
        is_pct = '%' in s
        # Remove currency symbols and commas
        s_clean = re.sub(r'[\$€₹£,\s%]', '', s)
        try:
            num = float(s_clean)
            return num / 100.0 if is_pct else num
        except ValueError:
            return np.nan

    def _standardize_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        date_keywords = ['date', 'time', 'dt', 'created', 'updated', 'day', 'month', 'year']
        for col in df.columns:
            # Check if column name suggests date or contains date strings
            col_name_match = any(kw in col.lower() for kw in date_keywords)
            
            if df[col].dtype == 'object' or col_name_match or pd.api.types.is_datetime64_any_dtype(df[col]):
                if not pd.api.types.is_datetime64_any_dtype(df[col]):
                    # Attempt date parsing
                    parsed = pd.to_datetime(df[col], errors='coerce', format='mixed')
                    success_rate = parsed.notna().sum() / len(df)
                    
                    if success_rate > 0.5:
                        df[col] = parsed.dt.strftime('%Y-%m-%d')
                        self.log_action(
                            "Date Standardization",
                            f"Standardized Dates in '{col}'",
                            f"Converted {parsed.notna().sum()} date entries in '{col}' to ISO format (YYYY-MM-DD).",
                            "info",
                            affected_count=parsed.notna().sum()
                        )
                else:
                    df[col] = df[col].dt.strftime('%Y-%m-%d')
        return df

    def _impute_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        for col in df.columns:
            missing_count = df[col].isna().sum()
            if missing_count > 0:
                if pd.api.types.is_numeric_dtype(df[col]):
                    median_val = df[col].median()
                    if pd.isna(median_val):
                        median_val = 0
                    else:
                        median_val = round(float(median_val), 2)
                    df[col] = df[col].fillna(median_val)
                    self.log_action(
                        "Missing Data Imputation",
                        f"Imputed Numeric Column '{col}'",
                        f"Filled {missing_count} missing numeric values in '{col}' using column median ({median_val}).",
                        "warning",
                        affected_count=missing_count
                    )
                else:
                    mode_vals = df[col].mode()
                    fill_val = mode_vals.iloc[0] if len(mode_vals) > 0 and str(mode_vals.iloc[0]) != 'nan' else "Unspecified"
                    df[col] = df[col].fillna(fill_val)
                    self.log_action(
                        "Missing Data Imputation",
                        f"Imputed Categorical Column '{col}'",
                        f"Filled {missing_count} missing values in '{col}' with default value '{fill_val}'.",
                        "warning",
                        affected_count=missing_count
                    )
        return df

    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        dup_count = df.duplicated().sum()
        if dup_count > 0:
            df = df.drop_duplicates().reset_index(drop=True)
            self.log_action(
                "Deduplication",
                "Removed Duplicate Rows",
                f"Identified and purged {dup_count} exact duplicate rows.",
                "warning",
                affected_count=dup_count
            )
        return df

    def _detect_outliers(self, df: pd.DataFrame):
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]) and df[col].nunique() > 5:
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                if iqr > 0:
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                    outlier_count = len(outliers)
                    if outlier_count > 0:
                        self.log_action(
                            "Anomaly Detection",
                            f"Outliers Detected in '{col}'",
                            f"Identified {outlier_count} statistical outlier values in '{col}' outside IQR bounds [{lower_bound:.2f}, {upper_bound:.2f}].",
                            "warning",
                            affected_count=outlier_count
                        )
