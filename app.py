import streamlit as st
import pandas as pd
import os
import io
import qrcode
from PIL import Image
from fpdf import FPDF

# Page setup
st.set_page_config(page_title="HR & Payroll ATS System", layout="wide")

# Ensure data folder exists
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

def save_df(df, path):
    df.to_csv(path, index=False)

def load_df(path, cols):
    if os.path.exists(path):
        return pd.read_csv(path)
    else:
        df = pd.DataFrame(columns=cols)
        df.to_csv(path, index=False)
        return df

# File paths
attendance_path = os.path.join(DATA_DIR, "attendance.csv")
leaves_path = os.path.join(DATA_DIR, "leaves.csv")
payslips_path = os.path.join(DATA_DIR, "payslips.csv")
cashflow_path = os.path.join(DATA_DIR, "cashflow.csv")
balance_path = os.path.join(DATA_DIR, "balance_sheet.csv")

# Sidebar
menu = st.sidebar.radio(
    "📋 Select Section",
    ["🏠 Dashboard", "💼 HR ATS (Automation)", "💰 Payroll ATS"]
)

# ------------------ HR ATS ------------------
if menu == "💼 HR ATS (Automation)":
    st.title("💼 HR ATS (Automation System)")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🔗 LinkedIn Job Post",
        "🧾 Monster Job Post",
        "💬 Hirect Job Post",
        "📅 Attendance Sheet",
        "📝 Leave Application",
        "🆔 Employee ID Card"
    ])

    # 1️⃣ LinkedIn Job Post
    with tab1:
        st.subheader("🔗 Create LinkedIn Job Post Format")
        role = st.text_input("Job Title / Role", key="linkedin_role")
        company = st.text_input("Company Name", key="linkedin_company")
        location = st.text_input("Job Location", key="linkedin_location")
        responsibilities = st.text_area("Key Responsibilities", key="linkedin_resp")
        requirements = st.text_area("Required Skills / Qualifications", key="linkedin_req")
        perks = st.text_area("Perks & Benefits", key="linkedin_perks")
        apply_link = st.text_input("Apply Link or Email", key="linkedin_link")

        if st.button("Generate LinkedIn Post", key="linkedin_btn"):
            post = f"""🚀 **We're Hiring! {role} at {company}** 🚀

📍 Location: {location}

💼 **Key Responsibilities:**
{responsibilities}

🎯 **Requirements:**
{requirements}

✨ **Perks & Benefits:**
{perks}

📩 Apply here: {apply_link}

#hiring #{role.replace(" ", "").lower()} #career #job #opportunity
"""
            st.text_area("Generated LinkedIn Post", post, height=300)

    # 2️⃣ Monster Job Post
    with tab2:
        st.subheader("🧾 Create Monster Job Post Format")
        title = st.text_input("Job Title", key="monster_title")
        exp = st.text_input("Experience Required", key="monster_exp")
        salary = st.text_input("Salary Range", key="monster_salary")
        desc = st.text_area("Job Description", key="monster_desc")
        skills = st.text_area("Skills Required", key="monster_skills")

        if st.button("Generate Monster Post", key="monster_btn"):
            post = f"""**Job Title:** {title}
**Experience:** {exp}
**Salary:** {salary}
**Description:** {desc}
**Skills:** {skills}

📩 Apply now on Monster or email your CV to careers@{title.lower().replace(' ', '')}.com
"""
            st.text_area("Generated Monster Post", post, height=300)

    # 3️⃣ Hirect Job Post
    with tab3:
        st.subheader("💬 Create Hirect Job Post Format")
        position = st.text_input("Position Title", key="hirect_position")
        comp = st.text_input("Company Name", key="hirect_company")
        type_ = st.selectbox("Job Type", ["Full-Time", "Part-Time", "Internship", "Contract"], key="hirect_type")
        salary_range = st.text_input("Offered Salary", key="hirect_salary")
        job_summary = st.text_area("Job Summary", key="hirect_summary")
        requirements_ = st.text_area("Job Requirements", key="hirect_requirements")

        if st.button("Generate Hirect Post", key="hirect_btn"):
            post = f"""📢 Hiring Alert!

🏢 Company: {comp}
💼 Position: {position}
📋 Type: {type_}
💰 Salary: {salary_range}

📝 Job Summary:
{job_summary}

✅ Requirements:
{requirements_}

Apply directly on Hirect app. #Hiring #JobOpportunity #Hirect
"""
            st.text_area("Generated Hirect Post", post, height=300)

    # 4️⃣ Attendance Sheet
    with tab4:
        st.subheader("📅 Employees Attendance Sheet")
        att = load_df(attendance_path, ["EmployeeID", "Name", "Date", "Status"])
        st.dataframe(att)
        emp_id = st.text_input("Employee ID", key="att_id")
        name = st.text_input("Employee Name", key="att_name")
        date = st.date_input("Date", key="att_date")
        status = st.selectbox("Status", ["Present", "Absent", "Leave"], key="att_status")
        if st.button("Add Attendance", key="att_btn"):
            new = pd.DataFrame([[emp_id, name, date, status]], columns=att.columns)
            att = pd.concat([att, new], ignore_index=True)
            save_df(att, attendance_path)
            st.success("✅ Attendance record added!")

    # 5️⃣ Leave Application
    with tab5:
        st.subheader("📝 Leave Application")
        leaves = load_df(leaves_path, ["EmployeeID", "Name", "FromDate", "ToDate", "Reason", "Status"])
        st.dataframe(leaves)
        emp_id = st.text_input("Employee ID", key="leave_id")
        emp_name = st.text_input("Employee Name", key="leave_name")
        from_date = st.date_input("From Date", key="leave_from")
        to_date = st.date_input("To Date", key="leave_to")
        reason = st.text_area("Reason for Leave", key="leave_reason")
        if st.button("Submit Leave", key="leave_btn"):
            new = pd.DataFrame([[emp_id, emp_name, from_date, to_date, reason, "Pending"]], columns=leaves.columns)
            leaves = pd.concat([leaves, new], ignore_index=True)
            save_df(leaves, leaves_path)
            st.success("✅ Leave request submitted!")

    # 6️⃣ Employee ID Card + QR
    with tab6:
        st.subheader("🆔 Generate Employee ID Card with BGV QR Code")
        emp_id = st.text_input("Employee ID", key="id_id")
        emp_name = st.text_input("Employee Name", key="id_name")
        dept = st.text_input("Department", key="id_dept")
        role = st.text_input("Role", key="id_role")

        if st.button("Generate ID Card", key="id_btn"):
            qr_data = f"BGV Info:\nID: {emp_id}\nName: {emp_name}\nDepartment: {dept}\nRole: {role}"
            qr = qrcode.make(qr_data)
            buf = io.BytesIO()
            qr.save(buf)
            buf.seek(0)
            st.image(buf, caption="BGV QR Code", width=150)
            st.markdown(f"""
                ### 🆔 {emp_name}
                **Employee ID:** {emp_id}  
                **Department:** {dept}  
                **Role:** {role}
            """)

# ------------------ PAYROLL ATS ------------------
elif menu == "💰 Payroll ATS":
    st.title("💰 Payroll ATS")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Pay Slip Generator",
        "💵 Cash Flow Report",
        "📊 Balance Sheet Report",
        "🤝 Stakeholder Profit Distribution"
    ])

    # 1️⃣ Pay Slip
    with tab1:
        pays = load_df(payslips_path, ["EmployeeID", "Name", "BasicSalary", "Allowance", "Leaves", "Month", "NetPay"])
        st.dataframe(pays)
        emp_id = st.text_input("Employee ID", key="pay_id")
        emp_name = st.text_input("Employee Name", key="pay_name")
        basic = st.number_input("Basic Salary", 0, key="pay_basic")
        allowance = st.number_input("Allowance", 0, key="pay_allowance")
        leaves = st.number_input("Leaves Taken", 0, key="pay_leaves")
        month = st.text_input("Month (e.g. Nov-25)", key="pay_month")
        if st.button("Generate Payslip", key="pay_btn"):
            unpaid_ded = leaves * 500
            net = basic + allowance - unpaid_ded
            pays = pd.concat([pays, pd.DataFrame([[emp_id, emp_name, basic, allowance, leaves, month, net]], columns=pays.columns)], ignore_index=True)
            save_df(pays, payslips_path)

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", "B", 16)
            pdf.cell(0, 10, f"Payslip - {month}", ln=1, align="C")
            pdf.set_font("Arial", "", 12)
            pdf.multi_cell(0, 8, f"Employee: {emp_name} (ID: {emp_id})\nBasic: ₹{basic}\nAllowance: ₹{allowance}\nLeaves: {leaves}\nDeduction: ₹{unpaid_ded}\nNet Pay: ₹{net}")
            pdf.output("payslip.pdf")
            st.success("✅ Payslip generated as payslip.pdf")

    # 2️⃣ Cash Flow
    with tab2:
        cash = load_df(cashflow_path, ["Branch", "Date", "Amount", "Type"])
        st.dataframe(cash)
        branch = st.selectbox("Branch", ["Chennai Head Office", "Aurangabad Franchise"], key="cash_branch")
        date = st.date_input("Date", key="cash_date")
        amount = st.number_input("Amount", 0, key="cash_amt")
        typ = st.selectbox("Type", ["Inflow", "Outflow"], key="cash_type")
        if st.button("Add Cash Flow", key="cash_btn"):
            new = pd.DataFrame([[branch, date, amount, typ]], columns=cash.columns)
            cash = pd.concat([cash, new], ignore_index=True)
            save_df(cash, cashflow_path)
            st.success("✅ Cash flow record added!")

    # 3️⃣ Balance Sheet
    with tab3:
        bal = load_df(balance_path, ["Branch", "Assets", "Liabilities", "Profit"])
        st.dataframe(bal)
        branch = st.selectbox("Branch", ["Chennai", "Aurangabad"], key="bal_branch")
        assets = st.number_input("Assets", 0, key="bal_assets")
        liabilities = st.number_input("Liabilities", 0, key="bal_liab")
        profit = assets - liabilities
        if st.button("Add Balance Sheet Entry", key="bal_btn"):
            new = pd.DataFrame([[branch, assets, liabilities, profit]], columns=bal.columns)
            bal = pd.concat([bal, new], ignore_index=True)
            save_df(bal, balance_path)
            st.success("✅ Balance sheet entry added!")

    # 4️⃣ Stakeholder Profit Distribution
    with tab4:
        st.subheader("🤝 Profit Distribution")
        total_profit = st.number_input("Total Profit", 0, key="dist_profit")
        s1 = st.text_input("Stakeholder 1 Name", key="dist_s1")
        s1p = st.number_input("Stakeholder 1 %", 0, 100, key="dist_s1p")
        s2 = st.text_input("Stakeholder 2 Name", key="dist_s2")
        s2p = st.number_input("Stakeholder 2 %", 0, 100, key="dist_s2p")
        if st.button("Calculate Distribution", key="dist_btn"):
            st.write(f"{s1} → ₹{(total_profit * s1p) / 100}")
            st.write(f"{s2} → ₹{(total_profit * s2p) / 100}")
            st.success("✅ Distribution calculated!")

# ------------------ Dashboard ------------------
elif menu == "🏠 Dashboard":
    st.title("🏠 HR & Payroll Dashboard")
    st.info("Use the sidebar to navigate between HR ATS and Payroll ATS modules.")
