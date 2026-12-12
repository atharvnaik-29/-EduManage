
import streamlit as st
import json
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="EduManage | Information System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F5F7FB;
}

[data-testid="stSidebar"] {
    background: #17243A;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #17243A;
    margin-bottom: 4px;
}

.subtitle {
    color: #778397;
    font-size: 14px;
    margin-bottom: 28px;
}

.metric-card {
    background: white;
    padding: 23px;
    border-radius: 15px;
    border: 1px solid #E8ECF3;
    box-shadow: 0 3px 12px rgba(0,0,0,0.03);
}

.metric-label {
    color: #788397;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #17243A;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.section-title {
    color: #17243A;
    font-size: 20px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
}

div.stButton > button[kind="primary"] {
    background: #4169E1;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

div.stButton > button {
    border-radius: 9px;
}

[data-testid="stForm"] {
    background: white;
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #E8ECF3;
}

</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

DATABASE = "school_data.json"

def load_data():
    if Path(DATABASE).exists():
        try:
            with open(DATABASE, "r") as f:
                content = f.read()
                if content:
                    loaded = json.loads(content)
                    return {
                        "student": loaded.get("student", []),
                        "teacher": loaded.get("teacher", [])
                    }
        except (json.JSONDecodeError, OSError):
            st.error("Unable to read database file.")

    return {"student": [], "teacher": []}


data = load_data()


def save_data():
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


# ---------------- HELPERS ----------------

def valid_email(email):
    return "@" in email and "." in email.split("@")[-1]


def find_student(roll_no):
    return next(
        (s for s in data["student"] if s["roll_no"] == roll_no),
        None
    )


def find_teacher(emp_id):
    return next(
        (t for t in data["teacher"] if t["emp_id"] == emp_id),
        None
    )


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 🎓 EduManage")
    st.caption("INSTITUTION MANAGEMENT")

    st.divider()

    st.markdown("### MAIN MENU")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Register Student",
            "Register Teacher",
            "Manage Grades",
            "Student Records",
            "Teacher Records"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")
    st.success("Database Connected")

    st.caption("EduManage v1.0")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Dashboard Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Welcome back! Here is your institution summary.</div>',
        unsafe_allow_html=True
    )

    students = len(data["student"])
    teachers = len(data["teacher"])

    total_grades = sum(
        len(s.get("grade", {}))
        for s in data["student"]
    )

    average_marks = []

    for s in data["student"]:
        grades = s.get("grade", {})
        if grades:
            average_marks.append(
                sum(grades.values()) / len(grades)
            )

    overall_avg = (
        sum(average_marks) / len(average_marks)
        if average_marks else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("👨‍🎓", "Total Students", students),
        ("👨‍🏫", "Total Teachers", teachers),
        ("📚", "Grade Entries", total_grades),
        ("📊", "Class Average", f"{overall_avg:.1f}%")
    ]

    for col, (icon, label, value) in zip(
        [c1, c2, c3, c4], metrics
    ):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{icon} {label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Recent Students</div>',
        unsafe_allow_html=True
    )

    if data["student"]:
        recent = data["student"][-5:][::-1]

        st.dataframe(
            [
                {
                    "Name": s["name"],
                    "Roll Number": s["roll_no"],
                    "Age": s["age"],
                    "Email": s["email"],
                    "Subjects": len(s.get("grade", {}))
                }
                for s in recent
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No students registered yet.")

    st.markdown(
        '<div class="section-title">Quick Actions</div>',
        unsafe_allow_html=True
    )

    a, b, c = st.columns(3)

    with a:
        if st.button("➕ Register Student", use_container_width=True):
            st.session_state["page_action"] = "Register Student"
            st.rerun()

    with b:
        if st.button("👨‍🏫 Register Teacher", use_container_width=True):
            st.session_state["page_action"] = "Register Teacher"
            st.rerun()

    with c:
        if st.button("📊 Manage Grades", use_container_width=True):
            st.session_state["page_action"] = "Manage Grades"
            st.rerun()


# ---------------- STUDENT REGISTRATION ----------------

elif page == "Register Student":

    st.markdown('<div class="main-title">Student Registration</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="subtitle">Add a new student to the institution database.</div>',
                unsafe_allow_html=True)

    with st.form("student_form"):

        st.subheader("Personal Information")

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full Name")
            age = st.number_input("Age", min_value=1, max_value=100, step=1)

        with col2:
            roll_no = st.number_input("Roll Number", min_value=1, step=1)
            email = st.text_input("Email Address")

        submitted = st.form_submit_button(
            "Register Student",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if not name.strip() or not email.strip():
                st.error("Please fill all required fields.")

            elif not valid_email(email):
                st.error("Please enter a valid email.")

            elif find_student(int(roll_no)):
                st.error("Roll number already exists.")

            else:
                data["student"].append({
                    "name": name.strip(),
                    "age": int(age),
                    "roll_no": int(roll_no),
                    "email": email.strip(),
                    "grade": {}
                })

                save_data()
                st.success(f"Student {name} registered successfully!")


# ---------------- TEACHER REGISTRATION ----------------

elif page == "Register Teacher":

    st.markdown('<div class="main-title">Teacher Registration</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="subtitle">Add teaching staff information.</div>',
                unsafe_allow_html=True)

    with st.form("teacher_form"):

        st.subheader("Teacher Information")

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full Name")
            age = st.number_input("Age", min_value=18, max_value=100)

            subject = st.text_input("Teaching Subject")

        with col2:
            emp_id = st.number_input("Employee ID", min_value=1, step=1)
            email = st.text_input("Email Address")

        submitted = st.form_submit_button(
            "Register Teacher",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if not name.strip() or not email.strip() or not subject.strip():
                st.error("Please complete all fields.")

            elif not valid_email(email):
                st.error("Invalid email address.")

            elif find_teacher(int(emp_id)):
                st.error("Employee ID already exists.")

            else:
                data["teacher"].append({
                    "name": name.strip(),
                    "age": int(age),
                    "emp_id": int(emp_id),
                    "email": email.strip(),
                    "subject": subject.strip()
                })

                save_data()
                st.success(f"Teacher {name} registered successfully!")


# ---------------- MANAGE GRADES ----------------

elif page == "Manage Grades":

    st.markdown('<div class="main-title">Academic Management</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="subtitle">Add and manage student academic performance.</div>',
                unsafe_allow_html=True)

    if not data["student"]:
        st.warning("Register a student first.")

    else:

        with st.form("grades_form"):

            student_options = {
                f'{s["name"]} | Roll No: {s["roll_no"]}': s["roll_no"]
                for s in data["student"]
            }

            selected = st.selectbox(
                "Select Student",
                list(student_options.keys())
            )

            subject = st.text_input("Subject Name")

            marks = st.number_input(
                "Marks Obtained",
                min_value=0.0,
                max_value=100.0,
                step=0.5
            )

            submitted = st.form_submit_button(
                "Save Grades",
                type="primary",
                use_container_width=True
            )

            if submitted:

                if not subject.strip():
                    st.error("Enter a subject name.")

                else:
                    student = find_student(student_options[selected])

                    student["grade"][subject.strip()] = marks

                    save_data()
                    st.success("Student grades updated successfully!")

        st.markdown("### Existing Academic Records")

        for s in data["student"]:
            with st.expander(f'{s["name"]} | Roll No: {s["roll_no"]}'):

                grades = s.get("grade", {})

                if grades:
                    st.dataframe(
                        [
                            {"Subject": sub, "Marks": mark}
                            for sub, mark in grades.items()
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

                    avg = sum(grades.values()) / len(grades)
                    st.metric("Average Marks", f"{avg:.2f}%")
                else:
                    st.info("No grades available.")


# ---------------- STUDENT RECORDS ----------------

elif page == "Student Records":

    st.markdown('<div class="main-title">Student Directory</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="subtitle">View and search all registered students.</div>',
                unsafe_allow_html=True)

    search = st.text_input("🔍 Search by name or roll number")

    filtered = [
        s for s in data["student"]
        if search.lower() in s["name"].lower()
        or search.lower() in str(s["roll_no"])
    ]

    st.write(f"Total Records: {len(filtered)}")

    for s in filtered:

        with st.expander(f'👨‍🎓 {s["name"]} | Roll No: {s["roll_no"]}'):

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Age:**", s["age"])
                st.write("**Email:**", s["email"])

            with col2:
                grades = s.get("grade", {})
                avg = sum(grades.values()) / len(grades) if grades else 0

                st.write("**Average:**", f"{avg:.2f}%")
                st.write("**Subjects:**", len(grades))

            st.write("**Academic Performance**")

            if grades:
                st.dataframe(
                    [
                        {"Subject": sub, "Marks": marks}
                        for sub, marks in grades.items()
                    ],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No grades added.")

            if st.button(
                "Delete Student",
                key=f'delete_student_{s["roll_no"]}'
            ):
                data["student"].remove(s)
                save_data()
                st.rerun()


# ---------------- TEACHER RECORDS ----------------

elif page == "Teacher Records":

    st.markdown('<div class="main-title">Teacher Directory</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="subtitle">View and manage registered teaching staff.</div>',
                unsafe_allow_html=True)

    search = st.text_input("🔍 Search by name or employee ID")

    filtered = [
        t for t in data["teacher"]
        if search.lower() in t["name"].lower()
        or search.lower() in str(t["emp_id"])
    ]

    st.write(f"Total Records: {len(filtered)}")

    for t in filtered:

        with st.expander(f'👨‍🏫 {t["name"]} | ID: {t["emp_id"]}'):

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Age:**", t["age"])
                st.write("**Email:**", t["email"])

            with col2:
                st.write("**Subject:**", t["subject"])
                st.write("**Employee ID:**", t["emp_id"])

            if st.button(
                "Delete Teacher",
                key=f'delete_teacher_{t["emp_id"]}'
            ):
                data["teacher"].remove(t)
                save_data()
                st.rerun()
