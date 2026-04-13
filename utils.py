import sqlite3
import os
import sys
 
#Fallback Function to address the directory, needed to get to the stored DB
def app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))
 
## standard path to the database, used for all database actions
DATABASE = os.path.join(app_dir(), "alkoholapp.db")
 
## function to initiliase the connection
def get_conn():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn
 
 
def calculateBorders(pCurrentPromille, pAbsorptionTime):
    # Alkoholabbau pro Stunde
    abbau_rate = 0.15
    data = {}
    
    if pAbsorptionTime == 0:
        absorpionHours = 3
    elif pAbsorptionTime == 1:
        absorpionHours = 2
    else:
        absorpionHours = 0



    # Zeit bis 0 Promille
    stunden_nuechtern = pCurrentPromille / abbau_rate
    hours_sober = int(stunden_nuechtern) + absorpionHours
 
    time_sober = f"Komplett nüchtern in etwa {hours_sober} Stunden"
 
    # Zeit bis 0.5 Promille (Autofahren)
    if pCurrentPromille > 0.5:
        diff = pCurrentPromille - 0.5
        stunden_drive = diff / abbau_rate
        hours_drive = int(stunden_drive) + absorpionHours
        drive_time = f"Unter 0.5‰ in etwa {hours_drive} Stunden"
    else:
        drive_time = "Du liegst bereits unter der 0.5‰ Fahrgrenze."
 
    # Warnsystem
    if pCurrentPromille >= 1.6:
        warning = "⚠️ Achtung: Absolute Fahruntüchtigkeit!"
    elif pCurrentPromille >= 1.1:
        warning = "⚠️ Achtung: Strafbare Trunkenheit im Verkehr!"
    elif pCurrentPromille >= 0.5:
        warning = "⚠️ Über der gesetzlichen Fahrgrenze!"
    else:
        warning = "✅ Unter der Fahrgrenze."
 
    data["warning"] = warning
    data["drive_time"] = drive_time
    data["time_sober"] = time_sober
    data["hours_sober"] = hours_sober
 
    return data
 
## function to calculate the total alcohol in gramms
def calculate_alc_total(pData):
    conn = get_conn()
    cur = conn.cursor()
 
    alkohol_gesamt = 0.0
 
 ## for every drink, get the id and amount
    for i in range(len(pData["drinkIDs"])):
        drink_id = int(pData["drinkIDs"][i])
        amount = float(pData["amounts"][i])
        
        ##extract the info from the database
        cur.execute(
            "SELECT alkohol, fuelmenge FROM drinks_list WHERE id = ?",
            (drink_id,)
        )
        drink = cur.fetchone()
 
        if drink:
            alc_percent = float(drink["alkohol"])
            fuel_amount = float(drink["fuelmenge"])
            ml = amount * fuel_amount
            alkohol_gramm = ml * (alc_percent / 100) * 0.8
            alkohol_gesamt += alkohol_gramm
 
    cur.close()
    conn.close()
 
    return round(alkohol_gesamt, 2)
 
## get the user info from the database and inserts it into the database 
def getUserData(pData):
    conn = get_conn()
    cur = conn.cursor()
    userID = pData["user"]
 
    cur.execute(
        "SELECT gewicht, geschlecht FROM profil WHERE user_id = ?",
        (userID,)
    )
 
    userObj = cur.fetchone()
    cur.close()
    conn.close()
 
    return {
        "gewicht": float(userObj["gewicht"]),
        "geschlecht": str(userObj["geschlecht"]).lower()
    }
 
## get the userData, take the hours drank and summ alc
def calculate_alc(pData):
    userData = getUserData(pData)
    userWeight = userData["gewicht"]
    gender = userData["geschlecht"]
 
    alcohol_summed = calculate_alc_total(pData)
    hours_drank = float(pData["hours_begin"])
    
    #factor to get the deg
    if gender == "m":
        r = 0.7
    elif gender == "w":
        r = 0.6
    else:
        r = 0.65
 
    alc_highest = alcohol_summed / (userWeight * r)
    current_alc = max(0.0, round(alc_highest - (hours_drank * 0.15), 2))
 
    return current_alc
 

def getDegByHours(pHoursUntilSober, pCurrentPromille, pHoursUntilLastDrink):
    hours = []
    permill_deg = []
    starting_point = 0

    # if deg must be calculated
    if pHoursUntilLastDrink < 2:
        remaining_absorption = 2 - pHoursUntilLastDrink
        peak = pCurrentPromille
        i = 0

        # calculate the absorption time => if there is any, append it before the deg begins
        while remaining_absorption > 0:
            peak_during_absorption = round(pCurrentPromille - 0.15 * remaining_absorption, 2)
            if peak_during_absorption > 0:
                hours.append(i)
                permill_deg.append(peak_during_absorption)
                i += 1
                remaining_absorption -= 1

        hours.append(i)
        permill_deg.append(peak)
        starting_point = i + 1
    ## no absorption, start the deg directly
    else:
        peak = pCurrentPromille
        starting_point = 1
        permill_deg.append(peak)
        hours.append(0)

    current = peak

    ## calculate the deg => as long as there is permill above 0,01 kepp the subtraction 
    while current > 0.01:
        current = round(current - 0.15, 2)
        if current < 0:
            current = 0.0

        hours.append(starting_point)
        permill_deg.append(current)
        starting_point += 1

    return [hours, permill_deg]