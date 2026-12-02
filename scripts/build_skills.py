"""Generate the skills card (assets/cards/skills.svg) for the profile README.

Brand logos come from Simple Icons (CC0, https://simpleicons.org), stored as
path data in scripts/icons.json. Tools and topics without a Simple Icons logo use
small line icons drawn below. Everything is rendered in the profile accent color.

Usage:  python scripts/build_skills.py [output_dir]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "assets", "cards")
ICONS = json.load(open(os.path.join(HERE, "icons.json")))

BG0, BG2, PANEL, LINE = "#000000", "#111626", "#0a0c14", "#1e2638"
ACCENT, TEXT, MUTED = "#7B97E8", "#F3F5FA", "#8A93A8"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# Line icons (24 x 24) for tools without a brand logo
DRAWN = {
    "mujoco": '<circle cx="12" cy="9" r="5"/><path d="M2 20h20M5 16.5l3-2M19 16.5l-3-2"/>',
    "cad": '<path d="M12 2.5l8.5 5v9L12 21.5l-8.5-5v-9z"/><path d="M3.5 7.5L12 12.5l8.5-5M12 12.5v9"/>',
    "print": '<path d="M7 3h10v5H7zM10 8h4l-2 4z"/><path d="M5 16h14M6 19h12M4 22h16"/>',
    "diffusion": '<circle cx="3" cy="6" r=".9"/><circle cx="6" cy="14" r=".9"/><circle cx="3.5" cy="19" r=".9"/>'
                 '<circle cx="8" cy="9" r=".9"/><path d="M11 12h3"/><path d="M13 10l2 2-2 2"/><path d="M17 19c1-5 2-9 5-14"/>',
    "kinematics": '<path d="M3 21h8M7 21v-3"/><circle cx="7" cy="16" r="2"/><path d="M8.5 14.6L14 9.5"/>'
                  '<circle cx="15.5" cy="8" r="2"/><path d="M17.5 8H22"/><path d="M19.5 5.5a3.5 3.5 0 0 1 0 5" stroke-dasharray="1.5 1.5"/>',
    "planning": '<circle cx="4" cy="19" r="2"/><circle cx="20" cy="5" r="2"/><path d="M6 19c5 0 3-7 6-7s1-7 6-7" stroke-dasharray="2.2 1.8"/>'
                '<rect x="13.5" y="15" width="5" height="5" rx="1"/>',
    "feedback": '<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M18 2.5v4h-4"/><path d="M8 12h8M12 8v8"/>',
    "estimation": '<path d="M2 20h20"/><path d="M3 19c4 0 5-13 9-13s5 13 9 13"/><path d="M12 6v14" stroke-dasharray="1.5 1.5"/>',
    "sensor": '<circle cx="12" cy="13" r="2"/><path d="M8.5 9.5a5 5 0 0 0 0 7M15.5 9.5a5 5 0 0 1 0 7M5.5 6.5a9 9 0 0 0 0 13M18.5 6.5a9 9 0 0 1 0 13"/>',
    "franka": '<path d="M5 22h8M9 22v-3"/><rect x="7" y="13" width="4" height="6" rx="1.5"/><path d="M9 13V7.3"/>'
              '<circle cx="9" cy="5.5" r="1.8"/><path d="M10.6 6.3L16.6 9.8"/><circle cx="18" cy="11" r="1.6"/>'
              '<path d="M18 12.6V16M16 16h4M16 16v2.5M20 16v2.5"/>',
    "yam": '<path d="M1.5 21h8M14.5 21h8M5.5 21v-5l3-5 2.5 3M18.5 21v-5l-3-5-2.5 3"/><circle cx="8.5" cy="11" r="1.3"/>'
           '<circle cx="15.5" cy="11" r="1.3"/>',
    "ur": '<path d="M3 22h8"/><rect x="5" y="18" width="4" height="4"/><circle cx="7" cy="15" r="2.5"/><path d="M8.5 13l5-6.3"/>'
          '<circle cx="15" cy="5" r="2.3"/><path d="M16.6 6.7L19.8 12.6"/><circle cx="20.3" cy="14.6" r="1.8"/>',
    "soarm": '<path d="M4 21h11M7 21v-3h4v3"/><path d="M9 18l-2-7 8-3"/><circle cx="7" cy="11" r="1.2"/><path d="M15 8l4.5 1M15 8l3.5 3.5"/>',
    "fanuc": '<path d="M3 22h12"/><rect x="5" y="18" width="8" height="4" rx="1"/><path d="M8.5 18L7 11l8.5-4"/>'
             '<circle cx="7" cy="11" r="2"/><circle cx="16.5" cy="7" r="1.6"/><path d="M18 7.6L21 10v3"/>',
    "scara": '<path d="M3 22h8M7 22V7.5"/><circle cx="7" cy="6" r="1.5"/><path d="M8.5 6h4"/><circle cx="14" cy="6.5" r="1.5"/>'
             '<path d="M15.5 7h4.5M20 7v9M18.5 16h3"/>',
    "rl": '<rect x="2" y="3" width="8" height="6" rx="1.5"/><rect x="14" y="15" width="8" height="6" rx="1.5"/>'
          '<path d="M10 6h8v7M16 11l2 2 2-2M14 18H6v-7M4 13l2-2 2 2"/>',
    "vlm": '<path d="M4 3h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-9l-5 4v-4H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/>'
           '<path d="M6 9.5c2-3 4-3.5 6-3.5s4 .5 6 3.5c-2 3-4 3.5-6 3.5s-4-.5-6-3.5z"/><circle cx="12" cy="9.5" r="1.4"/>',
    "coppelia": '<path d="M2 17l10 5 10-5-10-5z"/><path d="M9 8.5l3-1.5 3 1.5V12l-3 1.5L9 12z"/><path d="M9 8.5l3 1.5 3-1.5M12 10v3.5"/>',
    "hpc": '<rect x="4" y="2" width="16" height="6" rx="1"/><rect x="4" y="9" width="16" height="6" rx="1"/>'
           '<rect x="4" y="16" width="16" height="6" rx="1"/><path d="M7 5h1M7 12h1M7 19h1M11 5h6M11 12h6M11 19h6"/>',
    "scope": '<rect x="2" y="4" width="20" height="14" rx="2"/><path d="M5 13h3l2-5 3 8 2-4h4"/><path d="M8 22h8M12 18v4"/>',
}

GROUPS = [
    ("ROBOT LEARNING", [("pytorch", "PyTorch"), ("huggingface", "LeRobot"), ("diffusion", "Diffusion policy"),
                        ("rl", "RL (PPO)"), ("vlm", "VLM agents"), ("opencv", "OpenCV")]),
    ("SIMULATION", [("nvidia", "Isaac Sim / Lab"), ("mujoco", "MuJoCo"), ("coppelia", "CoppeliaSim"),
                    ("ros", "ROS 2")]),
    ("ROBOTS", [("franka", "Franka Panda"), ("yam", "YAM bimanual"), ("ur", "UR5e"), ("soarm", "SO-ARM 101"),
                ("fanuc", "FANUC"), ("scara", "Yamaha SCARA")]),
    ("CONTROL", [("kinematics", "Kinematics"), ("planning", "Motion planning"), ("feedback", "Feedback control"),
                 ("estimation", "State estimation")]),
    ("EMBEDDED", [("python", "Python"), ("c", "C"), ("cplusplus", "C++"), ("arduino", "Arduino"),
                  ("raspberrypi", "Raspberry Pi"), ("sensor", "Sensors")]),
    ("ENGINEERING", [("cad", "CAD"), ("print", "3D printing"), ("scope", "Hardware debugging"), ("hpc", "HPC / Slurm")]),
]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def icon(key, x, y, size=34):
    s = size / 24
    if key in DRAWN:
        return (f'<g transform="translate({x},{y}) scale({s:.3f})" fill="none" stroke="{ACCENT}" '
                f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{DRAWN[key]}</g>')
    return f'<path transform="translate({x},{y}) scale({s:.3f})" fill="{ACCENT}" d="{ICONS[key]}"/>'


def build():
    W, PW, PH, GAP = 1064, 496, 116, 16
    parts = []
    for gi, (label, tools) in enumerate(GROUPS):
        px, py = 28 + (gi % 2) * (PW + GAP), 92 + (gi // 2) * (PH + GAP)
        parts.append(f'<rect x="{px}" y="{py}" width="{PW}" height="{PH}" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
                     f'<text x="{px + 18}" y="{py + 26}" class="mono" fill="{ACCENT}" font-size="11" letter-spacing="2">{label}</text>')
        x, tw = px + 12, (PW - 24) / len(tools)  # equal slots across the panel
        for key, name in tools:
            parts.append(f'<g><title>{esc(name)}</title>{icon(key, x + tw / 2 - 17, py + 40)}'
                         f'<text x="{x + tw / 2}" y="{py + 96}" class="sans" fill="{TEXT}" font-size="11" text-anchor="middle">{esc(name)}</text></g>')
            x += tw
    H = 92 + 3 * (PH + GAP) + 12
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Skills</title>
<desc id="d">{esc("; ".join(l.title() + ": " + ", ".join([n for _, n in tl]) for l, tl in GROUPS))}</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<style>.sans{{font-family:{SANS};}} .mono{{font-family:{MONO};}}</style></defs>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="url(#bg)" stroke="{LINE}"/>
<text x="28" y="38" class="mono" fill="{ACCENT}" font-size="12" letter-spacing="2.5">TOOLKIT</text>
<text x="27" y="66" class="sans" fill="{TEXT}" font-size="22" font-weight="700">Skills</text>
{"".join(parts)}
</svg>
'''
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "skills.svg"), "w") as f:
        f.write(svg)
    print("wrote", os.path.join(OUT, "skills.svg"))


if __name__ == "__main__":
    build()
