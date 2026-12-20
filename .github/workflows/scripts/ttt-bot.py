import os
import re
import random

# Posisi awal papan (9 kotak kosong)
README_PATH = "README.md"
STATE_FILE = ".github/workflows/scripts/ttt_state.txt"

WIN_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8), # Baris
    (0, 3, 6), (1, 4, 7), (2, 5, 8), # Kolom
    (0, 4, 8), (2, 4, 6)             # Diagonal
]

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            data = f.read().strip()
            if len(data) == 9:
                return list(data)
    return ["-"] * 9

def save_state(board):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        f.write("".join(board))

def check_winner(b, player):
    return any(b[a] == b[c] == b[d] == player for a, c, d in WIN_COMBOS)

def bot_move(b):
    empty = [i for i, v in enumerate(b) if v == "-"]
    if not empty:
        return None
    # 1. Cek apakah Bot (O) bisa langsung menang
    for i in empty:
        b[i] = "O"
        if check_winner(b, "O"):
            return i
        b[i] = "-"
    # 2. Blokir Pemain (X) jika hampir menang
    for i in empty:
        b[i] = "X"
        if check_winner(b, "X"):
            b[i] = "O"
            return i
        b[i] = "-"
    # 3. Ambil tengah jika kosong, atau pilih acak
    if 4 in empty:
        b[4] = "O"
        return 4
    choice = random.choice(empty)
    b[choice] = "O"
    return choice

def render_cell(val, idx, game_over):
    if val == "X":
        return '<img src="https://img.shields.io/badge/X-0c0d10?style=for-the-badge&logoColor=38bdf8&color=38bdf8" width="90" alt="X" />'
    if val == "O":
        return '<img src="https://img.shields.io/badge/O-0c0d10?style=for-the-badge&logoColor=ffffff&color=0284c7" width="90" alt="O" />'
    if game_over:
        return '<img src="https://img.shields.io/badge/%E2%9C%96-0f172a?style=for-the-badge" width="90" alt="-" />'
    # Link sekali klik untuk pemain (tanpa perlu mengetik)
    url = f"https://github.com/RizalCPP/RizalCPP/issues/new?title=ttt|play|{idx}&body=Klik+Submit+new+issue+untuk+jalan+di+kotak+{idx+1}!"
    return f'<a href="{url}"><img src="https://img.shields.io/badge/{idx+1}-0f172a?style=for-the-badge" width="90" alt="{idx+1}" /></a>'

def build_markdown(board, status_text, game_over):
    reset_url = "https://github.com/RizalCPP/RizalCPP/issues/new?title=ttt|reset&body=Klik+Submit+untuk+mulai+game+baru!"
    rows = []
    for r in range(3):
        cells = [render_cell(board[r*3 + c], r*3 + c, game_over) for c in range(3)]
        rows.append(f"<tr><td align='center'>{cells[0]}</td><td align='center'>{cells[1]}</td><td align='center'>{cells[2]}</td></tr>")
    
    table = f"""<table>
{''.join(rows)}
</table>
<p><strong>Status:</strong> {status_text}</p>
<a href="{reset_url}"><img src="https://img.shields.io/badge/RESET_GAME-0c0d10?style=for-the-badge&color=22d3ee" alt="Reset Game" /></a>"""
    return table

def main():
    title = os.environ.get("ISSUE_TITLE", "").strip().lower()
    board = load_state()
    status_text = "Giliranmu (<strong>X</strong>)! Klik salah satu kotak angka di atas."
    game_over = False

    if title == "ttt|reset":
        board = ["-"] * 9
        status_text = "Game di-reset! Giliranmu (<strong>X</strong>)."
    elif title.startswith("ttt|play|"):
        try:
            idx = int(title.split("|")[2])
            if 0 <= idx < 9 and board[idx] == "-":
                board[idx] = "X"
                if check_winner(board, "X"):
                    status_text = "🎉 <strong>Kamu (X) Menang!</strong> Klik Reset untuk main lagi."
                    game_over = True
                elif "-" not in board:
                    status_text = "🤝 <strong>Seri (Draw)!</strong> Klik Reset untuk main lagi."
                    game_over = True
                else:
                    bot_idx = bot_move(board)
                    if check_winner(board, "O"):
                        status_text = "🤖 <strong>Bot (O) Menang!</strong> Klik Reset untuk balas dendam."
                        game_over = True
                    elif "-" not in board:
                        status_text = "🤝 <strong>Seri (Draw)!</strong> Klik Reset untuk main lagi."
                        game_over = True
                    else:
                        status_text = f"Bot jalan di kotak <strong>{bot_idx+1}</strong>. Giliranmu (<strong>X</strong>)!"
        except (ValueError, IndexError):
            pass

    save_state(board)
    new_section = build_markdown(board, status_text, game_over)

    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = r"(<!--START_SECTION:tictactoe-->)(.*?)(<!--END_SECTION:tictactoe-->)"
    updated = re.sub(pattern, f"\\1\n{new_section}\n\\3", content, flags=re.DOTALL)

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(updated)

if __name__ == "__main__":
    main()
