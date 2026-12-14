# Activity icons v2: 128-unit drawings, flat but with real proportions and poses.
SKY, SUN, SEA, SEA2, DEEP, SAND, FIG, FIG2, GEAR, WH, DK = "#d3effa", "#ffd36e", "#7fcdec", "#56b3db", "#2f86b0", "#f2d28b", "#16454c", "#24636a", "#f4835f", "#ffffff", "#0b2f35"
def tile(uid, sea_y, inner, sky=SKY):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><defs><clipPath id="k{uid}"><rect width="128" height="128" rx="30"/></clipPath>'
            f'<linearGradient id="w{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SEA}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient></defs>'
            f'<g clip-path="url(#k{uid})"><rect width="128" height="128" fill="{sky}"/><rect y="{sea_y}" width="128" height="{128-sea_y}" fill="url(#w{uid})"/>{inner}</g></svg>')
def crest(y, c=WH, w=3, op=1):
    return f'<path d="M-6 {y} q6 -4 12 0 t12 0 t12 0 t12 0 t12 0 t12 0 t12 0 t12 0 t12 0 t12 0 t12 0 t12 0" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'
limb = lambda d, w=7, c=FIG: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
sun = lambda x=100, y=24, r=10: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SUN}"/>'
mokolii = lambda x, y, s=1: f'<path d="M{x-14*s} {y} C{x-8*s} {y-3*s} {x-6*s} {y-6*s} {x-4*s} {y-12*s} C{x-3*s} {y-16*s} {x+3*s} {y-16*s} {x+4*s} {y-12*s} C{x+6*s} {y-6*s} {x+8*s} {y-3*s} {x+14*s} {y} Z" fill="#5f9fa3"/>'
fish = lambda x, y, s=1, c=SAND, flip=False: (f'<g transform="translate({x} {y}) scale({-s if flip else s} {s})"><path d="M-10 0 C-4 -7 8 -7 12 0 C8 7 -4 7 -10 0 Z M-10 0 L-17 -6 L-15 0 L-17 6 Z" fill="{c}"/><circle cx="7" cy="-1.5" r="1.4" fill="{DK}"/></g>')

ICONS = {}
# 1. Bay fishing: angler standing on the shore, casting
ICONS["fishing"] = ("Bay fishing", tile("a", 70, f'''{sun()}{mokolii(96, 70, .9)}
 <path d="M-4 100 C20 88 40 86 58 92 L58 132 L-4 132 Z" fill="{SAND}"/>{crest(78, WH, 2.4, .8)}
 <circle cx="30" cy="44" r="7" fill="{FIG}"/><path d="M23 41 h15 l-2 -4 h-11 z" fill="{GEAR}"/>
 <path d="M23 53 Q30 49 37 53 L39 77 Q30 80 22 77 Z" fill="{FIG}"/>
 {limb("M35 56 L46 63 L54 58")}{limb("M26 77 L22 98")}{limb("M35 77 L41 97")}
 <path d="M54 58 Q80 14 116 22" fill="none" stroke="{DK}" stroke-width="2.6" stroke-linecap="round"/>
 <path d="M116 22 Q118 50 106 84" fill="none" stroke="{DK}" stroke-width=".9"/>
 <circle cx="106" cy="84" r="3" fill="{GEAR}"/>{fish(92, 106, 1.1)}'''))
# 2. Snorkel: swimmer face-down at the surface, mask and snorkel, fins
ICONS["snorkel"] = ("Snorkel", tile("b", 52, f'''{sun(22, 22, 9)}
 <path d="M8 128 C14 104 22 100 28 112 C32 96 42 98 44 128 Z" fill="#f4a08a"/><path d="M96 128 C98 110 108 104 114 114 C118 104 126 108 128 128 Z" fill="#5cc0ae"/>
 <ellipse cx="62" cy="62" rx="26" ry="7" fill="{FIG}"/>
 {limb("M40 62 L22 66", 7)}{limb("M40 60 L22 58", 7)}<path d="M22 66 L8 74 L12 64 Z M22 58 L6 54 L12 62 Z" fill="{GEAR}"/>
 {limb("M82 60 L100 64", 6)}
 <circle cx="90" cy="56" r="8" fill="{FIG}"/><rect x="88" y="56" width="11" height="7" rx="2.5" fill="{WH}" stroke="{DK}" stroke-width="1.6"/>
 <path d="M86 52 C86 44 88 36 92 30" fill="none" stroke="{GEAR}" stroke-width="4" stroke-linecap="round"/>
 <rect y="58" width="128" height="70" fill="{SEA2}" opacity=".35"/>{crest(54, WH, 2.4)}
 {fish(70, 98, .9, SAND, True)}{fish(48, 112, .6, "#ffe9a8")}'''))
# 3. Spearfishing: freediver heading down with a speargun toward a fish
ICONS["spear"] = ("Spearfish / dive", tile("c", 14, f'''{crest(14, WH, 2.4)}
 <path d="M-4 128 C10 108 26 112 34 120 C46 104 60 108 70 128 Z" fill="#3b7f86"/><path d="M78 128 C88 114 104 112 132 120 V128 Z" fill="#3b7f86"/>
 <path d="M30 34 L4 20 L8 30 Z M34 40 L10 40 L14 47 Z" fill="{GEAR}"/>
 {limb("M30 34 L48 50", 6)}{limb("M34 40 L50 54", 6)}
 <path d="M44 44 Q58 50 70 66 L62 72 Q50 58 40 52 Z" fill="{FIG}"/>
 <circle cx="72" cy="72" r="7" fill="{FIG}"/><rect x="72" y="69" width="8" height="7" rx="2" fill="{WH}" stroke="{DK}" stroke-width="1.4" transform="rotate(40 76 72)"/>
 {limb("M68 66 L82 80", 5)}<path d="M80 78 L116 108" stroke="{DK}" stroke-width="3" stroke-linecap="round"/><path d="M116 108 l-7 -1 M116 108 l-1 -7" stroke="{DK}" stroke-width="2.4" stroke-linecap="round"/>
 {fish(104, 92, 1.1)}<circle cx="78" cy="56" r="2" fill="{WH}" opacity=".7"/><circle cx="82" cy="48" r="1.4" fill="{WH}" opacity=".7"/>'''))
# 4. Sandbar: standing thigh-deep with a drink, Mokoliʻi on the horizon
ICONS["sandbar"] = ("Sandbar hang", tile("d", 66, f'''{sun()}{mokolii(26, 66, 1.1)}
 <circle cx="62" cy="34" r="7" fill="{FIG}"/><path d="M55 30 a7 7 0 0 1 14 0 z" fill="{GEAR}"/>
 <path d="M55 44 Q62 40 69 44 L71 70 Q62 73 53 70 Z" fill="{FIG}"/>
 {limb("M68 47 L78 40 L80 32", 6)}<rect x="76" y="22" width="8" height="11" rx="2" fill="{GEAR}"/><rect x="76" y="25" width="8" height="2" fill="{WH}"/>
 {limb("M56 48 L50 62", 6)}{limb("M57 70 L56 96")}{limb("M67 70 L69 96")}
 <rect y="80" width="128" height="48" fill="{SEA}" opacity=".88"/><ellipse cx="64" cy="112" rx="60" ry="10" fill="{SAND}" opacity=".85"/>{crest(80, WH, 2.4)}'''))
# 5. Tube float: lounging in a ring, legs over the front
ICONS["tube"] = ("Tube float", tile("e", 66, f'''{sun()}
 <ellipse cx="60" cy="78" rx="34" ry="12" fill="{GEAR}"/><ellipse cx="60" cy="76" rx="18" ry="5" fill="{SEA2}"/>
 <path d="M30 74 Q60 86 90 74" fill="none" stroke="#ffb59a" stroke-width="3" stroke-linecap="round"/>
 <circle cx="44" cy="52" r="7" fill="{FIG}"/><rect x="40" y="49" width="10" height="3.6" rx="1.8" fill="{DK}"/>
 <path d="M44 60 Q54 60 64 72 L54 78 Q46 70 40 62 Z" fill="{FIG}"/>
 {limb("M46 62 L30 70", 5.5)}{limb("M60 70 L84 66 L98 72", 6.5)}{limb("M58 74 L84 72 L100 78", 6.5)}
 {crest(92, WH, 2.4)}{crest(106, WH, 2, .6)}'''))
# 6. Offshore boat: center console with T-top and outriggers, birds working
ICONS["offshore"] = ("Offshore boat", tile("f", 76, f'''
 <path d="M14 20 q4 -4 8 0 q4 -4 8 0 M38 12 q3 -3 6 0 q3 -3 6 0" fill="none" stroke="{DK}" stroke-width="2" stroke-linecap="round"/>
 <path d="M58 60 L30 18 M66 60 L100 14" stroke="{DK}" stroke-width="2" stroke-linecap="round"/>
 <path d="M52 50 h28 l-3 -4 h-22 z" fill="{WH}" stroke="{DK}" stroke-width="1.6"/><path d="M56 50 v12 M76 50 v12" stroke="{DK}" stroke-width="2"/>
 <rect x="59" y="56" width="14" height="10" rx="2" fill="{FIG2}"/><rect x="62" y="57" width="8" height="4" rx="1" fill="{SKY}"/>
 <path d="M14 66 H104 Q114 66 118 62 L108 80 H24 Z" fill="{WH}" stroke="{DK}" stroke-width="2.2" stroke-linejoin="round"/>
 <path d="M24 72 H110" stroke="#5cc0ae" stroke-width="3"/><rect x="8" y="62" width="8" height="16" rx="2" fill="{DK}"/>
 {crest(84, WH, 2.4)}{crest(98, WH, 2, .6)}<path d="M4 80 L-6 84 M8 86 L-4 92" stroke="{WH}" stroke-width="2" stroke-linecap="round" opacity=".7"/>'''))
# 7. SUP: paddler standing, knees soft, blade in the water
ICONS["sup"] = ("SUP", tile("g", 84, f'''{sun()}{mokolii(24, 84, .8)}
 <circle cx="58" cy="26" r="7" fill="{FIG}"/>
 <path d="M51 36 Q58 32 65 36 L66 60 Q58 63 50 60 Z" fill="{FIG}"/>
 {limb("M52 61 L48 72 L52 86")}{limb("M64 61 L68 72 L66 86")}
 {limb("M63 40 L74 34", 6)}{limb("M54 42 L70 52 L80 52", 6)}
 <path d="M76 20 L90 100" stroke="{DK}" stroke-width="3" stroke-linecap="round"/><path d="M87 92 L92 112 L97 104 Z" fill="{DK}"/>
 <path d="M16 88 Q60 82 106 88 Q60 94 16 88 Z" fill="{SAND}" stroke="{DK}" stroke-width="1.4"/>{crest(98, WH, 2.4)}'''))
# 8. Kayak: paddler mid-stroke in a sit-on-top
ICONS["kayak"] = ("Kayak", tile("h", 78, f'''{sun()}{mokolii(104, 78, .9)}
 <circle cx="62" cy="48" r="7" fill="{FIG}"/><path d="M55 46 a7 7 0 0 1 14 0 z" fill="{GEAR}"/>
 <path d="M55 58 Q62 54 69 58 L68 78 L56 78 Z" fill="{FIG}"/>
 {limb("M57 62 L48 66", 5.5)}{limb("M67 62 L76 70", 5.5)}
 <path d="M22 50 L102 84" stroke="{DK}" stroke-width="3" stroke-linecap="round"/>
 <ellipse cx="20" cy="49" rx="4" ry="8" transform="rotate(-67 20 49)" fill="{DK}"/><ellipse cx="104" cy="85" rx="4" ry="8" transform="rotate(-67 104 85)" fill="{DK}"/>
 <path d="M10 80 Q64 70 120 80 Q64 92 10 80 Z" fill="{GEAR}"/><path d="M52 78 h20" stroke="{DK}" stroke-width="3" stroke-linecap="round"/>
 {crest(92, WH, 2.4)}<path d="M100 92 q4 -6 8 0" fill="none" stroke="{WH}" stroke-width="2"/>'''))
# 9. Outrigger canoe: hull, ama on two iako, three paddlers in stroke
ICONS["canoe"] = ("Outrigger canoe", tile("i", 74, f'''{sun()}{mokolii(22, 74, .8)}
{"".join(f'<circle cx="{x}" cy="58" r="5" fill="{FIG}"/><path d="M{x-5} 64 Q{x} 61 {x+5} 64 L{x+5} 76 L{x-5} 76 Z" fill="{FIG}"/><path d="M{x+2} 62 L{x+10} 90" stroke="{DK}" stroke-width="2.2" stroke-linecap="round"/><ellipse cx="{x+11}" cy="92" rx="2.4" ry="5" transform="rotate(-20 {x+11} 92)" fill="{DK}"/>' for x in (46, 66, 86))}
 <path d="M8 76 Q64 70 122 74 L114 84 Q64 88 14 84 Z" fill="{GEAR}"/>
 <path d="M34 78 L26 96 M60 78 L54 96" stroke="{DK}" stroke-width="2.6" stroke-linecap="round"/>
 <path d="M14 96 Q40 92 70 96 Q40 100 14 96 Z" fill="{WH}" stroke="{DK}" stroke-width="1.4"/>{crest(104, WH, 2.4)}'''))
# 10. Kite / wing foil: rider on a board, kite up high, lines
ICONS["kite"] = ("Kite / wing foil", tile("j", 84, f'''
 <path d="M60 10 Q92 0 120 22 L112 28 Q90 14 66 18 Z" fill="{GEAR}"/><path d="M66 18 Q90 14 112 28" fill="none" stroke="{DK}" stroke-width="1.6"/>
 <path d="M64 17 L56 54 M114 26 L60 56" stroke="{DK}" stroke-width=".9"/>
 <circle cx="50" cy="46" r="7" fill="{FIG}"/>
 <path d="M44 55 Q50 52 56 56 L54 74 Q47 76 41 72 Z" fill="{FIG}"/>
 {limb("M53 58 L60 56", 5.5)}{limb("M44 60 L56 56", 5.5)}{limb("M44 72 L34 86")}{limb("M53 73 L58 86")}
 <path d="M22 88 Q46 82 70 86 L68 90 Q46 92 22 92 Z" fill="{WH}" stroke="{DK}" stroke-width="1.4"/>
 {crest(96, WH, 2.4)}<path d="M18 92 q-8 -2 -14 4 M20 96 q-8 2 -16 8" fill="none" stroke="{WH}" stroke-width="2" stroke-linecap="round"/>'''))
# 11. Sailing: small catamaran, mainsail and jib
ICONS["sailing"] = ("Sailing", tile("k", 80, f'''{sun(24, 24, 9)}{mokolii(104, 80, .8)}
 <path d="M62 14 L62 72 L28 72 Z" fill="{WH}" stroke="{DK}" stroke-width="1.6" stroke-linejoin="round"/>
 <path d="M66 22 L66 70 L92 70 Z" fill="{GEAR}"/><path d="M62 12 V76" stroke="{DK}" stroke-width="2.4"/>
 <path d="M20 76 H100 L94 84 H26 Z" fill="{FIG2}"/><path d="M26 84 H94" stroke="{DK}" stroke-width="2"/>
 {crest(90, WH, 2.4)}{crest(104, WH, 2, .6)}'''))
# 12. Torching: night reef walk with a lantern at low tide
ICONS["torch"] = ("Torching / night", tile("l", 86, f'''
 <circle cx="98" cy="22" r="10" fill="#f4f1dc"/><circle cx="104" cy="18" r="9" fill="#123a52"/>
 <circle cx="20" cy="18" r="1.4" fill="{WH}"/><circle cx="40" cy="30" r="1" fill="{WH}"/><circle cx="70" cy="12" r="1.2" fill="{WH}"/>
 <circle cx="50" cy="80" r="30" fill="{SUN}" opacity=".18"/>
 <circle cx="44" cy="42" r="7" fill="#4f8f96"/><path d="M37 52 Q44 48 51 52 L52 76 Q44 79 36 76 Z" fill="#4f8f96"/>
 {limb("M50 56 L60 66", 5.5, "#4f8f96")}<path d="M60 66 v6" stroke="{DK}" stroke-width="2"/><rect x="56" y="70" width="9" height="12" rx="2" fill="{SUN}"/>
 {limb("M38 56 L30 70 L22 66", 5.5, "#4f8f96")}{limb("M40 76 L38 98", 7, "#4f8f96")}{limb("M49 76 L52 98", 7, "#4f8f96")}
 <rect y="92" width="128" height="36" fill="#2f86b0" opacity=".9"/><path d="M0 100 C30 94 70 104 128 98" fill="none" stroke="{SUN}" stroke-width="2" opacity=".6"/>''', sky="#123a52"))
