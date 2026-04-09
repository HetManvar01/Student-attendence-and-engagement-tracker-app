# =============================================================================
# auth.py — Authentication helpers (hashing, login, signup)
# =============================================================================

import hashlib
import streamlit as st
from database import create_user, get_user_by_username

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login_user(username, password):
    user = get_user_by_username(username)
    if user and user["password"] == hash_password(password):
        return user
    return None

def signup_user(username, password, role, full_name):
    if len(username.strip()) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if not full_name.strip():
        return False, "Full name cannot be empty."
    ok = create_user(username.strip(), hash_password(password), role, full_name.strip())
    if ok:
        return True, f"Account created for '{full_name}'. You can now log in."
    else:
        return False, f"Username '{username}' is already taken."

def is_logged_in():
    return st.session_state.get("logged_in", False)

def get_current_user():
    return st.session_state.get("current_user", None)

def logout():
    for key in ["logged_in", "current_user"]:
        st.session_state.pop(key, None)