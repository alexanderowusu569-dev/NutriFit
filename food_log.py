"""Daily food log for NutriFit AI. Needs DATABASE_URL in Streamlit secrets."""
import os
from datetime import date, timedelta

import pandas as pd
import psycopg2
import streamlit as st


def database_url():
    try:
        if "DATABASE_URL" in st.secrets:
            return st.secrets["DATABASE_URL"]
    except Exception:
        pass
    return os.environ.get("DATABASE_URL")


def run(sql, params=()):
    conn = psycopg2.connect(database_url())
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []
    finally:
        conn.close()


@st.cache_resource
def setup():
    run("""CREATE TABLE IF NOT EXISTS food_log (
        id SERIAL PRIMARY KEY, user_id TEXT NOT NULL, day DATE NOT NULL,
        meal TEXT NOT NULL, food TEXT NOT NULL, kcal INTEGER NOT NULL)""")


MEALS = ["Breakfast", "Lunch", "Supper", "Snack"]


def add_entry(user_id, day, meal, food, kcal):
    setup()
    run("INSERT INTO food_log (user_id, day, meal, food, kcal) VALUES (%s, %s, %s, %s, %s)",
        (str(user_id), day, meal, food, int(kcal)))


def delete_user(user_id):
    setup()
    run("DELETE FROM food_log WHERE user_id = %s", (str(user_id),))


def show_food_log(user_id):
    user_id = str(user_id)
    setup()

    day = st.date_input("Day", date.today())

    with st.form("add_food", clear_on_submit=True):
        meal = st.selectbox("Meal", MEALS)
        food = st.text_input("Food", placeholder="Waakye with egg")
        kcal = st.number_input("Calories (kcal)", 0, 5000, step=10)
        if st.form_submit_button("Add food"):
            if food.strip():
                add_entry(user_id, day, meal, food.strip(), kcal)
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
