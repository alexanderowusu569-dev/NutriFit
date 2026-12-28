"""Keeps a NutriFit user signed in across page refreshes, using a signed cookie."""
import base64
import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta

import extra_streamlit_components as stx
import streamlit as st

import db

COOKIE, DAYS = "nutrifit_login", 30


def _sign(data, secret):
    return hmac.new(secret.encode(), data.encode(), hashlib.sha256).hexdigest()


def _make(user, secret):
    body = {"id": user["id"], "name": user["name"], "exp": time.time() + DAYS * 86400}
    data = base64.urlsafe_b64encode(json.dumps(body).encode()).decode()
    return f"{data}.{_sign(data, secret)}"


def _read(token, secret):
    try:
        data, signature = token.split(".")
        if not hmac.compare_digest(signature, _sign(data, secret)):
            return None
        body = json.loads(base64.urlsafe_b64decode(data))
        return body if body["exp"] > time.time() else None
    except Exception:
        return None


def sync(secret):
    """Call once on every run, after session state is set up."""
    if not secret:
        return
    cookies = stx.CookieManager(key="nutrifit_cookies")
    state = st.session_state
    user = state.get("user")

    if user:                                      # just signed in: remember them
        if state.get("remembered") != user["id"]:
            cookies.set(COOKIE, _make(user, secret), key="set_login",
                        expires_at=datetime.now() + timedelta(days=DAYS))
            state.remembered = user["id"]
    elif state.get("remembered") is not None:     # signed out or account deleted: forget
        try:
            cookies.delete(COOKIE, key="delete_login")
        except KeyError:
            pass
        state.remembered = None
        state.forgotten = True
    elif not state.get("forgotten"):              # fresh page: restore from the cookie
        body = _read(cookies.get(COOKIE) or "", secret)
        if body:
            state.user = {"id": body["id"], "name": body["name"]}
            state.remembered = body["id"]
            state.profile = db.get_profile(body["id"]) or {}
