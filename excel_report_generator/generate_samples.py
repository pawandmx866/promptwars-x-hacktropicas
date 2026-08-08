import pandas as pd
import numpy as np
import os
import random

def create_sample_files():
    target_dir = os.path.join(os.path.dirname(__file__), 'data', 'samples')
    os.makedirs(target_dir, exist_ok=True)

    print(f"Generating realistic messy organization sample datasets in: {target_dir}")

    # 1. Sales & Revenue Org Dataset
    categories = ['Enterprise Software', 'Cloud Analytics', 'Hardware & Servers', 'Cybersecurity Suite', 'Consulting Services']
    regions = ['North America', 'EMEA', 'Asia Pacific', 'LATAM']
    segments = ['Corporate', 'SMB', 'Enterprise', 'Government']
    dates_pool = ['2026-01-10', '01/15/2026', '2026-02-01', '14-Feb-2026', '2026-03-10', '03/22/2026', '2026-04-05', '18-Apr-2026', '2026-05-12', '06/01/2026', None]

    sales_rows = []
    for i in range(1, 151):
        cat = random.choice(categories)
        reg = random.choice(regions)
        seg = random.choice(segments)
        dt = random.choice(dates_pool)
        qty = random.randint(1, 25)
        unit_price = round(random.uniform(250.0, 4500.0), 2)
        rev = round(qty * unit_price, 2)
        profit = round(rev * random.uniform(0.12, 0.45), 2)

        rev_str = f" ${rev:,.2f} " if random.random() > 0.1 else (None if random.random() > 0.5 else str(rev))
        unit_price_str = f"${unit_price:,.2f}" if random.random() > 0.1 else str(unit_price)

        sales_rows.append({
            " Order ID # ": f"ORD-2026-{1000 + i}",
            " Order Date ": dt,
            " Product Category! ": cat if random.random() > 0.05 else None,
            " Region ": reg,
            " Customer Segment ": seg,
            " Unit Price ($) ": unit_price_str,
            " Quantity Ordered ": qty if random.random() > 0.05 else None,
            " Total Revenue ($) ": rev_str,
            " Net Profit ($) ": profit
        })
    sales_rows.append(sales_rows[5].copy())
    df_sales = pd.DataFrame(sales_rows)
    df_sales.to_excel(os.path.join(target_dir, 'sales_revenue_messy.xlsx'), index=False)

    # 2. HR & Talent Org Dataset
    depts = ['Engineering', 'Product Management', 'Sales & Marketing', 'Customer Success', 'Finance & HR']
    names = ['Alex Mercer', 'Sarah Jenkins', 'David Chen', 'Elena Rostova', 'Marcus Vance', 'Priya Patel', 'James O\'Connor', 'Linda Zhao', 'Carlos Mendez']
    hr_rows = []
    for i in range(1, 101):
        emp_id = f"EMP-{500 + i}"
        name = random.choice(names) + f" {i}"
        dept = random.choice(depts)
        hire_dt = random.choice(['2021-03-15', '06/12/2022', '2023-01-10', '19-Nov-2024', '2025-05-01', None])
        salary = round(random.uniform(55000, 185000), 2)
        sal_str = f" $ {salary:,.2f} " if random.random() > 0.1 else str(salary)
        tenure = round(random.uniform(0.5, 8.0), 1)
        score = round(random.uniform(3.0, 5.0), 2) if random.random() > 0.08 else None

        hr_rows.append({
            " Employee ID ": emp_id,
            " Full Name ": name,
            " Department Name ": dept if random.random() > 0.05 else None,
            " Hire Date ": hire_dt,
            " Monthly Salary ($) ": sal_str,
            " Tenure (Years) ": tenure,
            " Performance Rating (1-5) ": score
        })
    hr_rows.append(hr_rows[3].copy())
    df_hr = pd.DataFrame(hr_rows)
    df_hr.to_excel(os.path.join(target_dir, 'hr_talent_messy.xlsx'), index=False)

    # 3. Financial Ledger Org Dataset
    acc_types = ['Operating Expense', 'Client Invoice', 'Software Licensing', 'Payroll Settlement', 'Vendor Payment']
    fin_rows = []
    for i in range(1, 121):
        tx_id = f"TXN-8800-{i}"
        dt = random.choice(['2026-01-05', '02/10/2026', '2026-03-18', '04/02/2026', '15-May-2026', None])
        acc = random.choice(acc_types)
        debit = round(random.uniform(1500, 45000), 2) if random.random() > 0.3 else 0.0
        credit = round(random.uniform(1500, 60000), 2) if debit == 0.0 else 0.0
        status = random.choice(['Cleared', 'Pending', 'Under Review', None])

        fin_rows.append({
            " Transaction ID ": tx_id,
            " Trans Date ": dt,
            " Account Type ": acc,
            " Debit Amount ($) ": f" ${debit:,.2f} " if debit > 0 else "$0.00",
            " Credit Amount ($) ": f" ${credit:,.2f} " if credit > 0 else "$0.00",
            " Settlement Status ": status
        })
    df_fin = pd.DataFrame(fin_rows)
    df_fin.to_excel(os.path.join(target_dir, 'finance_ledger_messy.xlsx'), index=False)

    # 4. Healthcare & Hospital Admin Org Dataset
    hospital_depts = ['Cardiology', 'Emergency Care', 'Orthopedics', 'Neurology', 'Pediatrics', 'Oncology']
    hc_rows = []
    for i in range(1, 115):
        pid = f"PAT-900-{i}"
        dept = random.choice(hospital_depts)
        adm_dt = random.choice(['2026-01-12', '02/05/2026', '2026-03-14', '22-Apr-2026', None])
        days = random.randint(1, 18)
        cost = round(days * random.uniform(1200, 3800), 2)
        status = random.choice(['Discharged', 'Admitted', 'Outpatient', 'Transferred', None])

        hc_rows.append({
            " Patient ID ": pid,
            " Hospital Wing / Department ": dept if random.random() > 0.05 else None,
            " Admission Date ": adm_dt,
            " Length of Stay (Days) ": days,
            " Total Treatment Cost ($) ": f" ${cost:,.2f} ",
            " Insurance Covered ($) ": f" ${cost * random.uniform(0.6, 0.9):,.2f} ",
            " Discharge Status ": status
        })
    df_hc = pd.DataFrame(hc_rows)
    df_hc.to_excel(os.path.join(target_dir, 'healthcare_admin_messy.xlsx'), index=False)

    # 5. Retail & E-Commerce Org Dataset
    ec_cats = ['Consumer Electronics', 'Apparel & Fashion', 'Home & Kitchen', 'Beauty & Personal Care', 'Sports & Fitness']
    ec_rows = []
    for i in range(1, 140):
        oid = f"EC-770-{i}"
        cat = random.choice(ec_cats)
        dt = random.choice(['2026-01-08', '02/18/2026', '2026-03-05', '11-Apr-2026', None])
        cart_size = random.randint(1, 8)
        tot_val = round(random.uniform(45.0, 1250.0), 2)
        shipping = round(random.uniform(5.0, 35.0), 2)
        channel = random.choice(['Mobile App', 'Web Store', 'Marketplace', 'Social Shop'])

        ec_rows.append({
            " ECom Order ID ": oid,
            " Purchase Date ": dt,
            " Product Category ": cat,
            " Cart Items Count ": cart_size,
            " Order Total Value ($) ": f" ${tot_val:,.2f} ",
            " Shipping Cost ($) ": f" ${shipping:,.2f} ",
            " Sales Channel ": channel if random.random() > 0.05 else None
        })
    df_ec = pd.DataFrame(ec_rows)
    df_ec.to_excel(os.path.join(target_dir, 'retail_ecommerce_messy.xlsx'), index=False)

    # 6. SaaS & Tech Enterprise Org Dataset
    plans = ['Starter Tier', 'Professional Tier', 'Enterprise Scale', 'Custom Unlimited']
    saas_rows = []
    for i in range(1, 110):
        cid = f"CLI-550-{i}"
        plan = random.choice(plans)
        dt = random.choice(['2026-01-01', '02/01/2026', '2026-03-01', '04/01/2026', None])
        mrr = round(random.uniform(199.0, 4999.0), 2)
        ltv = round(mrr * random.uniform(12, 36), 2)
        nps = random.randint(6, 10) if random.random() > 0.1 else None
        churn_risk = random.choice(['Low', 'Medium', 'High', None])

        saas_rows.append({
            " Client Account ID ": cid,
            " Subscription Plan ": plan,
            " Renewal Date ": dt,
            " Monthly Recurring Revenue MRR ($) ": f" ${mrr:,.2f} ",
            " Estimated Customer LTV ($) ": f" ${ltv:,.2f} ",
            " NPS Satisfaction Score ": nps,
            " Churn Risk Level ": churn_risk
        })
    df_saas = pd.DataFrame(saas_rows)
    df_saas.to_excel(os.path.join(target_dir, 'saas_metrics_messy.xlsx'), index=False)

    print("Successfully created 6 organization domain sample datasets!")

if __name__ == '__main__':
    create_sample_files()
