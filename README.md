# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-reversi/main/icon.png' card_color='#166534' width='50' height='50' style='vertical-align:bottom'/> Reversi

**Reversi against Emkay, by voice.** The squares are named as in chess – column a to h, row 1 to 8 –
so a move is just *"d3"*. You place black, Emkay places white and tells the square and every disc it
turns, so you can play on the screen – or on your own board, and place and turn Emkay's discs as it
says. Easy, normal or hard; you start, or Emkay does. Made for [Emkay](https://emkay.ai), works on
any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-reversi/main/screenshot.png' alt='Reversi on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-reversi/main/screenshot-portrait.png' alt='Reversi on a standing screen' height='300'/>

## Examples

```
"play reversi"                  "start reversi over"
"d3"    "c four"    "f 5"
"where can I place?"            "what was your move?"      "how many discs?"
"give me a hint"                "undo"
"play an easy reversi"          "play reversi, you start"
"show the rules"                "help"                     "stop playing"

"spil reversi", "d3", "c fire", "hvor kan jeg lægge", "giv mig et tip",
"fortryd", "spil reversi, du starter", "vis reglerne"                        (Danish)
```

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too.

- You place black and begin; Emkay places white. Four discs stand in the middle at the start.
- Place a disc so that one or more of Emkay's discs lie in a straight line between it and a disc of
  yours – across, up or on the slant. Those discs turn to your colour.
- Every move must turn at least one disc. If you cannot, you pass – and so does Emkay.
- When neither can place, the game is over: most discs wins.

## On a real board

Emkay tells its move in full – *"I place on c5 and turn d5."* – so you can do it for it. On the
screen the disc it placed is ringed in gold, the discs it turned get a gold dot, and small dots show
where you can place. *"Where can I place?"* reads them out.

## Emkay's play

Emkay looks ahead with a minimax search (alpha-beta) that values corners, edges and how many moves
each side has left – and only the count of discs near the end. On *easy* it is greedy now and then;
on *normal* it looks up to four moves ahead and on *hard* up to seven, as far as the time allows
(about one and a half and three seconds). *"Give me a hint"* asks it for a good square of yours, and
*undo* takes back your last move and Emkay's.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Reversi is a common play skill
too: when OCP searches for "reversi", the skill answers with the game (`MediaType.GAME`), and OCP
hands it over. When the game ends, OCP is told, so *pause*, *next* and *play* are the music's again.

## Saved as you go

After every move the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play reversi* goes on where you were. *Start reversi over* starts again.

## Pictures

A green board with the columns and rows written along the edges, black and white discs, the last
move marked. One plain SVG, so it shows on every screen, the Mark II's too. On a standing screen –
Emkay on a phone – the board stands too. No background music.

## Settings

In the control panel (*Reversi*, under Everyday): the game on now or the saved one, start it on the
device, start over, stop – and **Show pictures** and **Layout** (`auto`, `portrait`, `landscape`).

**Time to think** (`answer_seconds`, 60 seconds): your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## For developers

The rules and Emkay's play (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("d3")`. The game is a small dict that is saved as JSON. The words of
each language are in `locale/<lang>/reversi.json`; spoken numbers are in `spoken_numbers.py`.
`boardgame.py` is what every board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #boardgame #reversi #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-reversi/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
