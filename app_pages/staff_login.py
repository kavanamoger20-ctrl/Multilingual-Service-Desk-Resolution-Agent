"""Staff Login & Registration Portal page."""

from __future__ import annotations

from ui_components import render_role_auth_portal

render_role_auth_portal(
    role="Staff",
    departments=[
        "Administration",
        "Examination Cell",
        "Student Welfare",
        "Library",
        "Computer Science",
        "Electronics",
        "Mechanical",
        "Civil",
        "Commerce",
    ],
    email_placeholder="e.g., office.admin@alvas.edu",
    name_placeholder="e.g., Dr. Ramesh Rao",
)
