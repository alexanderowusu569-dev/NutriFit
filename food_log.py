"""Daily food log for NutriFit AI. Needs DATABASE_URL in Streamlit secrets."""
import uuid
from datetime import date, timedelta

import pandas as pd
import psycopg2
import streamlit as st


def run(sql, params=()):
    conn = psycopg2.connect(st.secrets["DATABASE_URL"])
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []
    finally:
        conn.close()


def current_user():
    # Without logins, each browser session gets its own private, temporary log.
    if "user_id" not in st.session_state:
        st.session_state.user_id = str(uuid.uuid4())
    return st.session_state.user_id


def show_food_log(user_id=None):
    user_id = user_id or current_user()
    run("""CREATE TABLE IF NOT EXISTS food_log (
        id SERIAL PRIMARY KEY, user_id TEXT NOT NULL, day DATE NOT NULL,
        meal TEXT NOT NULL, food TEXT NOT NULL, kcal INTEGER NOT NULL)""")

    st.header("Food log")
    day = st.date_input("Day", date.today())

    with st.form("add_food", clear_on_submit=True):
        meal = st.selectbox("Meal", ["Breakfast", "Lunch", "Supper", "Snack"])
        food = st.text_input("Food", placeholder="Waakye with egg")
        kcal = st.number_input("Calories (kcal)", 0, 5000, step=10)
        if st.form_submit_button("Add food"):
            if food.strip():
                run("INSERT INTO food_log (user_id, day, meal, food, kcal) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (user_id, day, meal, food.strip(), int(kcal)))
                st.success("Food added")
            else:
                st.warning("Type the name of the food first.")

    rows = run("SELECT id, meal, food, kcal FROM food_log "
               "WHERE user_id = %s AND day = %s ORDER BY id", (user_id, day))
    st.metric("Total for the day", f"{sum(r[3] for r in rows)} kcal")
    if not rows:
        st.info("Nothing logged for this day. Add your first food above.")
    for row_id, meal_name, name, cals in rows:
        left, right = st.columns([5, 1])
        left.write(f"{meal_name}: {name}, {cals} kcal")
        if right.button("Delete", key=f"del_{row_id}"):
            run("DELETE FROM food_log WHERE id = %s AND user_id = %s",
                (row_id, user_id))
            st.rerun()

    week = run("SELECT day, SUM(kcal) FROM food_log WHERE user_id = %s "
               "AND day BETWEEN %s AND %s GROUP BY day ORDER BY day",
               (user_id, day - timedelta(days=6), day))
    if week:
        st.subheader("Last 7 days")
        st.bar_chart(pd.DataFrame(week, columns=["Day", "kcal"]), x="Day", y="kcal")
