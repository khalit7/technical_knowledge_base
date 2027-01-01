"""A chart of invented numbers, with a question that needs it and one that does not. python3 chart.py writes chart.svg."""
import os
SOLD = dict(Jan=30, Feb=45, Mar=70, Apr=40, May=85, Jun=110, Jul=150, Aug=135, Sep=75, Oct=55, Nov=25, Dec=60)
NEEDS = dict(q="In which month did the kiosk sell less than in the month before, although spring had begun?", options=dict(A="March", B="April", C="May", D="June"), key="B", why="April (40) is below March (70). Without the picture nothing points to April: a guess is right one time in four.")
NEEDS_NOT = dict(q="The chart shows how many ice creams a kiosk in Oslo sold in each month. In which month did it sell most?", options=dict(A="January", B="November", C="July", D="February"), key="C", why="Anybody who knows summer answers July without looking.")


def svg():
    W, H, b = 560, 250, ''
    for i, (m, v) in enumerate(SOLD.items()):
        x = 46 + i * 42; h = v * 1.2; b += f'<rect x="{x}" y="{215 - h:g}" width="28" height="{h:g}" fill="#2f6fb5"/><text x="{x + 14}" y="233" text-anchor="middle" font-size="12">{m}</text>'
    for v in (0, 50, 100, 150): b += f'<path d="M40 {215 - v * 1.2:g}H552" stroke="#999" stroke-width=".6"/><text x="34" y="{219 - v * 1.2:g}" text-anchor="end" font-size="12">{v}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="sans-serif"><rect width="{W}" height="{H}" fill="#fff"/><text x="8" y="16" font-size="13">Ice creams sold, in hundreds (invented)</text>{b}</svg>'


if __name__ == '__main__': open(os.path.dirname(os.path.realpath(__file__)) + '/chart.svg', 'w').write(svg())
