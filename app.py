from flask import Flask, render_template, request
import sqlite3
import threading
import webbrowser
import os
import re
import utils

app = Flask(__name__)


def open_browser():
    webbrowser.open("http://127.0.0.1:5000/menue")

@app.route("/menue", methods=["GET", "POST"])
def menue():
    return render_template("menue.html")

#build the function for adding drinks => extract data from the form and insert the data
@app.route("/add_drinks", methods=["GET", "POST"])
def drinks():
    message = ""
    if request.method == "POST":
        name = request.form.get("name")
        alkohol = request.form.get("alkohol")
        fuelmenge = request.form.get("fuelmenge")

        conn = utils.get_conn()
        cur = conn.cursor()

        sql = "INSERT INTO drinks_list (name, alkohol, fuelmenge) VALUES (?, ?, ?)"
        cur.execute(sql, (name, alkohol, fuelmenge))
        conn.commit()
        cur.close()
        conn.close()

        message = "Getränk hinzugefügt."

    return render_template("add_drinks.html", message=message)


@app.route("/calculate_promill", methods=["GET", "POST"])
def promille():
    data = {}
    users = [];
    saved = False;
    conn = utils.get_conn()
    cur = conn.cursor()


    # get the infos from the drinks
    cur.execute("SELECT id, name, fuelmenge FROM drinks_list ORDER BY name")
    drinks = cur.fetchall()

    # get the infos from the users
    cur.execute("SELECT user_id, vorname, nachname FROM profil ORDER BY vorname")
    users_raw = cur.fetchall()

    cur.close()
    conn.close()

    ## build the object to display the usernames
    for user in users_raw:
        uid = user["user_id"]
        vorname = user["vorname"]
        nachname = user["nachname"]
        users.append((uid, f"{vorname} {nachname}"))

    selected_user = None
    sum_alc = ""
    current_alc = ""
    peak_value = ""
    drive_time = ""
    time_sober = ""
    warning = ""
    chartData = ""
    labels = ""
    deg = []

    #if the user presses "done" => get the data from the form and start the calculation
    if request.method == "POST":
        selected_user = request.form.get("user_id")
        hours_drink = request.form.get("stunden_trinken")
        drink_ids = request.form.getlist("drink_id")
        hoursLastDrink = request.form.get("stunden_seit_letztem_drink")
        amounts = request.form.getlist("amount")
        saved = True;

        #build the data object to calculate the current permill and total gramms of alcohol
        data["user"] = selected_user;
        data["drinkIDs"] = drink_ids;
        data["amounts"] = amounts;
        data["hours_begin"] = int(hours_drink);
        data["hours_last_drink"] = int(hoursLastDrink)

        # call the functions to calculate the total gramms of alcohol and permill
        alc_total = utils.calculate_alc_total(data)
        current_promille = utils.calculate_alc(data)

        # call the function to calculate all the borders needed
        borders = utils.calculateBorders(current_promille, int(hoursLastDrink))
        drive_time = borders["drive_time"]
        warning = borders["warning"]
        time_sober = borders["time_sober"]
        hours_sober = borders["hours_sober"]

        alc_total = utils.calculate_alc_total(data)
        current_promille = utils.calculate_alc(data)
        sum_alc = f"Gesamtmenge an konsumiertem Alkohol: {alc_total}g"
        peak_value = f"höchster Promillewert: {current_promille}‰"

        if current_promille <= 0:
            current_promille = 0
            warning = "Aktueller Promillewert liegt bei 0,00 ‰"
            drive_time = "Fahrtüchtig"
            time_sober = "Bereits nüchtern"
            hours_sober = 0
            labels = []
            chartData = []
            deg = []
        else:
            borders = utils.calculateBorders(current_promille, int(hoursLastDrink))
            drive_time = borders["drive_time"]
            warning = borders["warning"]
            time_sober = borders["time_sober"]
            hours_sober = borders["hours_sober"]


            deg = utils.getDegByHours(hours_sober, current_promille, int(hoursLastDrink))
            labels = deg[0]
            chartData = deg[1]




    return render_template(
        "calculate_value.html",
        users=users,
        time_sober = time_sober,
        drive_time=drive_time,
        sum_alc = sum_alc,
        warning=warning,
        saved=saved,
        drinks=drinks,
        deg=deg,
        peak_value=peak_value,
        labels = labels,
        chartData = chartData
    )

# get the info from the profile form and insert into the database
@app.route("/add_profile", methods=["GET", "POST"])
def register_user():
    message = ""
    if request.method == "POST":
        firstname = request.form.get("vorname")
        lastname = request.form.get("name")
        gender = request.form.get("geschlecht")
        age = request.form.get("alter")
        weight = request.form.get("gewicht")

        conn = utils.get_conn()
        cur = conn.cursor()

        sql = "INSERT INTO profil (vorname, nachname, useralter, geschlecht, gewicht) VALUES (?, ?, ?, ?, ?)"
        cur.execute(sql, (firstname, lastname, age, gender, weight))
        conn.commit()
        cur.close()
        conn.close()

        message = "Profil wurde hinzugefügt."

    return render_template("add_profile.html", message=message)


if __name__ == "__main__":
    threading.Timer(1.2, open_browser).start()
    app.run(host="127.0.0.1", port=5000, debug=False)