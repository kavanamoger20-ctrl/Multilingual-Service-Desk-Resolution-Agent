"""Student Login & Registration Portal page."""

from __future__ import annotations

from ui_components import render_role_auth_portal

render_role_auth_portal(
    role="Student",
    departments=[
        "Computer Science",
        "Electronics",
        "Mechanical",
        "Civil",
        "Commerce",
    ],
    email_placeholder="e.g., kiran.cs@alvas.edu",
    name_placeholder="e.g., Kiran Kumar",
)
