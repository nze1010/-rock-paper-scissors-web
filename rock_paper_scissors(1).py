import random
import threading
import webbrowser
import http.server
import socketserver
import os

# The HTML/CSS/JS for the game UI
HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rock Paper Scissors</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0f0f0f;
            color: #f0f0f0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 1rem;
        }

        .game-wrap {
            width: 100%;
            max-width: 500px;
        }

        h1 {
            text-align: center;
            font-size: 22px;
            font-weight: 500;
            color: #f0f0f0;
            margin-bottom: 1.5rem;
            letter-spacing: 0.02em;
        }

        /* Scoreboard */
        .scoreboard {
            display: grid;
            grid-template-columns: 1fr auto 1fr;
            gap: 12px;
            align-items: center;
            margin-bottom: 1.5rem;
        }

        .score-card {
            background: #1a1a1a;
            border-radius: 12px;
            border: 0.5px solid #2e2e2e;
            padding: 1rem;
            text-align: center;
        }

        .score-label {
            font-size: 12px;
            color: #888;
            margin-bottom: 6px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .score-num {
            font-size: 36px;
            font-weight: 500;
            color: #f0f0f0;
            line-height: 1;
        }

        .vs-badge {
            font-size: 13px;
            font-weight: 500;
            color: #555;
            text-align: center;
        }

        /* Arena */
        .arena {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
            margin-bottom: 1.5rem;
        }

        .arena-side {
            background: #1a1a1a;
            border-radius: 12px;
            border: 0.5px solid #2e2e2e;
            padding: 1rem;
            text-align: center;
            min-height: 115px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }

        .arena-label {
            font-size: 11px;
            color: #555;
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .arena-emoji {
            font-size: 50px;
            line-height: 1;
            margin-bottom: 6px;
            display: inline-block;
            transition: all 0.3s ease;
        }

        .arena-choice {
            font-size: 13px;
            color: #888;
            font-weight: 500;
        }

        /* Result banner */
        .result-banner {
            border-radius: 10px;
            padding: 0.85rem 1rem;
            text-align: center;
            margin-bottom: 1.2rem;
            font-size: 15px;
            font-weight: 500;
            min-height: 52px;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.3s ease;
        }

        .result-idle  { background: #1a1a1a; color: #666; border: 0.5px solid #2e2e2e; }
        .result-win   { background: #0d2b1a; color: #4ade80; border: 0.5px solid #166534; }
        .result-lose  { background: #2b0d0d; color: #f87171; border: 0.5px solid #991b1b; }
        .result-tie   { background: #2b230d; color: #fbbf24; border: 0.5px solid #92400e; }

        /* Choice buttons */
        .choices {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin-bottom: 1rem;
        }

        .choice-btn {
            background: #1a1a1a;
            border: 0.5px solid #333;
            border-radius: 12px;
            padding: 1.1rem 0.5rem;
            cursor: pointer;
            text-align: center;
            transition: all 0.15s ease;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 8px;
            color: #f0f0f0;
        }

        .choice-btn:hover {
            background: #222;
            border-color: #4f8ef7;
            transform: translateY(-3px);
        }

        .choice-btn:active {
            transform: scale(0.96);
        }

        .choice-emoji { font-size: 34px; line-height: 1; }
        .choice-name  { font-size: 12px; color: #888; font-weight: 500; }

        /* Reset button */
        .reset-btn {
            width: 100%;
            padding: 0.7rem;
            border-radius: 8px;
            background: transparent;
            border: 0.5px solid #333;
            color: #888;
            font-size: 13px;
            cursor: pointer;
            font-family: inherit;
            transition: all 0.15s ease;
            margin-bottom: 1rem;
        }

        .reset-btn:hover { background: #1a1a1a; color: #f0f0f0; }

        /* Round history */
        .history-label {
            font-size: 11px;
            color: #555;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }

        .history-row {
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
            min-height: 12px;
        }

        .history-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
        }

        .dot-win  { background: #4ade80; }
        .dot-lose { background: #f87171; }
        .dot-tie  { background: #fbbf24; }

        /* Spin animation */
        @keyframes popIn {
            0%   { transform: scale(0.4) rotate(-15deg); opacity: 0; }
            100% { transform: scale(1)   rotate(0deg);   opacity: 1; }
        }

        .pop { animation: popIn 0.35s ease forwards; }
    </style>
</head>
<body>

<div class="game-wrap">
    <h1>Rock Paper Scissors</h1>

    <div class="scoreboard">
        <div class="score-card">
            <div class="score-label">You</div>
            <div class="score-num" id="pScore">0</div>
        </div>
        <div class="vs-badge">vs</div>
        <div class="score-card">
            <div class="score-label">Computer</div>
            <div class="score-num" id="cScore">0</div>
        </div>
    </div>

    <div class="arena">
        <div class="arena-side">
            <div class="arena-label">You</div>
            <div class="arena-emoji" id="pArena">🤔</div>
            <div class="arena-choice" id="pChoice">—</div>
        </div>
        <div class="arena-side">
            <div class="arena-label">Computer</div>
            <div class="arena-emoji" id="cArena">🤖</div>
            <div class="arena-choice" id="cChoice">—</div>
        </div>
    </div>

    <div class="result-banner result-idle" id="result">Pick a hand to start!</div>

    <div class="choices">
        <button class="choice-btn" onclick="play('rock')">
            <span class="choice-emoji">🪨</span>
            <span class="choice-name">Rock</span>
        </button>
        <button class="choice-btn" onclick="play('paper')">
            <span class="choice-emoji">📄</span>
            <span class="choice-name">Paper</span>
        </button>
        <button class="choice-btn" onclick="play('scissors')">
            <span class="choice-emoji">✂️</span>
            <span class="choice-name">Scissors</span>
        </button>
    </div>

    <button class="reset-btn" onclick="resetGame()">Reset scores</button>

    <div>
        <div class="history-label">Round history</div>
        <div class="history-row" id="historyRow"></div>
    </div>
</div>

<script>
    const emojis = { rock: "🪨", paper: "📄", scissors: "✂️" };
    const choices = ["rock", "paper", "scissors"];
    const wins = { rock: "scissors", paper: "rock", scissors: "paper" };

    let pScore = 0, cScore = 0, history = [];

    function play(userChoice) {
        const compChoice = choices[Math.floor(Math.random() * 3)];

        // Animate arena
        const pArena = document.getElementById("pArena");
        const cArena = document.getElementById("cArena");
        pArena.className = "arena-emoji pop";
        cArena.className = "arena-emoji pop";
        pArena.textContent = emojis[userChoice];
        cArena.textContent = emojis[compChoice];

        document.getElementById("pChoice").textContent = capitalize(userChoice);
        document.getElementById("cChoice").textContent = capitalize(compChoice);

        const result = document.getElementById("result");
        result.className = "result-banner";

        let msg, dotClass;

        if (userChoice === compChoice) {
            msg = "It's a tie! 🤝";
            result.className += " result-tie";
            dotClass = "history-dot dot-tie";

        } else if (wins[userChoice] === compChoice) {
            pScore++;
            document.getElementById("pScore").textContent = pScore;
            msg = "You win! " + emojis[userChoice] + " beats " + emojis[compChoice] + " 🎉";
            result.className += " result-win";
            dotClass = "history-dot dot-win";

        } else {
            cScore++;
            document.getElementById("cScore").textContent = cScore;
            msg = "You lose! " + emojis[compChoice] + " beats " + emojis[userChoice] + " 😅";
            result.className += " result-lose";
            dotClass = "history-dot dot-lose";
        }

        result.textContent = msg;
        history.push(dotClass);
        renderHistory();
    }

    function capitalize(word) {
        return word.charAt(0).toUpperCase() + word.slice(1);
    }

    function renderHistory() {
        const row = document.getElementById("historyRow");
        row.innerHTML = history.slice(-30).map(function(c) {
            return '<div class="' + c + '"></div>';
        }).join("");
    }

    function resetGame() {
        pScore = 0;
        cScore = 0;
        history = [];
        document.getElementById("pScore").textContent = 0;
        document.getElementById("cScore").textContent = 0;
        document.getElementById("pArena").textContent = "🤔";
        document.getElementById("cArena").textContent = "🤖";
        document.getElementById("pChoice").textContent = "—";
        document.getElementById("cChoice").textContent = "—";
        const result = document.getElementById("result");
        result.className = "result-banner result-idle";
        result.textContent = "Pick a hand to start!";
        renderHistory();
    }
</script>

</body>
</html>
"""


class SilentHandler(http.server.SimpleHTTPRequestHandler):
    """A request handler that serves our game and suppresses console logs."""

    def do_GET(self):
        # Serve the game page for any request
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def log_message(self, format, *args):
        # Suppress all server log output so the console stays clean
        pass


def start_server(port):
    """Start the HTTP server on the given port."""
    with socketserver.TCPServer(("", port), SilentHandler) as httpd:
        httpd.serve_forever()


def main():
    PORT = 8765

    print("=" * 40)
    print("   Rock Paper Scissors")
    print("=" * 40)
    print(f"\n  Starting game server on port {PORT}...")

    # Run the server in a background thread so it doesn't block
    server_thread = threading.Thread(target=start_server, args=(PORT,), daemon=True)
    server_thread.start()

    url = f"http://localhost:{PORT}"
    print(f"  Opening browser at {url}")
    print("\n  Close this terminal window to quit the game.")
    print("=" * 40)

    # Open the browser
    webbrowser.open(url)

    # Keep the main thread alive
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\n\n  Thanks for playing! Goodbye.")


if __name__ == "__main__":
    main()
