
from flask import Flask, render_template, session, redirect, url_for, request
from config import Config
from db import get_db_connection

from routes.auth import auth_bp
from routes.players import players_bp
from routes.teams import teams_bp
from routes.games import games_bp
from routes.tournaments import tournaments_bp
from routes.matches import matches_bp
from routes.payments import payments_bp
from routes.sponsors import sponsors_bp
from routes.reports import reports_bp
from routes.notifications import notifications_bp

app = Flask(__name__)
app.config.from_object(Config)

# Register all modules
app.register_blueprint(auth_bp)
app.register_blueprint(players_bp)
app.register_blueprint(teams_bp)
app.register_blueprint(games_bp)
app.register_blueprint(tournaments_bp)
app.register_blueprint(matches_bp)
app.register_blueprint(payments_bp)
app.register_blueprint(sponsors_bp)
app.register_blueprint(reports_bp)
app.register_blueprint(notifications_bp)


@app.before_request
def require_login_for_management():
    public_endpoints = {"home", "auth.login", "auth.register", "auth.logout", "static"}
    endpoint = request.endpoint
    if endpoint is None or endpoint in public_endpoints:
        return None

    role = str(session.get("role_name", "")).strip().lower()
    if not session.get("user_id"):
        return redirect(url_for("auth.login", next=request.path))

    # Enforce permissions on the server, not just by hiding menu items.
    # Admin has full access; Organizer manages tournament operations;
    # Player has read-only access to public tournament/match information
    # and their own dashboard/profile.
    permissions = {
        "dashboard": {"admin", "organizer", "player"},
        "player_dashboard": {"player"},
        "player_dashboard": {"player"},
        "players.players": {"admin", "organizer"},
        "players.edit_player": {"admin", "organizer"},
        "players.delete_player": {"admin"},
        "teams.teams": {"admin", "organizer"},
        "teams.edit_team": {"admin", "organizer"},
        "teams.delete_team": {"admin", "organizer"},
        "games.games": {"admin", "organizer"},
        "games.edit_game": {"admin"},
        "games.delete_game": {"admin"},
        "tournaments.tournaments": {"admin", "organizer", "player"},
        "tournaments.edit_tournament": {"admin", "organizer"},
        "tournaments.delete_tournament": {"admin", "organizer"},
        "matches.matches": {"admin", "organizer", "player"},
        "matches.edit_match": {"admin", "organizer"},
        "matches.delete_match": {"admin", "organizer"},
        "matches.add_match": {"admin", "organizer"},
        "payments.payments": {"admin", "organizer"},
        "payments.add_payment": {"admin", "organizer"},
        "payments.edit_payment": {"admin"},
        "payments.delete_payment": {"admin"},
        "sponsors.sponsors": {"admin", "organizer"},
        "sponsors.add_sponsor": {"admin", "organizer"},
        "sponsors.edit_sponsor": {"admin"},
        "sponsors.delete_sponsor": {"admin"},
        "reports.reports": {"admin"},
        "notifications.notifications": {"admin", "organizer"},
        "notifications.add_notification": {"admin", "organizer"},
        "notifications.delete_notification": {"admin"},
    }
    allowed = permissions.get(endpoint, {"admin"})
    # Several list pages also handle form submissions on the same endpoint.
    # A Player may browse tournaments/matches but cannot submit management forms.
    if role == "player" and request.method not in {"GET", "HEAD"}:
        return render_template("403.html", current_role=session.get("role_name", "User")), 403
    if role == "organizer" and endpoint in {"games.edit_game", "games.delete_game",
                                             "payments.edit_payment", "payments.delete_payment",
                                             "sponsors.edit_sponsor", "sponsors.delete_sponsor"}:
        return render_template("403.html", current_role=session.get("role_name", "User")), 403
    if role not in allowed:
        return render_template("403.html", current_role=session.get("role_name", "User")), 403
    return None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/player/dashboard")
def player_dashboard():
    connection = get_db_connection()
    if connection is None:
        return "Database connection failed!", 503
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT PlayerID, PlayerName, Country
            FROM Players
            WHERE UserID = ?
        """, (session.get("user_id"),))
        player = cursor.fetchone()
        if not player:
            return "Your Player profile was not found. Please contact the administrator.", 404

        cursor.execute("""
            SELECT T.TournamentID, T.TournamentName, G.GameName, T.PrizePool
            FROM Tournaments T
            LEFT JOIN Games G ON G.GameID = T.GameID
            ORDER BY T.TournamentID DESC
        """)
        tournaments = cursor.fetchall()

        cursor.execute("""
            SELECT DISTINCT M.MatchID, T.TournamentName, M.MatchDate
            FROM Matches M
            INNER JOIN Tournaments T ON T.TournamentID = M.TournamentID
            INNER JOIN MatchParticipants MP ON MP.MatchID = M.MatchID
            INNER JOIN TeamMembers TM ON TM.TeamID = MP.TeamID
            WHERE TM.PlayerID = ?
            ORDER BY M.MatchDate DESC
        """, (player[0],))
        my_matches = cursor.fetchall()

        cursor.execute("""
            SELECT TOP 1 T.TeamName
            FROM Teams T
            INNER JOIN TeamMembers TM ON TM.TeamID = T.TeamID
            WHERE TM.PlayerID = ?
            ORDER BY T.TeamID DESC
        """, (player[0],))
        team = cursor.fetchone()

        return render_template("player_dashboard.html", player=player,
                               tournaments=tournaments, my_matches=my_matches,
                               team_name=team[0] if team else None)
    finally:
        connection.close()


@app.route("/dashboard")
def dashboard():
    if str(session.get("role_name", "")).strip().lower() == "player":
        return redirect(url_for("player_dashboard"))


    connection = get_db_connection()

    if connection is None:
        return "Database connection failed!"

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                (SELECT COUNT(*) FROM Players) AS total_players,
                (SELECT COUNT(*) FROM Teams) AS total_teams,
                (SELECT COUNT(*) FROM Games) AS total_games,
                (SELECT COUNT(*) FROM Tournaments) AS total_tournaments,
                (SELECT COUNT(*) FROM Matches) AS total_matches,
                (SELECT COUNT(*) FROM Sponsors) AS total_sponsors,
                (SELECT ISNULL(SUM(PrizePool), 0)
                 FROM Tournaments) AS total_prize_pool
        """)

        data = cursor.fetchone()

        return render_template(
            "dashboard.html",
            total_players=data[0],
            total_teams=data[1],
            total_games=data[2],
            total_tournaments=data[3],
            total_matches=data[4],
            total_sponsors=data[5],
            total_prize_pool=data[6],
            current_role=session.get("role_name", "User")
        )

    except Exception as e:
        return f"Dashboard Error: {e}"

    finally:
        connection.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
