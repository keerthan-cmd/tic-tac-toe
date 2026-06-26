from flask import Flask, request, jsonify

app = Flask(__name__)

def check_winner(board):
    lines = [[0,1,2], [3,4,5], [6,7,8], [0,3,6], [1,4,7], [2,5,8], [0,4,8], [2,4,6]]
    for line in lines:
        if board[line[0]] != ' ' and board[line[0]] == board[line[1]] == board[line[2]]:
            return board[line[0]]
    if ' ' not in board:
        return 'Draw'
    return None

def minimax(board, depth, is_max):
    winner = check_winner(board)
    if winner == 'O': return 1
    if winner == 'X': return -1
    if winner == 'Draw': return 0

    if is_max:
        best = -float('inf')
        for i in range(9):
            if board[i] == ' ':
                board[i] = 'O'
                best = max(best, minimax(board, depth + 1, False))
                board[i] = ' '
        return best
    else:
        best = float('inf')
        for i in range(9):
            if board[i] == ' ':
                board[i] = 'X'
                best = min(best, minimax(board, depth + 1, True))
                board[i] = ' '
        return best

@app.route('/api/move', methods=['POST'])
def move():
    board = request.json.get('board', [' '] * 9)
    if check_winner(board):
        return jsonify({'board': board, 'winner': check_winner(board)})

    best_score = -float('inf')
    best_move = -1
    for i in range(9):
        if board[i] == ' ':
            board[i] = 'O'
            score = minimax(board, 0, False)
            board[i] = ' '
            if score > best_score:
                best_score = score
                best_move = i

    if best_move != -1:
        board[best_move] = 'O'

    return jsonify({'board': board, 'winner': check_winner(board)})

@app.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Tic Tac Toe</title>
        <style>
            body { font-family: sans-serif; display: flex; flex-direction: column; align-items: center; margin-top: 50px; }
            #board { display: grid; grid-template-columns: repeat(3, 80px); gap: 5px; }
            .cell { width: 80px; height: 80px; font-size: 2em; cursor: pointer; background: #fff; border: 2px solid #333; }
            #msg { font-size: 1.5em; margin-top: 20px; font-weight: bold; }
        </style>
    </head>
    <body>
        <div id="board"></div>
        <div id="msg"></div>
        <script>
            let board = Array(9).fill(' ');
            async function play(i) {
                if (board[i] !== ' ' || document.getElementById('msg').innerText) return;
                board[i] = 'X';
                render();
                const res = await fetch('/api/move', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ board })
                });
                const data = await res.json();
                board = data.board;
                if (data.winner) document.getElementById('msg').innerText = data.winner === 'Draw' ? 'Draw!' : data.winner + ' Wins!';
                render();
            }
            function render() {
                const b = document.getElementById('board');
                b.innerHTML = '';
                board.forEach((val, i) => {
                    const btn = document.createElement('button');
                    btn.className = 'cell';
                    btn.innerText = val;
                    btn.onclick = () => play(i);
                    b.appendChild(btn);
                });
            }
            render();
        </script>
    </body>
    </html>
    """