"""User lookups, visitor creation, and authentication."""
from werkzeug.security import check_password_hash, generate_password_hash

from models import fetch_records, insert_record

ROLE_OFFICER = "Security Officer"
ROLE_VISITOR = "Visitor"


def get_user_by_email(email):
    return fetch_records(
        "SELECT id, name, email, password, mobile_number, role FROM users "
        "WHERE LOWER(email) = LOWER(:email) LIMIT 1",
        {"email": email},
        fetch_one=True,
    )


def create_visitor(name, email, password, mobile_number):
    return insert_record(
        "INSERT INTO users (name, email, password, mobile_number, role) "
        "VALUES (:name, :email, :password, :mobile_number, :role)",
        {
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
            "mobile_number": mobile_number,
            "role": ROLE_VISITOR,
        },
    )


def _password_matches(stored, given):
    if not stored:
        return False
    try:
        if check_password_hash(stored, given):
            return True
    except (ValueError, TypeError):
        pass
    # Fallback for rows that were seeded with a plain-text password
    return stored == given


def authenticate_user(email, password):
    """Return {id, name, email, role} on valid credentials, else None."""
    user = get_user_by_email(email)
    if not user or not _password_matches(user["password"], password):
        return None
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
    }
