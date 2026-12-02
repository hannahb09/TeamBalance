import csv

from django.shortcuts import render
from django.conf import settings
from django.http import HttpResponse
from grouping import make_random_team, calculate_win_loss, search_player

def home(request):
    if request.method == "GET":
        request.session.pop("roster", None)
        request.session.pop("team_result", None)
        request.session.pop("win_result", None)
        request.session.pop("selected_players_stats", None)

    result = request.session.get("team_result")
    error = None
    win_result = request.session.get("win_result")
    selected_players_stats = request.session.get("selected_players_stats", [])

    if request.method == "POST":
        action = request.POST.get("action", "build")

        if action == "calculate":
            batting_file = settings.BASE_DIR / "Batting.csv"
            teams_file = settings.BASE_DIR / "Teams.csv"

            # Get the roster saved in the session
            roster = request.session.get("roster")

            if not roster:
                error = "Please build a team first."
            else:
                win_result = calculate_win_loss(
                    roster,
                    str(batting_file),
                    str(teams_file)
                )

                if "error" in win_result:
                    error = win_result["error"]
                    win_result = None
                    request.session.pop("win_result", None)
                else:
                    request.session["win_result"] = win_result

        elif action == "player_stats":
            player_id = request.POST.get("player_id")
            roster = request.session.get("roster")

            selected_player = next(
                (
                    player for player in roster or []
                    if player["playerID"] == player_id
                ),
                None
            )

            if not selected_player:
                error = "Please select a player from your roster."
            else:
                batting_file = settings.BASE_DIR / "Batting.csv"

                selected_player_stats = search_player(
                    str(batting_file),
                    selected_player["playerID"],
                     int(selected_player["yearID"]) - 1
                )

                if "error" in selected_player_stats:
                    error = selected_player_stats["error"]
                    selected_player_stats = None

                else:
                    selected_player_stats["nameFirst"] = (
                        selected_player["nameFirst"]
                    )
                    selected_player_stats["nameLast"] = (
                        selected_player["nameLast"]
                    )

                    selected_player_stats["stats"] = [
                        {"name": "Games (G)", "value": selected_player_stats["G"]},
                        {"name": "At Bats (AB)", "value": selected_player_stats["AB"]},
                        {"name": "Runs (R)", "value": selected_player_stats["R"]},
                        {"name": "Hits (H)", "value": selected_player_stats["H"]},
                        {"name": "Doubles (2B)", "value": selected_player_stats["2B"]},
                        {"name": "Triples (3B)", "value": selected_player_stats["3B"]},
                        {"name": "Home Runs (HR)", "value": selected_player_stats["HR"]},
                        {"name": "RBI", "value": selected_player_stats["RBI"]},
                        {"name": "Stolen Bases (SB)", "value": selected_player_stats["SB"]},
                        {"name": "Caught Stealing (CS)", "value": selected_player_stats["CS"]},
                        {"name": "Walks (BB)", "value": selected_player_stats["BB"]},
                        {"name": "Strikeouts (SO)", "value": selected_player_stats["SO"]},
                        {"name": "Intentional Walks (IBB)", "value": selected_player_stats["IBB"]},
                        {"name": "Hit By Pitch (HBP)", "value": selected_player_stats["HBP"]},
                        {"name": "Sacrifice Hits (SH)", "value": selected_player_stats["SH"]},
                        {"name": "Sacrifice Flies (SF)", "value": selected_player_stats["SF"]},
                        {"name": "Grounded Into Double Plays (GIDP)", "value": selected_player_stats["GIDP"]}
                    ]

                    selected_players_stats = request.session.get(
                        "selected_players_stats", []
                        )
                    
                    if not isinstance(selected_players_stats, list):
                        selected_players_stats = []
                    
                    selected_players_stats = [
                        player for player in selected_players_stats
                        if isinstance(player, dict)
                        and player.get("playerID") != selected_player_stats["playerID"]
                        ]
                    
                    selected_players_stats.append(selected_player_stats)
                    
                    request.session["selected_players_stats"] = selected_players_stats

        elif action == "download":
            roster = request.session.get("roster")
            team_result = request.session.get("team_result")
            win_result = request.session.get("win_result")
            selected_players_stats = request.session.get(
                "selected_players_stats"
            )

            if not roster or not team_result:
                error = "Please build a team first."

            elif not win_result:
                error = "Please calculate the winning percentage first."
            
            else:
                response = HttpResponse(content_type="text/csv")
                response["Content-Disposition"] = (
                    'attachment; filename="TeamBalance_Roster.csv"'
                )
                writer = csv.writer(response)

                # Team information
                writer.writerow(["TeamBalance Roster"])
                writer.writerow(["MLB Team", team_result["team_id"]])
                writer.writerow(["Season", team_result["year"]])
                writer.writerow([
                    "Previous Season",
                    win_result["previous_year"]
                ])
                writer.writerow(["Total Team Cost", team_result["total_salary"]])
                writer.writerow(["Total Runs", win_result["total_runs"]])
                writer.writerow(["Runs Allowed", win_result["runs_allowed"]])
                writer.writerow([
                    "Winning Percentage",
                    round(win_result["win_percentage"], 3)
                ])
                writer.writerow(["Suggested Wins", win_result["suggested_wins"]])
                writer.writerow(["Suggested Losses", win_result["suggested_losses"]])
                writer.writerow([
                    "Projected Record",
                    f'{win_result["suggested_wins"]}-'
                    f'{win_result["suggested_losses"]}'
                ])

                writer.writerow([])

                # Player information header
                writer.writerow([
                    "Player ID",
                    "Player Name",
                    "Year",
                    "Position",
                    "Salary",
                    "Previous Season",
                    "Previous Season Runs"
                ])
                
                # Match previous-season runs to each roster player
                player_runs_lookup = {
                    player["playerID"]: player
                    for player in win_result["player_runs"]
                }

                # Individual player information
                for player in roster:
                    previous_player = player_runs_lookup.get(
                        player["playerID"], {}
                    )

                    writer.writerow([
                        player["playerID"],
                        f'{player["nameFirst"]} {player["nameLast"]}',
                        player["yearID"],
                        player["POS"],
                        player["salary"],
                        win_result["previous_year"],
                        previous_player.get("runs", 0)
                    ])
                
                # Total salary at the bottom
                writer.writerow([])
                writer.writerow(["Total Team Cost", team_result["total_salary"]])

                # Selected players' batting stats
                for player in selected_players_stats:
                    writer.writerow([])
                    writer.writerow(["Selected Player Batting Stats"])
                    writer.writerow(["Player ID", player["playerID"]])
                    writer.writerow([
                        "Player Name",
                        player["nameFirst"],
                        player["nameLast"]
                        ])
                    writer.writerow(["Year", player["yearID"]])
                    writer.writerow([])
                    writer.writerow(["Stat", "Value"])

                    for stat in player["stats"]:
                        writer.writerow([
                            stat["name"],
                            stat["value"]
                            ])

                return response
        else:
            selected_team = request.POST.get("team", "").upper()
            selected_year = request.POST.get("year", "")

            if not selected_team or not selected_year:
                error = "Please enter a team and year."
            else:
                filename = settings.BASE_DIR / "Combined.csv"
                result = make_random_team(
                    str(filename),
                    selected_team,
                    selected_year
                )
                # Save the roster in the session
                request.session["roster"] = result["roster"]
                request.session["team_result"] = result

                # Clear old winning percentage results
                request.session.pop("win_result", None)
                win_result = None

                # Clear old selected player stats
                request.session["selected_players_stats"] = []


    # Restore saved team and results
    result = request.session.get("team_result", result)
    win_result = request.session.get("win_result", win_result)
    selected_player_stats = request.session.get(
        "selected_players_stats", []
    )

    return render(request, "roster/home.html", {
        "result": result,
        "error": error,
        "win_result": win_result,
        "selected_players_stats": selected_players_stats,
        "has_saved_team": bool(request.session.get("roster"))
    })
