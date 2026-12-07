"""Checks that the required TeamBalance files and data are available."""

import csv
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parent.parent


def test_grouping_file_exists() -> None:
    """grouping.py should exist in the project."""
    assert (PROJECT_FOLDER / "grouping.py").is_file()


def test_winloss_file_exists() -> None:
    """winloss.py should exist in the project."""
    assert (PROJECT_FOLDER / "winloss.py").is_file()


def test_combined_file_exists() -> None:
    """Combined.csv should exist in the project."""
    assert (PROJECT_FOLDER / "Combined.csv").is_file()


def test_batting_file_exists() -> None:
    """Batting.csv should exist in the project."""
    assert (PROJECT_FOLDER / "Batting.csv").is_file()


def test_fielding_file_exists() -> None:
    """Fielding.csv should exist in the project."""
    assert (PROJECT_FOLDER / "Fielding.csv").is_file()


def test_people_file_exists() -> None:
    """People.csv should exist in the project."""
    assert (PROJECT_FOLDER / "People.csv").is_file()


def test_teams_file_exists() -> None:
    """Teams.csv should exist in the project."""
    assert (PROJECT_FOLDER / "Teams.csv").is_file()


def test_salaries_file_exists() -> None:
    """Salaries.csv should exist in the project."""
    assert (PROJECT_FOLDER / "Salaries.csv").is_file()


def get_csv_columns(filename: str) -> list[str]:
    """Read the column names from a CSV file."""
    file_path = PROJECT_FOLDER / filename

    with file_path.open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        return next(reader)


def test_combined_has_required_columns() -> None:
    """Combined.csv has the columns needed for TeamBalance."""
    columns = get_csv_columns("Combined.csv")

    expected = [
        "playerID",
        "nameFirst",
        "nameLast",
        "yearID",
        "teamID",
        "POS",
        "salary",
    ]

    assert all(column in columns for column in expected)


def test_batting_has_required_columns() -> None:
    """Batting.csv contains player IDs, seasons, and batting statistics."""
    columns = get_csv_columns("Batting.csv")

    expected = ["playerID", "yearID", "G", "AB", "R", "H"]

    assert all(column in columns for column in expected)


def test_fielding_has_required_columns() -> None:
    """Fielding.csv contains player IDs, seasons, and positions."""
    columns = get_csv_columns("Fielding.csv")

    expected = ["playerID", "yearID", "POS"]

    assert all(column in columns for column in expected)


def test_people_has_required_columns() -> None:
    """People.csv contains player IDs and names."""
    columns = get_csv_columns("People.csv")

    expected = ["playerID", "nameFirst", "nameLast"]

    assert all(column in columns for column in expected)


def test_salaries_has_required_columns() -> None:
    """Salaries.csv contains player IDs, seasons, teams, and salaries."""
    columns = get_csv_columns("Salaries.csv")

    expected = ["playerID", "yearID", "teamID", "salary"]

    assert all(column in columns for column in expected)
