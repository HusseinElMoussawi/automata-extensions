"""Génère les images du README (docs/img/).

Usage : python tools/build_assets.py   (nécessite Graphviz et Pillow)
"""

import io
from pathlib import Path

from PIL import Image

from automata_extensions import ContextFreeGrammar, Regex
from automata_extensions.fa.mixins.visualisation import render_dot

IMG = Path(__file__).resolve().parents[1] / "docs" / "img"


def main() -> None:
    IMG.mkdir(parents=True, exist_ok=True)
    nfa = Regex("(a|b)*abb").to_glushkov_nfa()
    nfa.svg(IMG / "nfa_abb.svg")
    dfa = nfa.determinize().minimize().relabel()
    dfa.svg(IMG / "dfa_abb_minimal.svg")
    Regex("(a|b)*abb").to_dfa().svg(IMG / "automate_des_derivees.svg")
    tree = ContextFreeGrammar.from_string("E -> E+T | T\nT -> T*F | F\nF -> (E) | a").parse("a+a*a")
    tree.svg(IMG / "arbre_derivation.svg")

    # GIF animé de l'exécution sur « babb » (une image par étape)
    word = "babb"
    trace = dfa.run(word)
    frames = []
    previous = None
    for i, state in enumerate(trace.configurations):
        edges = [(previous, word[i - 1], state)] if i else []
        title = f"lu : {word[:i] or 'ε'}   reste : {word[i:] or 'ε'}"
        if i == len(word):
            title += "   ⇒ accepté" if trace.accepted else "   ⇒ rejeté"
        png = render_dot(dfa.to_dot(highlight={state}, highlight_edges=edges, title=title)
                         .replace("digraph automaton {", "digraph automaton {\n  dpi=110;"),
                         "png")
        frames.append(Image.open(io.BytesIO(png)).convert("RGB"))
        previous = state
    width = max(f.width for f in frames)
    height = max(f.height for f in frames)
    canvas = []
    for f in frames:
        c = Image.new("RGB", (width, height), "white")
        c.paste(f, ((width - f.width) // 2, (height - f.height) // 2))
        canvas.append(c)
    canvas[0].save(IMG / "execution.gif", save_all=True, append_images=canvas[1:],
                   duration=[1100] * (len(canvas) - 1) + [2200], loop=0)
    print("images écrites dans", IMG)


if __name__ == "__main__":
    main()
