"""Reversi: the rules, Emkay's play and the game by voice in every language."""
import xml.etree.ElementTree as ET

import pytest

from conftest import LANGS, words_for
from ovos_skill_reversi import engine as E
from ovos_skill_reversi.picture import compose


def sq(*names):
    return [E.index(n) for n in names]


def test_start_and_opening_moves():
    b = E.start_board()
    assert b.count(E.YOU) == 2 and b.count(E.EMKAY) == 2
    assert sorted(E.moves(b, E.YOU)) == sorted(sq("d3", "c4", "f5", "e6"))
    assert E.flips(b, E.index("d3"), E.YOU) == sq("d4")


def test_flips_in_several_lines():
    b = ["."] * 64
    for n in ("a1", "a8", "h1"):
        b[E.index(n)] = E.YOU
    for n in ("a2", "a3", "b2", "c3", "b1"):
        b[E.index(n)] = E.EMKAY
    b = "".join(b)
    # a disc on d4 turns c3 and b2 (towards a1) only
    assert sorted(E.flips(b, E.index("d4"), E.YOU)) == sorted(sq("b2", "c3"))
    # a4 turns a3 and a2 down to a1
    assert sorted(E.flips(b, E.index("a4"), E.YOU)) == sorted(sq("a2", "a3"))


def test_pass_and_end():
    b = "".join(E.YOU if i < 63 else "." for i in range(64))
    assert E.moves(b, E.YOU) == [] and E.moves(b, E.EMKAY) == []


@pytest.mark.parametrize("level", ["normal", "hard"])
def test_emkay_takes_a_corner(level):
    b = ["."] * 64
    b[E.index("b2")] = E.YOU
    b[E.index("c3")] = E.EMKAY
    b[E.index("d4")] = E.YOU
    b[E.index("e5")] = E.YOU
    b = "".join(b)
    # white on c3: a1 is not reachable for white; set up so white can take a1 over b2
    b = b[:E.index("c3")] + E.EMKAY + b[E.index("c3") + 1:]
    assert E.choose(b, E.EMKAY, level, 1, budget=1.0) == E.index("a1")


def game(lang="en-US", first=E.YOU, level="normal"):
    g = E.new_game(level, first, seed=1)
    return g, E.Game(g, words_for(lang))


def test_a_move_by_voice():
    g, play = game()
    said = play.handle("d3")
    assert said.startswith("You place on d3 and turn d4.") and "I place on" in said
    assert g["turn"] == E.YOU and g["moves"] == 2


def test_spoken_square():
    g, play = game()
    play.handle("c four")
    assert g["board"][E.index("c4")] == E.YOU


def test_bad_squares():
    g, play = game()
    assert "taken" in play.handle("d4")
    assert "no discs" in play.handle("a1")
    assert "square" in play.handle("hello")


def test_where_can_i_place_and_hint():
    g, play = game()
    said = play.handle("where can i place")
    assert all(n in said for n in ("d3", "c4", "f5", "e6"))
    assert play.handle("hint").startswith("Try ")


def test_undo():
    g, play = game()
    before = g["board"]
    play.handle("d3")
    assert "took back" in play.handle("undo") and g["board"] == before
    assert "nothing" in play.handle("undo")


def test_a_whole_game_ends():
    g, play = game(level="easy")
    for _ in range(80):
        if g["over"]:
            break
        opts = E.moves(g["board"], E.YOU)
        if not opts:
            break
        play.handle(E.name(opts[0]))
    assert g["over"] in ("won", "lost", "draw") or not E.moves(g["board"], E.YOU)


def test_emkay_can_begin():
    g, play = game(first=E.EMKAY)
    said = play.describe()
    assert "I begin." in said and g["turn"] == E.YOU and g["board"].count(E.EMKAY) == 4


def test_pictures_draw():
    g, play = game()
    play.handle("d3")
    for portrait in (False, True):
        ET.fromstring(compose(g, words_for("en-US"), "Reversi", portrait=portrait))


@pytest.mark.parametrize("lang", LANGS)
def test_every_language(lang):
    w = words_for(lang)
    g, play = game(lang)
    play.handle(w["store"]["examples"][1])
    assert g["board"][E.index("d3")] == E.YOU, lang
    g, play = game(lang)
    play.handle(w["store"]["examples"][2])
    assert g["board"][E.index("c4")] == E.YOU, lang
    values = dict(items="a", last="b", sq="d3", flips="d4", n=1, you=1, me=2, squares="x")
    for text in w["say"].values():
        text.format(**values)
