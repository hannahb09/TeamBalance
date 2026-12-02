import csv

# Store the players from the selected team.
team = []

with open("SelectedTeam.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        team.append(row)

# Check that the team file contains players.
if not team:
    print("SelectedTeam.csv is empty.")
    raise SystemExit

# Get the MLB team ID and year from the saved roster.
team_id = team[0]["teamID"]
selected_year = int(team[0]["yearID"])
previous_year = selected_year - 1

# Store batting runs for each player.
batting = {}

with open("Batting.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        player_id = row["playerID"]
        year = int(row["yearID"])
        runs = int(row["R"] or 0)

        if year == previous_year:
            key = (player_id, year)

            if key not in batting:
                batting[key] = 0

            batting[key] += int(runs)

# Calculate the total runs for the selected team.
total_runs = 0

print(f"MLB Team: {team_id}")
print(f"Year: {selected_year}")
print(f"Using batting statistics from: {previous_year}")
print("Player Runs:")

for player in team:
    player_id = player["playerID"]
    key = (player_id, previous_year)
    runs = batting.get(key, 0)

    print(f"{player_id} - {previous_year} - Runs: {runs}")
    total_runs += runs

print(f"Total Runs for {team_id}: {total_runs}")

# Find total runs allowed by the team in the previous year.
previous_runs_allowed = 0
found_previous_year = False

with open("Teams.csv", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        if (
            row["teamID"] == team_id
            and int(row["yearID"]) == previous_year
        ):
            previous_runs_allowed = int(row["RA"] or 0)
            found_previous_year = True
            break

if found_previous_year:
    print(
        f"Runs Allowed by {team_id} in {previous_year}: "
        f"{previous_runs_allowed}"
    )
else:
    print(f"No team data found for {team_id} in {previous_year}.")

win_percentage = (total_runs ** 1.83) / ((total_runs ** 1.83) + (previous_runs_allowed ** 1.83))
print(f"Suggested Win Percentage for {team_id} in {selected_year}: {win_percentage:.3f}")
suggested_wins = round(win_percentage * 162)
suggested_losses = 162 - suggested_wins
print(f"Suggested Record: {suggested_wins}-{suggested_losses}")


# Search for a player's batting statistics.
def search_player(batting_file, player_id, selected_year):
    batting_stats = {}

    with open(batting_file, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if (
                row["playerID"] == player_id
                and int(row["yearID"]) == int(selected_year)
            ):
                if not batting_stats:
                    batting_stats = {
                        "playerID": player_id,
                        "yearID": selected_year,
                        "G": 0,
                        "AB": 0,
                        "R": 0,
                        "H": 0,
                        "2B": 0,
                        "3B": 0,
                        "HR": 0,
                        "RBI": 0,
                        "SB": 0,
                        "CS": 0,
                        "BB": 0,
                        "SO": 0,
                        "IBB": 0,
                        "HBP": 0,
                        "SH": 0,
                        "SF": 0,
                        "GIDP": 0
                    }

                for stat in [
                    "G", "AB", "R", "H", "2B", "3B", "HR",
                    "RBI", "SB", "CS", "BB", "SO", "IBB",
                    "HBP", "SH", "SF", "GIDP"
                ]:
                    batting_stats[stat] += int(row[stat] or 0)

    if not batting_stats:
        return {"error": "No batting stats found for this player."}

    return batting_stats


# Create a separate file for selected player statistics.
stats_file = "SelectedTeamStats.csv"

stats_fieldnames = [
    "playerID", "yearID", "G", "AB", "R", "H",
    "2B", "3B", "HR", "RBI", "SB", "CS",
    "BB", "SO", "IBB", "HBP", "SH", "SF", "GIDP"
]

# Load previously selected player statistics.
player_stats = {}

try:
    with open(stats_file, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            player_stats[row["playerID"]] = row

except FileNotFoundError:
    pass


# Ask for players until the user is done.
while True:

    player_id = input("\nEnter a player ID: ").strip()

    if not player_id:
        print("Please enter a player ID.")

    else:
        # Search for the player's previous-year statistics.
        stats = search_player(
            "Batting.csv",
            player_id,
            previous_year
        )

        if "error" in stats:
            print(stats["error"])

        else:
            # Display the statistics in the terminal.
            print(
                f"\nBatting Statistics for {player_id} "
                f"({previous_year}):"
            )

            for stat, value in stats.items():
                print(f"{stat}: {value}")

            # Save only the player searched for.
            player_stats[player_id] = stats

            with open(
                stats_file,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=stats_fieldnames
                )

                writer.writeheader()
                writer.writerows(player_stats.values())

            print(
                f"\n{player_id}'s statistics saved to "
                f"{stats_file}."
            )

    # Ask whether the user wants to search for another player.
    choice = input(
        "\nAre you done adding players? (yes/no): "
    ).strip().lower()

    if choice == "yes":
        print("\nFinished searching for players.")
        break

