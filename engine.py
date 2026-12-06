"""Reversi: the rules, Emkay's play and the game by voice. Plain Python, no OVOS.

The board is a string of 64 characters, a1 first and h8 last: "b" is a black
disc (yours), "w" a white one (Emkay's), "." an empty square. Squares are
named as in chess: a letter a-h for the column and 1-8 for the row."""
import random
import re
import time

FILES = "abcdefgh"
YOU, EMKAY = "b", "w"
LEVELS = {"easy": (1, 0.4), "normal": (4, 1.5), "hard": (7, 3.0)}
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
WEIGHTS = [100, -20, 10, 5, 5, 10, -20, 100,
           -20, -50, -2, -2, -2, -2, -50, -20,
           10, -2, 1, 1, 1, 1, -2, 10,
           5, -2, 1, 0, 0, 1, -2, 5,
           5, -2, 1, 0, 0, 1, -2, 5,
           10, -2, 1, 1, 1, 1, -2, 10,
           -20, -50, -2, -2, -2, -2, -50, -20,
           100, -20, 10, 5, 5, 10, -20, 100]
BIG = 10 ** 6


def name(i):
    return FILES[i % 8] + str(i // 8 + 1)


def index(square):
    return FILES.index(square[0]) + 8 * (int(square[1]) - 1)


def other(side):
    return EMKAY if side == YOU else YOU


def _rays(sq):
    out = []
    for df, dr in DIRS:
        ray, f, r = [], sq % 8 + df, sq // 8 + dr
        while 0 <= f < 8 and 0 <= r < 8:
            ray.append(f + 8 * r)
            f, r = f + df, r + dr
        if len(ray) > 1:
            out.append(ray)
    return out


RAYS = [_rays(s) for s in range(64)]


def start_board():
    b = ["."] * 64
    b[index("d4")] = b[index("e5")] = EMKAY
    b[index("e4")] = b[index("d5")] = YOU
    return "".join(b)


def flips(board, sq, side):
    """The discs a disc of `side` on sq would turn."""
    if board[sq] != ".":
        return []
    opp = other(side)
    out = []
    for ray in RAYS[sq]:
        run = []
        for t in ray:
            p = board[t]
            if p == opp:
                run.append(t)
                continue
            if p == side and run:
                out += run
            break
    return out


def moves(board, side):
    return [s for s in range(64) if board[s] == "." and flips(board, s, side)]


def place(board, sq, side):
    turned = flips(board, sq, side)
    b = list(board)
    b[sq] = side
    for t in turned:
        b[t] = side
    return "".join(b), turned


def evaluate(board, side):
    opp = other(side)
    empty = board.count(".")
    if empty < 12:  # near the end, discs are what count
        return 10 * (board.count(side) - board.count(opp))
    pos = sum(WEIGHTS[i] if p == side else -WEIGHTS[i] for i, p in enumerate(board) if p != ".")
    mobility = len(moves(board, side)) - len(moves(board, opp))
    return pos + 8 * mobility


class _Timeout(Exception):
    pass


class Searcher:
    def __init__(self, deadline):
        self.deadline = deadline
        self.nodes = 0

    def search(self, board, side, depth, alpha, beta, passed=False):
        self.nodes += 1
        if self.nodes % 256 == 0 and time.time() > self.deadline:
            raise _Timeout()
        opts = moves(board, side)
        if not opts:
            if passed or not moves(board, other(side)):
                diff = board.count(side) - board.count(other(side))
                return BIG * (diff > 0) - BIG * (diff < 0) + diff
            return -self.search(board, other(side), depth, -beta, -alpha, True)
        if depth == 0:
            return evaluate(board, side)
        opts.sort(key=lambda s: -WEIGHTS[s])
        for s in opts:
            nb, _ = place(board, s, side)
            score = -self.search(nb, other(side), depth - 1, -beta, -alpha)
            if score >= beta:
                return beta
            alpha = max(alpha, score)
        return alpha


def choose(board, side=EMKAY, level="normal", seed=0, budget=None):
    """The square Emkay places on, or None to pass."""
    rng = random.Random(seed)
    opts = moves(board, side)
    if not opts:
        return None
    depth, seconds = LEVELS.get(level, LEVELS["normal"])
    searcher = Searcher(time.time() + (budget or seconds))
    if level == "easy":  # greedy now and then, the corners when it sees them
        if rng.random() < 0.5:
            return max(opts, key=lambda s: len(flips(board, s, side)) + rng.random())
        return max(opts, key=lambda s: WEIGHTS[s] + rng.randint(-15, 15))
    opts = sorted(opts, key=lambda s: -WEIGHTS[s] + rng.random())
    best = opts[0]
    for d in range(1, depth + 1):
        try:
            alpha, current = -BIG * 2, None
            for s in [best] + [o for o in opts if o != best]:
                nb, _ = place(board, s, side)
                score = -searcher.search(nb, other(side), d - 1, -BIG * 2, -alpha)
                if current is None or score > alpha:
                    alpha, current = score, s
            best = current
        except _Timeout:
            break
    return best


def new_game(level="normal", first=YOU, seed=None):
    return {"board": start_board(), "turn": first, "first": first, "moves": 0, "last": None, "over": None,
            "prev": None, "level": level if level in LEVELS else "normal",
            "seed": random.randrange(10 ** 6) if seed is None else seed}


SQUARE = re.compile(r"(?<![a-z])([a-h]) ?([1-8])(?![0-9])")


class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, capital=True, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        if re.match(r"[a-h][1-8](?![0-9])", text):  # a square stays small: "d4 is taken"
            return text
        return text[:1].upper() + text[1:] if capital else text

    def _norm(self, utterance):
        from .spoken_numbers import _normalize
        return f" {_normalize(utterance)} "

    def _said(self, utterance, key):
        from .spoken_numbers import _normalize
        said = self._norm(utterance)
        return any(f" {_normalize(w)} " in said for w in self.words.get(key, []))

    def listing(self, items):
        items = [str(i) for i in items]
        if not items:
            return self.say("none", capital=False)
        if len(items) == 1:
            return items[0]
        return self.say("list", capital=False, items=", ".join(items[:-1]), last=items[-1])

    def squares(self, utterance):
        """The squares said: "d3", "d three", "dee 3"."""
        from .spoken_numbers import _normalize, words_for
        said = self._norm(utterance)
        for spoken, plain in sorted(self.words.get("spoken", []), key=lambda x: -len(x[0])):
            said = re.sub(rf"(?<= ){re.escape(_normalize(spoken))}(?= )", plain, said)
        names = [(_normalize(w), n) for n, ws in words_for(self.words.get("lang", "en")).items() if 1 <= n <= 8 for w in ws]
        for word, n in sorted(set(names), key=lambda x: -len(x[0])):
            if word:
                said = re.sub(rf"(?<=[a-h] ){re.escape(word)}(?= )", str(n), said)
        said = re.sub(r"(?<![a-z])([a-h])([1-8])([^\d\s]+)", r"\1\2 \3", said)
        return [index(m.group(1) + m.group(2)) for m in SQUARE.finditer(said)]

    def status(self):
        b = self.g["board"]
        return self.say("status", you=b.count(YOU), me=b.count(EMKAY))

    def prompt(self):
        return self.say("your_turn")

    def _end(self):
        """The end, said, if neither can place; else None."""
        g = self.g
        b = g["board"]
        if moves(b, YOU) or moves(b, EMKAY):
            return None
        you, me = b.count(YOU), b.count(EMKAY)
        g["over"] = "won" if you > me else "lost" if me > you else "draw"
        return self.say({"won": "you_win", "lost": "i_win", "draw": "draw"}[g["over"]], you=you, me=me)

    def _play(self, side, sq):
        g = self.g
        g["board"], turned = place(g["board"], sq, side)
        g["moves"] += 1
        g["last"] = {"who": side, "sq": sq, "turned": turned}
        g["turn"] = other(side)
        return turned

    def _told(self, side, sq, turned):
        key = "i_place" if side == EMKAY else "you_place"
        return self.say(key, sq=name(sq), flips=self.listing(name(t) for t in sorted(turned)), n=len(turned))

    def reply(self):
        """Emkay's turns until it is yours (or the game is over)."""
        g = self.g
        out = []
        while g["turn"] == EMKAY and not g["over"]:
            sq = choose(g["board"], EMKAY, g["level"], g["seed"] + g["moves"])
            if sq is None:
                g["turn"] = YOU
                out.append(self.say("i_pass"))
                break
            out.append(self._told(EMKAY, sq, self._play(EMKAY, sq)))
            end = self._end()
            if end:
                out.append(end)
                return " ".join(out)
            if not moves(g["board"], YOU):
                out.append(self.say("you_pass"))
                g["turn"] = EMKAY
        return " ".join(out + [self.prompt()])

    def describe(self):
        g = self.g
        if g["over"]:
            return self.status()
        if g["moves"] == 0:
            intro = self.say("intro_rules")
            if g["turn"] == EMKAY:
                return intro + " " + self.say("i_start") + " " + self.reply()
            return intro + " " + self.prompt()
        if g["turn"] == EMKAY:
            return self.reply()
        text = self.status()
        if g["last"] and g["last"]["who"] == EMKAY:
            text = self._told(EMKAY, g["last"]["sq"], g["last"]["turned"]) + " " + text
        return text + " " + self.prompt()

    def handle(self, utterance):
        g = self.g
        if self._said(utterance, "help"):
            return self.say("help")
        if self._said(utterance, "undo"):
            if not g.get("prev"):
                return self.say("nothing_to_undo")
            prev = g["prev"]
            g.clear()
            g.update(prev)
            g["prev"] = None
            return self.say("undone") + " " + self.prompt()
        if self._said(utterance, "status_q"):
            return self.status() + " " + self.prompt()
        if self._said(utterance, "repeat"):
            last = g["last"]
            if last and last["who"] == EMKAY:
                return self._told(EMKAY, last["sq"], last["turned"]) + " " + self.prompt()
            return self.prompt()
        if self._said(utterance, "moves_q"):
            return self.say("can_place", squares=self.listing(name(s) for s in moves(g["board"], YOU)))
        if self._said(utterance, "hint"):
            return self.say("hint_sq", sq=name(choose(g["board"], YOU, "normal", g["seed"], budget=0.8)))
        squares = self.squares(utterance)
        if not squares:
            return self.say("say_square")
        sq = squares[-1]
        if g["board"][sq] != ".":
            return self.say("taken", sq=name(sq))
        if not flips(g["board"], sq, YOU):
            return self.say("no_flip", sq=name(sq))
        g["prev"] = {k: v for k, v in g.items() if k != "prev"}
        text = self._told(YOU, sq, self._play(YOU, sq))
        end = self._end()
        if end:
            return text + " " + end
        if not moves(g["board"], EMKAY):
            g["turn"] = YOU
            return text + " " + self.say("i_pass") + " " + self.prompt()
        return text + " " + self.reply()
