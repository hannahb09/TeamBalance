import csv


salaries = {}
fielding = {}
people = {}
existing_combined = {}

# Read Salaries.csv
with open("Salaries.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        player_id = row["playerID"]
        year = row["yearID"]

        salaries[(player_id, year)] = {
            "playerID": row["playerID"],
            "yearID": row["yearID"],
            "salary": row["salary"]
        }


# Read Fielding.csv
with open("Fielding.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        player_id = row["playerID"]
        year = row["yearID"]

        fielding[(player_id, year)] = {
            "playerID": row["playerID"],
            "yearID": row["yearID"],
            "teamID": row["teamID"],
            "POS": row["POS"]
        }

# Read People.csv to get real player names
with open("People.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        player_id = row["playerID"]

        people[player_id] = {
            "nameFirst": row["nameFirst"],
            "nameLast": row["nameLast"]
        }

# Read Combined.csv to get existing combined data
with open("Combined.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        player_id = row["playerID"]
        year = row["yearID"]

        existing_combined[(player_id, year)] = {
            "playerID": row["playerID"],
            "nameFirst": row["nameFirst"],
            "nameLast": row["nameLast"],
            "yearID": row["yearID"],
            "teamID": row["teamID"],
            "POS": row["POS"],
            "salary": row["salary"]
        }

# Update existing Combined.csv data with player data from Fielding.csv and Salaries.csv
with open("Combined.csv", "w", newline="", encoding="utf-8") as file:
    fieldnames = [
        "playerID",
        "nameFirst",
        "nameLast",
        "yearID",
        "teamID",
        "POS",
        "salary",
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()

    # If no salary found for a player, set salary to 0
    for player_id, year in fielding:
                
            salary = "0"


            if (player_id, year) in salaries:
                salary = salaries[(player_id, year)]["salary"]

            writer.writerow({
                "playerID": player_id,
                "nameFirst": people[player_id]["nameFirst"],
                "nameLast": people[player_id]["nameLast"],
                "yearID": year,
                "teamID": fielding[(player_id, year)]["teamID"],
                "POS": fielding[(player_id, year)]["POS"],
                "salary": salary,
            })


print("Combined.csv updated!")