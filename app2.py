import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

DATABASE = Path(__file__).with_name("school_data.json")
DEFAULT_DATA = {"student": [], "teacher": []}


# ---------- Persistence ----------
def load_data() -> dict[str, list[dict[str, Any]]]:
    if not DATABASE.exists():
        return {"student": [], "teacher": []}
    try:
        with DATABASE.open("r", encoding="utf-8") as file:
            raw = json.load(file)
        return {
            "student": raw.get("student", []),
            "teacher": raw.get("teacher", []),
        }
    except (json.JSONDecodeError, OSError):
        return {"student": [], "teacher": []}


def save_data(data: dict[str, list[dict[str, Any]]]) -> None:
    with DATABASE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


if "data" not in st.session_state:
    st.session_state.data = load_data()


def is_valid_email(email: str) -> bool:
    return "@" in email and "." in email.rsplit("@", 1)[-1]


def flash(message: str, kind: str = "success") -> None:
    if kind == "error":
        st.error(message)
    elif kind == "warning":
        st.warning(message)
    else:
        st.success(message)


# ---------- Page setup ----------
st.set_page_config(
    page_title="CampusCore | School Manager",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
      :root { --ink:#14213d; --muted:#6b7280; --line:#e7eaf0; --blue:#2563eb; --mint:#d9f7ed; --peach:#fff1e6; }
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      h1, h2, h3 { font-family: 'Space Grotesk', sans-serif; color: var(--ink); }
      .block-container { padding-top: 2rem; max-width: 1200px; }
      [data-testid="stSidebar"] { background: #111d38; }
      [data-testid="stSidebar"] * { color: #eef3ff !important; }
      [data-testid="stSidebar"] .stRadio label { padding: .35rem 0; }
      .eyebrow { color:#2563eb; font-weight:700; letter-spacing:.12em; text-transform:uppercase; font-size:.75rem; }
      .hero { background: linear-gradient(135deg,#eef5ff 0%,#f8fbff 60%,#e5faf2 100%); border:1px solid #dce9ff; border-radius:24px; padding:28px 32px; margin-bottom:24px; }
      .hero h1 { margin:.25rem 0 .5rem; font-size:2.2rem; }
      .hero p { color:#506079; font-size:1.02rem; margin:0; }
      .metric-card { border:1px solid var(--line); border-radius:18px; padding:18px 20px; background:#fff; box-shadow:0 5px 20px rgba(20,33,61,.04); }
      .metric-label { color:var(--muted); font-size:.82rem; font-weight:600; }
      .metric-value { color:var(--ink); font-family:'Space Grotesk'; font-size:2rem; font-weight:700; margin-top:6px; }
      .section-title { margin-top:1.5rem; margin-bottom:.75rem; }
      div[data-testid="stForm"] { border:1px solid var(--line); border-radius:18px; padding:20px; background:#fff; }
      .hint { color:var(--muted); font-size:.9rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## 🎓 CampusCore")
    st.caption("Simple school records, made clear.")
    st.divider()
    page = st.radio(
        "Workspace",
        ["Overview", "Students", "Teachers", "Record grades", "Student details"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"Data file: {DATABASE.name}")
    if st.button("Reload saved data", use_container_width=True):
        st.session_state.data = load_data()
        st.rerun()

students = st.session_state.data["student"]
teachers = st.session_state.data["teacher"]

# ---------- Overview ----------
if page == "Overview":
    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">School administration</div>
          <h1>Everything your campus needs, in one place.</h1>
          <p>Register people, keep grades organized, and find student or teacher details without the command line.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    metrics = [("Students", len(students)), ("Teachers", len(teachers)), ("Grade records", sum(len(s.get("grade", {})) for s in students)), ("Average mark", "—")]
    all_marks = [mark for s in students for mark in s.get("grade", {}).values()]
    if all_marks:
        metrics[-1] = ("Average mark", f"{sum(all_marks) / len(all_marks):.1f}")
    for col, (label, value) in zip(cols, metrics):
        col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

    st.markdown("## Quick actions", unsafe_allow_html=True)
    action_cols = st.columns(3)
    with action_cols[0]:
        st.info("**Register a student**\n\nAdd a learner with contact details and a unique roll number.")
    with action_cols[1]:
        st.info("**Register a teacher**\n\nKeep teaching assignments and employee IDs together.")
    with action_cols[2]:
        st.info("**Record grades**\n\nAdd subject marks and see averages update instantly.")

# ---------- Students ----------
elif page == "Students":
    st.markdown('<div class="eyebrow">People directory</div>', unsafe_allow_html=True)
    st.title("Students")
    st.caption("Register and browse all students stored in your school data file.")
    with st.expander("＋ Register a new student", expanded=not students):
        with st.form("student_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name = c1.text_input("Full name")
            age = c1.number_input("Age", min_value=3, max_value=100, step=1, value=15)
            roll_no = c2.number_input("Roll number", min_value=1, step=1, value=1)
            email = c2.text_input("Email address")
            submitted = st.form_submit_button("Register student", type="primary", use_container_width=True)
            if submitted:
                if not name.strip() or not email.strip():
                    flash("Please enter the student's name and email.", "error")
                elif not is_valid_email(email.strip()):
                    flash("Please enter a valid email address.", "error")
                elif any(s.get("roll_no") == roll_no for s in students):
                    flash("That roll number is already registered.", "error")
                else:
                    students.append({"name": name.strip(), "age": age, "roll_no": roll_no, "email": email.strip(), "grade": {}})
                    save_data(st.session_state.data)
                    flash(f"{name.strip()} was registered successfully.")
                    st.rerun()

    query = st.text_input("Search students", placeholder="Search by name, email, or roll number")
    filtered = [s for s in students if not query or query.lower() in str(s).lower()]
    if filtered:
        rows = [{"Name": s["name"], "Roll no.": s["roll_no"], "Age": s["age"], "Email": s["email"], "Subjects": len(s.get("grade", {}))} for s in filtered]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No students found yet. Use the registration form above to add the first one.")

# ---------- Teachers ----------
elif page == "Teachers":
    st.markdown('<div class="eyebrow">People directory</div>', unsafe_allow_html=True)
    st.title("Teachers")
    st.caption("Manage teacher profiles and subject assignments.")
    with st.expander("＋ Register a new teacher", expanded=not teachers):
        with st.form("teacher_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name = c1.text_input("Full name")
            age = c1.number_input("Age", min_value=18, max_value=100, step=1, value=30)
            emp_id = c2.number_input("Employee ID", min_value=1, step=1, value=1001)
            subject = c2.text_input("Primary subject")
            email = st.text_input("Email address")
            submitted = st.form_submit_button("Register teacher", type="primary", use_container_width=True)
            if submitted:
                if not name.strip() or not subject.strip() or not email.strip():
                    flash("Please complete all teacher fields.", "error")
                elif not is_valid_email(email.strip()):
                    flash("Please enter a valid email address.", "error")
                elif any(t.get("emp_id") == emp_id for t in teachers):
                    flash("That employee ID is already registered.", "error")
                else:
                    teachers.append({"name": name.strip(), "age": age, "emp_id": emp_id, "email": email.strip(), "subject": subject.strip()})
                    save_data(st.session_state.data)
                    flash(f"{name.strip()} was registered successfully.")
                    st.rerun()

    query = st.text_input("Search teachers", placeholder="Search by name, subject, email, or employee ID")
    filtered = [t for t in teachers if not query or query.lower() in str(t).lower()]
    if filtered:
        rows = [{"Name": t["name"], "Employee ID": t["emp_id"], "Age": t["age"], "Subject": t["subject"], "Email": t["email"]} for t in filtered]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No teachers found yet. Use the registration form above to add the first one.")

# ---------- Grade entry ----------
elif page == "Record grades":
    st.markdown('<div class="eyebrow">Academic records</div>', unsafe_allow_html=True)
    st.title("Record grades")
    st.caption("Add or update a subject mark for any registered student.")
    if not students:
        st.warning("Register a student before recording grades.")
    else:
        with st.form("grade_form", clear_on_submit=True):
            student_options = {f"{s['name']} · Roll {s['roll_no']}": s["roll_no"] for s in students}
            selected_label = st.selectbox("Student", list(student_options))
            c1, c2 = st.columns(2)
            subject = c1.text_input("Subject", placeholder="Mathematics")
            marks = c2.number_input("Marks", min_value=0.0, max_value=100.0, step=0.5)
            submitted = st.form_submit_button("Save grade", type="primary", use_container_width=True)
            if submitted:
                if not subject.strip():
                    flash("Please enter a subject.", "error")
                else:
                    selected = next(s for s in students if s["roll_no"] == student_options[selected_label])
                    selected.setdefault("grade", {})[subject.strip()] = marks
                    save_data(st.session_state.data)
                    flash(f"{subject.strip()} grade saved for {selected['name']}.")
                    st.rerun()
        st.markdown("## Gradebook")
        grade_rows = []
        for student in students:
            marks_list = list(student.get("grade", {}).values())
            grade_rows.append({"Student": student["name"], "Roll no.": student["roll_no"], "Subjects": len(marks_list), "Average": round(sum(marks_list) / len(marks_list), 1) if marks_list else "—"})
        st.dataframe(pd.DataFrame(grade_rows), use_container_width=True, hide_index=True)

# ---------- Student details ----------
else:
    st.markdown('<div class="eyebrow">Student profile</div>', unsafe_allow_html=True)
    st.title("Student details")
    st.caption("Select a student to view contact information, grades, and average performance.")
    if not students:
        st.info("No student profiles are available yet.")
    else:
        options = {f"{s['name']} · Roll {s['roll_no']}": s for s in students}
        selected = options[st.selectbox("Choose a student", list(options))]
        marks = selected.get("grade", {})
        average = sum(marks.values()) / len(marks) if marks else 0
        c1, c2, c3 = st.columns(3)
        c1.metric("Roll number", selected["roll_no"])
        c2.metric("Subjects", len(marks))
        c3.metric("Average mark", f"{average:.1f}" if marks else "—")
        st.markdown("## Profile")
        st.write(f"**Name:** {selected['name']}  \n**Age:** {selected['age']}  \n**Email:** {selected['email']}")
        st.markdown("## Grades")
        if marks:
            st.dataframe(pd.DataFrame([{"Subject": subject, "Marks": score} for subject, score in marks.items()]), use_container_width=True, hide_index=True)
        else:
            st.info("No grades recorded for this student yet.")
