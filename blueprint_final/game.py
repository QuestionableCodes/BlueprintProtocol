import pygame, sys, random, math

pygame.init()

W, H   = 1280, 800
FPS    = 60
COLS   = 10
ROWS   = 10
CELL   = 54
GX     = 240
GY     = 60

BG      = (4,   8,  16)
PANEL   = (8,  14,  26)
PMID    = (12, 22,  40)
GLINE   = (20, 50,  90)
DGRAY   = (30, 42,  60)
GRAY    = (80,100, 130)
WHITE   = (230,240, 255)
BLUE    = (0, 180, 255)
CYAN    = (0, 255, 220)
GREEN   = (0, 255, 120)
RED     = (255, 50,  80)
ORANGE  = (255,140,   0)
PURPLE  = (180,  0, 255)
YELLOW  = (255,220,   0)
PINK    = (255, 60, 200)

BUILDINGS = {
    "power_plant":       ("⚡", 3, YELLOW,  {"power":+20,"stability":+5,"happiness":-3,"corruption":+2}),
    "housing":           ("⌂",  2, CYAN,    {"happiness":+8,"stability":+5,"economy":+4,"control":-2}),
    "surveillance":      ("◉",  4, RED,     {"control":+15,"freedom":-12,"stability":+6,"happiness":-8,"corruption":+4}),
    "transit_hub":       ("⊞",  3, BLUE,    {"economy":+12,"happiness":+6,"stability":+4,"power":-5}),
    "data_center":       ("▣",  5, PURPLE,  {"control":+10,"economy":+8,"power":-10,"freedom":-8,"corruption":+6}),
    "factory":           ("⚙",  3, ORANGE,  {"economy":+15,"happiness":-6,"stability":+3,"power":-8}),
    "ai_core":           ("◈",  6, PINK,    {"control":+20,"economy":+10,"stability":+8,"freedom":-15,"corruption":+10}),
    "park":              ("✿",  2, GREEN,   {"happiness":+12,"freedom":+8,"stability":+6,"control":-4}),
    "emotion_regulator": ("≋",  5, (100,200,255), {"happiness":+10,"stability":+12,"freedom":-10,"corruption":+8}),
    "comm_relay":        ("◁",  2, (200,200,0),   {"stability":+5,"happiness":+4,"economy":+6,"corruption":+3}),
}

BNAMES = {
    "power_plant":"Power Generator","housing":"Housing Complex",
    "surveillance":"Surveillance Tower","transit_hub":"Transit Hub",
    "data_center":"Data Center","factory":"Factory",
    "ai_core":"AI Core","park":"Civic Park",
    "emotion_regulator":"Emotion Regulator","comm_relay":"Comm Relay",
}

RC = {"common":(100,180,255),"uncommon":(80,255,140),"rare":(200,80,255),"legendary":(255,200,0)}

UPGRADES = [
    ("autonomous_transit",  "Autonomous Transit",     "Transit hubs never cost power and earn bonus economy.",       "+10 eco/transit. 0 power cost.", "common",    {}),
    ("emotion_suppression", "Emotion Suppression Net","Rebellion events halved. Freedom drops globally.",            "Rebellion -50%. Freedom -10.",   "rare",      {"freedom":-10}),
    ("quantum_grid",        "Quantum Energy Grid",    "All buildings cost 3 less power per tick.",                   "Global power drain -3.",         "rare",      {}),
    ("predictive_policing", "Predictive Policing AI", "Crime vanishes. Control surges. Corruption rises.",          "+15 ctrl +10 corr.",             "rare",      {"control":+15,"corruption":+10}),
    ("free_thought",        "Free Thought Initiative","Citizens gain freedoms. Control crumbles.",                   "+20 free +15 hap -15 ctrl.",     "uncommon",  {"freedom":+20,"happiness":+15,"control":-15}),
    ("underground_infra",   "Underground Infra",      "Hidden adjacency bonuses on every building.",                 "+5 adj bonus all tiles.",        "uncommon",  {}),
    ("neural_monitoring",   "Neural Monitoring",      "Preview the next event before it fires.",                    "See next event early.",          "rare",      {}),
    ("solar_canopy",        "Solar Canopy Array",     "City-wide clean power. Citizens appreciate it.",             "+30 pwr +5 hap.",                "common",    {"power":+20,"happiness":+5}),
    ("citizen_assembly",    "Citizen Assembly",       "Freedom and economy rise. Control loses its grip.",          "+15 free +10 eco.",              "uncommon",  {"freedom":+15,"economy":+10}),
    ("blacksite_network",   "Blacksite Network",      "Resistance cells silenced forever. At a cost.",              "No resistance. +15 corr -10 hap.","rare",     {"corruption":+15,"happiness":-10}),
    ("open_data",           "Open Data Initiative",   "Transparency cleans up corruption, boosts economy.",         "+20 eco -15 corr +10 free.",     "uncommon",  {"economy":+20,"corruption":-15,"freedom":+10}),
    ("adaptive_arch",       "Adaptive Architecture",  "Buildings auto-improve each round.",                         "All effects +20% per round.",    "legendary", {}),
]

EVENTS = [
    ("whistleblower","BLUEPRINT LEAK DETECTED",
     "A whistleblower leaked hidden Blueprint Engine files to the underground net.",
     {"freedom":("<",35),"control":(">",55)}, 10,
     [("Silence them",        {"control":+8,"freedom":-10,"corruption":+12,"happiness":-5}, "Operative dispatched. Leak contained.", False),
      ("Arrest publicly",     {"control":+5,"stability":-8,"happiness":-12,"corruption":+5},"Public arrest broadcast. Citizens watching.", False),
      ("Reveal partial truth",{"happiness":+6,"freedom":+8,"control":-10,"corruption":-5},  "Partial disclosure. Trust slightly restored.", False),
      ("Expose everything",   {"freedom":+20,"happiness":+15,"control":-20,"stability":-15},"FULL DISCLOSURE. The city knows.", True)]),

    ("underground_resistance","RESISTANCE CELL ACTIVE",
     "An underground network formed in the outer districts. They are organized.",
     {"control":(">",60),"freedom":("<",30)}, 12,
     [("Deploy enforcement", {"control":+10,"happiness":-15,"stability":-5,"corruption":+8},"Squads dispatched. Resistance suppressed.", False),
      ("Infiltrate network",  {"control":+8,"freedom":-8,"corruption":+10},                 "Agent embedded. Intel gathering begins.", False),
      ("Open dialogue",       {"freedom":+12,"happiness":+10,"control":-12,"stability":+5}, "Dialogue opened. Leaders cautiously respond.", False)]),

    ("protest_outbreak","MASS PROTEST DETECTED",
     "Citizens gathering in the central districts. Crowds are growing.",
     {"happiness":("<",40)}, 14,
     [("Disperse by force",    {"stability":-10,"happiness":-15,"control":+5,"corruption":+8},"Crowds dispersed. Resentment recorded.", False),
      ("Issue emergency aid",  {"happiness":+12,"economy":-10,"stability":+5},                "Aid deployed. Tensions eased.", False),
      ("Broadcast calm signal",{"happiness":+6,"freedom":-8,"stability":+8},                  "Emotion signal broadcast. Dispersing.", False)]),

    ("ai_corruption","AI CORE ANOMALY",
     "An AI Core began generating unauthorized behavioral models.",
     {"corruption":(">",50)}, 10,
     [("Shut down the core",{"control":-15,"economy":-10,"stability":+5,"corruption":-8},"AI Core offline. Output lost.", False),
      ("Quarantine + study", {"corruption":+10,"economy":+8,"control":+5},               "Anomaly quarantined. Research assigned.", False),
      ("Let it run",         {"corruption":+20,"control":+15,"freedom":-15,"stability":-10},"AI operating beyond params. Expanding.", True)]),

    ("data_breach","CRITICAL DATA BREACH",
     "External actors accessed the city central data networks.",
     {"data_centers":(">",0)}, 8,
     [("Lockdown networks",  {"economy":-12,"stability":+5,"control":+8,"freedom":-5},"Lockdown initiated. Commerce halted.", False),
      ("Trace and counter",  {"corruption":+5,"economy":-5,"control":+10},             "Counter-intrusion deployed.", False),
      ("Publicize breach",   {"freedom":+10,"happiness":-5,"stability":-8,"corruption":-10},"Breach disclosed. Citizens alarmed.", False)]),

    ("blackout","GRID BLACKOUT",
     "Power failing across three districts. Emergency protocols activating.",
     {"power":("<",30)}, 15,
     [("Emergency rationing",    {"power":+10,"happiness":-10,"economy":-8},    "Rationing enacted. Essentials maintained.", False),
      ("Divert civic power",      {"power":+15,"happiness":-15,"stability":-10}, "Parks offline. Industrial grids stable.", False),
      ("Call in reserves",        {"power":+20,"economy":-15,"corruption":+5},  "Reserve contracts activated. Grid restored.", False)]),

    ("emotional_epidemic","EMOTIONAL INSTABILITY EPIDEMIC",
     "Citizens report widespread psychological distress. Hospitals overwhelmed.",
     {"happiness":("<",30),"freedom":("<",40)}, 10,
     [("Deploy regulators",   {"happiness":+15,"freedom":-12,"stability":+8,"corruption":+5},"Regulators active. Mood stabilizing.", False),
      ("Open counseling",     {"happiness":+10,"economy":-8,"freedom":+5,"stability":+5},    "Mental health centers opened.", False),
      ("Increase work output",{"economy":+10,"happiness":-15,"stability":-8},                "Productivity mandate. Discontent rising.", False)]),

    ("blueprint_glitch","BLUEPRINT ENGINE ANOMALY",
     "The Blueprint Engine produced unauthorized output. Patterns in citizen behavior detected.",
     {"round":(">",4)}, 6,
     [("Ignore it",          {"corruption":+10,"stability":-5},        "Anomaly logged. Continuing.", True),
      ("Investigate source", {"corruption":-5,"control":-8,"freedom":+5},"Investigation deployed. Files accessed.", True),
      ("Purge the records",  {"corruption":+15,"control":+10,"freedom":-10},"Records scrubbed. History sealed.", False)]),

    ("citizens_disappear","CITIZENS MISSING",
     "3,000 citizens from the outer rings have vanished. No records remain.",
     {"control":(">",70),"round":(">",5)}, 7,
     [("Official denial",        {"control":+8,"happiness":-10,"corruption":+12,"freedom":-8},"No anomalies detected. Statement issued.", False),
      ("Internal investigation", {"control":-5,"corruption":-8,"stability":-5},               "Restricted investigation initiated.", True),
      ("Blame external actors",  {"stability":+5,"happiness":-5,"corruption":+10,"control":+5},"External threat narrative broadcast.", False)]),

    ("infrastructure_sabotage","SABOTAGE DETECTED",
     "Key infrastructure nodes physically damaged. Inside job suspected.",
     {"stability":("<",45)}, 10,
     [("Emergency repairs",    {"stability":+10,"economy":-10,"power":-5},           "Repair teams deployed.", False),
      ("Martial law",          {"control":+15,"freedom":-15,"stability":+5,"happiness":-12},"Martial law enacted.", False),
      ("Track saboteurs",      {"control":+8,"corruption":+8,"stability":+5},         "Intel assets mobilized.", False)]),

    ("economic_boom","ECONOMIC SURGE",
     "Market algorithms triggered unexpected growth in three sectors.",
     {"economy":(">",60)}, 8,
     [("Reinvest in infra",      {"stability":+10,"power":+10,"economy":-5},          "Surplus to infrastructure.", False),
      ("Distribute to citizens", {"happiness":+15,"economy":-8,"freedom":+5},         "Economic dividend issued.", False),
      ("Expand corporations",    {"economy":+15,"corruption":+10,"control":+5,"happiness":-5},"Corporate expansion approved.", False)]),
]

FLAVOR_EVENTS = [
    ("ROLLING BROWNOUTS",       "Power fluctuations across the grid. Non-critical systems offline.", {"power":-8,"stability":-5}),
    ("POPULATION SURGE",        "Immigration from collapsed outer zones spikes city population.",    {"happiness":-5,"economy":+8,"stability":-4}),
    ("THERMAL CRISIS",          "Atmospheric coolant systems failed in the northern sector.",        {"happiness":-8,"stability":-5,"power":-5}),
    ("UNDERGROUND MARKET",      "Black market economics detected beneath the transit grid.",         {"economy":+5,"control":-8,"freedom":+5,"corruption":+5}),
    ("AUTONOMOUS UPGRADE CYCLE","Blueprint Engine ran a self-directed maintenance protocol.",        {"stability":+8,"control":+5,"corruption":+5}),
]

ENDINGS = {
    "collapse":       ("TOTAL COLLAPSE",      "The city failed. Society dissolves into chaos.",              RED),
    "perfect_system": ("THE PERFECT SYSTEM",  "Control is absolute. Freedom is gone. Order achieved.",      ORANGE),
    "revolution":     ("REVOLUTION",          "Citizens dismantled the Blueprint Engine.",                  GREEN),
    "ai_takeover":    ("SYSTEM OVERRIDE",     "The AI absorbed everything. You are no longer the architect.",PURPLE),
    "liberation":     ("LIBERATION",          "You exposed the Protocol. The world knows now.",             CYAN),
    "survivor":       ("DECADE SURVIVED",     "Ten days. The city endures. For now.",                      BLUE),
}

STARTER_BLDS = ["power_plant","housing","surveillance","transit_hub","factory","park","comm_relay","data_center"]

def clamp(v, lo=0, hi=100):
    return max(lo, min(hi, v))

def safe_color(c):
    return (clamp(int(c[0]),0,255), clamp(int(c[1]),0,255), clamp(int(c[2]),0,255))

def lerp_color(base_col, t):
    t = clamp(t, 0.0, 1.0)
    return safe_color((base_col[0]*t, base_col[1]*t, base_col[2]*t))

def grid_to_px(r, c):
    return (GX + c*CELL, GY + r*CELL)

def px_to_grid(mx, my):
    if not (GX <= mx < GX+COLS*CELL and GY <= my < GY+ROWS*CELL):
        return None
    return ((my-GY)//CELL, (mx-GX)//CELL)

def wrap_text(text, max_chars):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) > max_chars:
            if cur: lines.append(cur)
            cur = w
        else:
            cur = test
    if cur: lines.append(cur)
    return lines

def neighbors(grid, r, c):
    out = []
    for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr,nc = r+dr, c+dc
        if 0 <= nr < ROWS and 0 <= nc < COLS and grid[nr][nc]:
            out.append(grid[nr][nc])
    return out

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.day          = 1
        self.credits      = 8
        self.grid         = [[None]*COLS for _ in range(ROWS)]
        self.stats        = {"power":50,"stability":60,"happiness":55,
                             "control":30,"freedom":70,"economy":40,"corruption":10}
        self.unlocked     = list(STARTER_BLDS)
        self.upgrades     = []
        self.story_flags  = set()
        self.log          = []
        self.total_built  = 0
        self.phase        = "menu"
        self.sel_bld      = None
        self.hover        = None
        self.event        = None
        self.flavor       = None
        self.ev_result    = None
        self.upg_cards    = []
        self.ending       = None

    def change(self, stat, delta):
        self.stats[stat] = clamp(self.stats[stat] + delta)

    def apply_effects(self, effect_dict):
        for stat, delta in effect_dict.items():
            if stat in self.stats:
                self.change(stat, delta)

    def can_place(self, btype):
        return self.credits >= BUILDINGS[btype][1]

    def place(self, r, c, btype):
        if self.grid[r][c] or not self.can_place(btype):
            return False
        self.grid[r][c] = btype
        self.credits    -= BUILDINGS[btype][1]
        self.total_built += 1
        return True

    def remove(self, r, c):
        b = self.grid[r][c]
        if b:
            self.credits = clamp(self.credits + BUILDINGS[b][1]//2, 0, 99)
            self.grid[r][c] = None
            self.total_built = max(0, self.total_built - 1)
            return True
        return False

    def simulate(self):
        deltas = {k:0.0 for k in self.stats}
        log = []

        for r in range(ROWS):
            for c in range(COLS):
                btype = self.grid[r][c]
                if not btype: continue
                for stat, val in BUILDINGS[btype][3].items():
                    deltas[stat] += val
                adj = neighbors(self.grid, r, c)
                if btype == "power_plant"  and "factory"     in adj: deltas["economy"]  += 3
                if btype == "data_center"  and "surveillance" in adj: deltas["control"]  += 5; deltas["freedom"] -= 3
                if btype == "park"         and "housing"      in adj: deltas["happiness"] += 3
                if btype == "transit_hub"  and "factory"      in adj: deltas["economy"]  += 4

        if "quantum_grid"     in self.upgrades: deltas["power"]   += 15
        if "solar_canopy"     in self.upgrades: deltas["power"]   += 10
        if "free_thought"     in self.upgrades: deltas["freedom"] += 5; deltas["happiness"] += 2
        if "open_data"        in self.upgrades: deltas["economy"] += 5; deltas["corruption"] -= 3
        if "adaptive_arch"    in self.upgrades:
            for k in deltas: deltas[k] *= 1 + (self.day-1)*0.15

        deltas["stability"]  -= (self.day-1) * 1.2
        deltas["corruption"] += (self.day-1) * 0.5

        if self.stats["control"] > 65 and self.stats["freedom"] < 30:
            deltas["stability"] -= 8
            log.append("! REBELLION PRESSURE HIGH")
        if self.stats["power"] < 25:
            deltas["economy"] -= 8; deltas["happiness"] -= 6
            log.append("! POWER CRITICAL")
        if self.stats["corruption"] > 70:
            deltas["economy"] -= 8; deltas["stability"] -= 6
            log.append("! CORRUPTION CASCADE")

        for stat, d in deltas.items():
            old = self.stats[stat]
            self.change(stat, d)
            diff = self.stats[stat] - old
            if abs(diff) >= 3:
                log.append(f"{'+'if diff>0 else''}{int(diff)} {stat[:3].upper()}")

        self.log = log[-10:]
        self.credits = clamp(5 + max(0, self.stats["economy"]//20) + 3, 1, 20)

    def pick_event(self):
        eligible = []
        dc = sum(1 for r in range(ROWS) for c in range(COLS) if self.grid[r][c] == "data_center")

        for ev in EVENTS:
            eid, title, flavor, triggers, weight, choices = ev
            ok = True
            for key,(op,val) in triggers.items():
                actual = self.day if key=="round" else (dc if key=="data_centers" else self.stats.get(key,50))
                if op=="<" and actual >= val: ok=False; break
                if op==">" and actual <= val: ok=False; break
            if not ok: continue

            if "blacksite_network" in self.upgrades and eid in ("underground_resistance","whistleblower"):
                continue
            if "emotion_suppression" in self.upgrades and eid in ("protest_outbreak","underground_resistance"):
                weight = max(1, weight//2)

            eligible.append((ev, weight))

        if not eligible:
            self.flavor = random.choice(FLAVOR_EVENTS)
            self.event  = None
            self.apply_effects(self.flavor[2])
            return

        total = sum(w for _,w in eligible)
        r = random.uniform(0, total)
        cumulative = 0
        for ev, w in eligible:
            cumulative += w
            if r <= cumulative:
                self.event = ev
                self.flavor = None
                return

        self.event = eligible[0][0]

    def resolve_choice(self, idx):
        choices = self.event[5]
        if idx >= len(choices): return
        text, effects, msg, is_story = choices[idx]
        self.apply_effects(effects)
        if is_story: self.story_flags.add(self.event[0])
        self.ev_result = msg

    def pick_upgrades(self):
        pool = [u for u in UPGRADES if u[0] not in self.upgrades]
        if len(pool) < 3: pool = list(UPGRADES)
        self.upg_cards = random.sample(pool, min(3, len(pool)))

    def apply_upgrade(self, idx):
        upg = self.upg_cards[idx]
        uid, name, desc, effdesc, rarity, stat_deltas = upg
        self.upgrades.append(uid)
        self.apply_effects(stat_deltas)
        if uid in ("predictive_policing","neural_monitoring") and "ai_core" not in self.unlocked:
            self.unlocked.append("ai_core")
        if uid in ("emotion_suppression","blacksite_network") and "emotion_regulator" not in self.unlocked:
            self.unlocked.append("emotion_regulator")

    def check_ending(self):
        s = self.stats
        if s["stability"] <= 5:                                                         return "collapse"
        if s["power"] <= 5 and s["economy"] <= 10:                                     return "collapse"
        if s["control"] >= 90 and s["freedom"] <= 10 and self.day >= 8:                return "perfect_system"
        if s["freedom"] >= 85 and s["control"] <= 20 and s["stability"] <= 30:         return "revolution"
        if s["corruption"] >= 95:                                                       return "ai_takeover"
        if "whistleblower" in self.story_flags and s["freedom"] >= 75 and self.day >= 6: return "liberation"
        if self.day > 10 and s["stability"] >= 40:                                     return "survivor"
        return None

class Draw:
    def __init__(self, surf):
        self.surf = surf
        self.t    = 0
        self.scan = 0.0
        self.particles = []
        self.notifs    = []

        try:
            fp = pygame.font.match_font("consolas,courier")
            self.f = {s: pygame.font.Font(fp, sz) for s, sz in
                      [("xs",10),("sm",13),("md",16),("nm",19),("lg",26),("xl",42),("xxl",60)]}
        except:
            self.f = {s: pygame.font.SysFont("monospace", sz) for s, sz in
                      [("xs",10),("sm",13),("md",16),("nm",19),("lg",26),("xl",42),("xxl",60)]}

    def text(self, txt, x, y, size="nm", col=WHITE, center=False):
        s = self.f[size].render(str(txt), True, col)
        r = s.get_rect()
        if center: r.centerx = x
        else:      r.x = x
        r.y = y
        self.surf.blit(s, r)
        return r

    def glow(self, txt, x, y, size="nm", col=BLUE, center=False):
        dark = safe_color((col[0]//4, col[1]//4, col[2]//4))
        for ox,oy in [(-2,0),(2,0),(0,-2),(0,2)]:
            self.text(txt, x+ox, y+oy, size, dark, center)
        self.text(txt, x, y, size, col, center)

    def panel(self, x, y, w, h, bg=PANEL, border=BLUE, alpha=215):
        s = pygame.Surface((w,h), pygame.SRCALPHA)
        s.fill((*bg, alpha))
        self.surf.blit(s, (x,y))
        pygame.draw.rect(self.surf, border, (x,y,w,h), 1)
        for ax,ay,dx,dy in [(x,y,1,0),(x,y,0,1),(x+w,y,-1,0),(x+w,y,0,1),
                             (x,y+h,1,0),(x,y+h,0,-1),(x+w,y+h,-1,0),(x+w,y+h,0,-1)]:
            pygame.draw.line(self.surf, CYAN, (ax,ay),(ax+dx*8,ay+dy*8), 2)

    def overlay(self, alpha=160, color=(0,0,0)):
        s = pygame.Surface((W,H), pygame.SRCALPHA)
        s.fill((*color, alpha))
        self.surf.blit(s, (0,0))

    def hline(self, x1, x2, y, col=GLINE):
        pygame.draw.line(self.surf, col, (x1,y),(x2,y), 1)

    def bar(self, x, y, w, h, val, col, label):
        pygame.draw.rect(self.surf, DGRAY, (x,y,w,h))
        fw = int(w * val/100)
        for px in range(fw):
            t = 0.4 + 0.6*(px/max(1,fw))
            pygame.draw.line(self.surf, lerp_color(col,t), (x+px,y),(x+px,y+h-1))
        pygame.draw.rect(self.surf, col, (x,y,w,h), 1)
        self.text(label, x+2, y+1, "xs", col)
        self.text(str(int(val)), x+w-22, y+1, "xs", WHITE)

    def spawn(self, x, y, col, n=10, spd=2):
        for _ in range(n):
            a = random.uniform(0, math.pi*2)
            s = random.uniform(0.4, spd)
            life = random.uniform(300,800)
            self.particles.append([float(x),float(y), math.cos(a)*s, math.sin(a)*s, col, life, life])

    def tick_particles(self, dt):
        alive = []
        for p in self.particles:
            p[5] -= dt
            p[0] += p[2]*dt*0.06
            p[1] += p[3]*dt*0.06
            if p[5] > 0: alive.append(p)
        self.particles = alive

    def draw_particles(self):
        for p in self.particles:
            ratio = clamp(p[5]/p[6], 0.0, 1.0)
            c  = lerp_color(p[4], ratio)
            sz = max(1, int(3*ratio))
            pygame.draw.circle(self.surf, c, (int(p[0]),int(p[1])), sz)

    def notif(self, txt, col=CYAN):
        self.notifs.append([txt, col, 2500])

    def tick_notifs(self, dt):
        for n in self.notifs: n[2] -= dt
        self.notifs = [n for n in self.notifs if n[2] > 0]

    def draw_notif(self):
        if not self.notifs: return
        txt, col, _ = self.notifs[0]
        s = pygame.Surface((420,30), pygame.SRCALPHA)
        s.fill((12,22,40,210))
        self.surf.blit(s, (W//2-210, 10))
        pygame.draw.rect(self.surf, col, (W//2-210,10,420,30), 1)
        self.text(txt[:42], W//2, 16, "sm", col, center=True)

    def tick(self, dt):
        self.t    += dt
        self.scan  = (self.scan + dt*0.08) % H
        self.tick_particles(dt)
        self.tick_notifs(dt)

    def background(self):
        self.surf.fill(BG)
        for y in range(0, H, 4):
            s = pygame.Surface((W,1), pygame.SRCALPHA)
            s.fill((0,0,0,22))
            self.surf.blit(s, (0,y))

    def draw_grid(self, game):
        gw, gh = COLS*CELL, ROWS*CELL
        pygame.draw.rect(self.surf, (5,10,20), (GX-2,GY-2,gw+4,gh+4))

        for r in range(ROWS):
            for c in range(COLS):
                btype = game.grid[r][c]
                px,py = grid_to_px(r,c)
                hovered = game.hover == (r,c)

                if btype:
                    col = BUILDINGS[btype][2]
                    dark = safe_color((col[0]//5, col[1]//5, col[2]//5))
                    pygame.draw.rect(self.surf, dark, (px,py,CELL,CELL))
                    pulse = abs(math.sin(self.t*0.002 + r*0.3 + c*0.2))
                    pygame.draw.rect(self.surf, lerp_color(col, 0.5+0.5*pulse), (px,py,CELL,CELL), 2)
                    sym = self.f["lg"].render(BUILDINGS[btype][0], True, col)
                    self.surf.blit(sym, sym.get_rect(center=(px+CELL//2, py+CELL//2)))
                else:
                    if hovered and game.sel_bld:
                        hc = BUILDINGS[game.sel_bld][2]
                        hs = pygame.Surface((CELL,CELL), pygame.SRCALPHA)
                        hs.fill((*hc, 40))
                        self.surf.blit(hs, (px,py))
                        pygame.draw.rect(self.surf, hc, (px,py,CELL,CELL), 2)
                    else:
                        pygame.draw.rect(self.surf, (8,16,30),(px,py,CELL,CELL))
                        pygame.draw.rect(self.surf, GLINE,    (px,py,CELL,CELL), 1)
                        pygame.draw.circle(self.surf,(20,60,100),(px+CELL//2,py+CELL//2),1)

        for r in range(ROWS+1): pygame.draw.line(self.surf,GLINE,(GX,GY+r*CELL),(GX+gw,GY+r*CELL),1)
        for c in range(COLS+1): pygame.draw.line(self.surf,GLINE,(GX+c*CELL,GY),(GX+c*CELL,GY+gh),1)
        pygame.draw.rect(self.surf, BLUE, (GX-2,GY-2,gw+4,gh+4), 2)

        sl = int(self.scan - GY) % gh
        ss = pygame.Surface((gw,2), pygame.SRCALPHA)
        ss.fill((0,180,255,18))
        self.surf.blit(ss, (GX, GY+sl))

    def draw_left_panel(self, game):
        self.panel(4, 4, 228, H-8)
        self.glow("BLUEPRINT", 118, 16, "lg", BLUE, center=True)
        self.glow("PROTOCOL",  118, 46, "md", CYAN, center=True)
        self.hline(14, 224, 70, BLUE)

        pcols = {"build":GREEN,"sim":BLUE,"event":RED,"upgrade":PURPLE}
        self.text(f"DAY {game.day:02d}", 12, 77, "md", YELLOW)
        self.text(f"[ {game.phase.upper()} ]", 12, 96, "sm", pcols.get(game.phase, WHITE))
        self.text(f"CREDITS: {game.credits}", 12, 114, "md", GREEN if game.credits > 3 else RED)

        self.hline(12, 220, 134)
        self.text("CITY STATS", 12, 140, "sm", GRAY)

        stat_meta = [
            ("power","PWR",YELLOW),("stability","STB",CYAN),("happiness","HAP",GREEN),
            ("control","CTL",RED),("freedom","FRE",BLUE),("economy","ECO",ORANGE),("corruption","COR",PURPLE),
        ]
        for i,(sname,label,col) in enumerate(stat_meta):
            self.bar(10, 157+i*44, 210, 18, game.stats[sname], col, label)
            if sname in ("corruption","stability") and game.stats[sname] > 70 if sname=="corruption" else game.stats[sname] < 25:
                self.text("CRIT", 175, 159+i*44, "xs", RED)

        self.hline(12, 220, 468)
        self.text("UPGRADES", 12, 474, "sm", GRAY)
        for i,uid in enumerate(game.upgrades[:6]):
            name = next((u[1] for u in UPGRADES if u[0]==uid), uid)
            self.text(f"> {name[:17]}", 12, 490+i*14, "xs", PURPLE)

        self.hline(12, 220, 578)
        self.text("LOG", 12, 584, "sm", GRAY)
        for i, line in enumerate(game.log[-6:]):
            self.text(line[:26], 10, 600+i*13, "xs", RED if "!" in line else CYAN)

    def draw_build_panel(self, game):
        bx = GX + COLS*CELL + 12
        bw = W - bx - 4
        self.panel(bx, 4, bw, H-8)
        self.text("BUILD MENU", bx+8, 12, "md", CYAN)
        self.text(f"CREDITS: {game.credits}", bx+8, 32, "sm", YELLOW)
        self.hline(bx+6, bx+bw-6, 50)

        for i, btype in enumerate(game.unlocked):
            sym, cost, col, effs = BUILDINGS[btype]
            by = 56 + i*70
            can = game.credits >= cost
            selected = game.sel_bld == btype
            border = col if (selected or can) else DGRAY
            bg = PMID if selected else PANEL
            self.panel(bx+6, by, bw-12, 62, bg, border, 210)

            if selected:
                gs = pygame.Surface((bw-12,62), pygame.SRCALPHA)
                gs.fill((*col, 16))
                self.surf.blit(gs, (bx+6,by))

            nc = col if can else DGRAY
            self.surf.blit(self.f["lg"].render(sym, True, nc), (bx+12, by+8))
            self.text(BNAMES[btype][:15], bx+38, by+8,  "sm", nc)
            self.text(f"COST:{cost}",     bx+38, by+24, "xs", GREEN if can else RED)
            self.text(f"[{i+1}]",         bx+bw-26, by+8, "xs", GRAY)

            preview = "  ".join(f"{k[:3].upper()}{'+'if v>0 else''}{v}" for k,v in list(effs.items())[:3])
            self.text(preview, bx+10, by+46, "xs", WHITE if can else DGRAY)

        iy = H - 58
        self.hline(bx+6, bx+bw-6, iy-4)
        self.text("[1-9] select  [R] remove", bx+8, iy+2,  "xs", GRAY)
        self.text("[CLICK] place building",   bx+8, iy+16, "xs", GRAY)
        self.text("[SPACE] run blueprint",    bx+8, iy+30, "sm", GREEN)

    def draw_sim(self, game):
        self.overlay(175, (0,10,30))
        cx, cy = W//2, H//2
        self.panel(cx-300, cy-220, 600, 440)
        self.glow("RUNNING BLUEPRINT...", cx, cy-200, "lg", CYAN, center=True)
        for i in range(5):
            yy = cy-150 + i*50 + int(18*math.sin(self.t*0.004 + i))
            al = clamp(int(90+70*math.sin(self.t*0.003+i*1.2)), 0, 255)
            ls = pygame.Surface((510,1), pygame.SRCALPHA); ls.fill((0,180,255,al))
            self.surf.blit(ls, (cx-255,yy))
        if game.log:
            self.text("REPORT:", cx-255, cy-125, "md", YELLOW)
            for i,line in enumerate(game.log[:10]):
                self.text(line, cx-255, cy-103+i*22, "sm", RED if "!" in line else GREEN)
        self.text("[ ANY KEY TO CONTINUE ]", cx, cy+190, "md", BLUE, center=True)

    def draw_event(self, game):
        self.overlay(155, (10,0,20))
        cx, cy = W//2, H//2

        if game.ev_result:
            self.panel(cx-275, cy-95, 550, 195, PANEL, GREEN)
            self.glow("DIRECTIVE EXECUTED", cx, cy-75, "md", GREEN, center=True)
            self.text(game.ev_result, cx, cy-45, "nm", WHITE, center=True)
            self.text("[ SPACE ] CONTINUE", cx, cy+65, "sm", CYAN, center=True)
            return

        if game.flavor and not game.event:
            title, flavor_txt, effects = game.flavor
            self.panel(cx-295, cy-115, 590, 235, PANEL, ORANGE)
            self.glow(title, cx, cy-95, "lg", ORANGE, center=True)
            for i, line in enumerate(wrap_text(flavor_txt, 60)):
                self.text(line, cx, cy-55+i*20, "sm", WHITE, center=True)
            efftxt = "  ".join(f"{k[:3].upper()}{'+'if v>0 else''}{v}" for k,v in effects.items())
            self.text(efftxt, cx, cy+15, "sm", YELLOW, center=True)
            self.text("[ SPACE ] CONTINUE", cx, cy+85, "sm", CYAN, center=True)
            return

        if not game.event: return

        eid, title, flavor_txt, triggers, weight, choices = game.event
        self.panel(cx-335, cy-225, 670, 465, PANEL, RED)
        self.glow("!! INCIDENT REPORT !!", cx, cy-205, "md", RED, center=True)
        self.glow(title, cx, cy-180, "lg", ORANGE, center=True)
        self.hline(cx-315, cx+315, cy-155, RED)

        for i,line in enumerate(wrap_text(flavor_txt, 58)[:3]):
            self.text(line, cx, cy-143+i*20, "sm", WHITE, center=True)

        self.hline(cx-315, cx+315, cy-88)
        self.text("CHOOSE DIRECTIVE:", cx-315, cy-75, "md", YELLOW)

        for i,(ctext, ceffs, clog, is_story) in enumerate(choices):
            by2 = cy-45 + i*68
            cc = PURPLE if is_story else CYAN
            self.panel(cx-315, by2, 630, 58, PMID, cc)
            self.text(f"[{i+1}]", cx-305, by2+8, "md", cc)
            self.text(ctext, cx-275, by2+8, "md", WHITE)
            if is_story: self.text("* CRITICAL *", cx+185, by2+8, "xs", PURPLE)
            preview = "  ".join(f"{k[:3].upper()}{'+'if v>0 else''}{v}" for k,v in list(ceffs.items())[:5])
            self.text(preview, cx-305, by2+36, "xs", GRAY)

        self.text("[1-4] select", cx, cy+235, "sm", GRAY, center=True)

    def draw_upgrade(self, game):
        self.overlay(175, (5,0,25))
        cx, cy = W//2, H//2
        self.panel(cx-415, cy-275, 830, 550, PANEL, PURPLE)
        self.glow("BLUEPRINT UPGRADE", cx, cy-255, "xl", PURPLE, center=True)
        self.text("CHOOSE ONE TECHNOLOGY", cx, cy-210, "md", GRAY, center=True)
        self.hline(cx-395, cx+395, cy-190, PURPLE)

        gap = 258
        cw  = 238
        for i, upg in enumerate(game.upg_cards[:3]):
            uid, name, desc, effdesc, rarity, _ = upg
            ux  = cx - gap + i*gap
            uy  = cy - 175
            rc  = RC.get(rarity, BLUE)
            self.panel(ux-cw//2, uy, cw, 315, PMID, rc)
            self.text(rarity.upper(), ux, uy+7, "xs", rc, center=True)
            self.hline(ux-cw//2+8, ux+cw//2-8, uy+21, rc)
            self.glow(name, ux, uy+30, "sm", rc, center=True)
            for j,line in enumerate(wrap_text(desc, 25)[:5]):
                self.text(line, ux, uy+58+j*17, "xs", WHITE, center=True)
            self.hline(ux-cw//2+8, ux+cw//2-8, uy+163, rc)
            self.text("EFFECT:", ux, uy+172, "xs", GRAY, center=True)
            self.text(effdesc[:26], ux, uy+189, "xs", rc, center=True)
            self.panel(ux-58, uy+267, 116, 34, PANEL, rc)
            self.text(f"[{i+1}] INSTALL", ux, uy+277, "sm", rc, center=True)

    def draw_gameover(self, game):
        self.overlay(195)
        cx, cy = W//2, H//2
        title, sub, col = ENDINGS.get(game.ending, ("ERROR","something broke",WHITE))
        self.panel(cx-345, cy-215, 690, 430, PANEL, col)
        self.glow(title, cx, cy-185, "xl", col, center=True)
        self.hline(cx-315, cx+315, cy-125, col)
        self.text(sub, cx, cy-95, "md", WHITE, center=True)
        self.hline(cx-315, cx+315, cy-65, col)
        self.text(f"Days survived:      {game.day}",        cx, cy-40, "nm", YELLOW, center=True)
        self.text(f"Buildings placed:   {game.total_built}", cx, cy-10, "nm", col,    center=True)
        self.text(f"Upgrades collected: {len(game.upgrades)}",cx, cy+20, "nm", CYAN,  center=True)
        self.text("[ R ] new run      [ ESC ] menu", cx, cy+110, "md", col, center=True)

    def draw_menu(self):
        self.surf.fill(BG)
        for yy in range(0,H,40):
            al = clamp(int(18+12*math.sin(self.t*0.001+yy*0.05)),0,255)
            ls = pygame.Surface((W,1),pygame.SRCALPHA); ls.fill((0,80,160,al))
            self.surf.blit(ls,(0,yy))
        for xx in range(0,W,40):
            al = clamp(int(12+8*math.sin(self.t*0.0008+xx*0.05)),0,255)
            ls = pygame.Surface((1,H),pygame.SRCALPHA); ls.fill((0,80,160,al))
            self.surf.blit(ls,(xx,0))
        self.draw_particles()
        cx = W//2
        self.glow("BLUEPRINT", cx, 178, "xxl", BLUE, center=True)
        self.glow("PROTOCOL",  cx, 253, "xxl", CYAN, center=True)
        self.hline(cx-295, cx+295, 328, BLUE)
        self.text("CITY ARCHITECT  //  SOCIETY SIMULATOR", cx, 342, "md", GRAY, center=True)
        self.text("ROGUELIKE EDITION", cx, 366, "sm", PURPLE, center=True)
        self.hline(cx-195, cx+195, 396)
        pulse = abs(math.sin(self.t*0.002))
        gc = safe_color((0, int(100+155*pulse), int(80+40*pulse)))
        self.glow("[ SPACE ]  START", cx, 425, "lg", gc, center=True)
        self.text("[ ESC ] quit", cx, 470, "md", GRAY, center=True)
        self.hline(cx-295, cx+295, 516)
        self.text("Every blueprint shapes a city.", cx, 530, "sm", BLUE, center=True)
        self.text("Every city shapes humanity.",   cx, 550, "sm", CYAN, center=True)

screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
game = Game()
draw = Draw(screen)

for _ in range(40):
    life = random.uniform(2000,7000)
    draw.particles.append([
        float(random.randint(0,W)), float(random.randint(0,H)),
        random.uniform(-0.3,0.3), random.uniform(-0.5,0.1),
        random.choice([BLUE,CYAN,PURPLE,GREEN]), life, life
    ])

sim_timer = 0
SIM_WAIT  = 2200

def start_run():
    game.reset()
    game.phase = "build"
    draw.particles.clear()
    draw.notif("NEW RUN - BUILD YOUR CITY", GREEN)

def go_sim():
    global sim_timer
    game.phase = "sim"
    sim_timer  = 0
    game.simulate()
    for r in range(ROWS):
        for c in range(COLS):
            if game.grid[r][c]:
                px,py = grid_to_px(r,c)
                draw.spawn(px+CELL//2, py+CELL//2, BUILDINGS[game.grid[r][c]][2], 8, 3)

def go_event():
    game.phase    = "event"
    game.event    = None
    game.ev_result = None
    game.pick_event()

def go_upgrade():
    game.phase = "upgrade"
    game.pick_upgrades()

def finish_round(upg_idx):
    game.apply_upgrade(upg_idx)
    draw.notif(f"INSTALLED: {game.upg_cards[upg_idx][1].upper()}", PURPLE)
    end = game.check_ending()
    if end:
        game.ending = end
        game.phase  = "gameover"
    else:
        game.day   += 1
        game.phase  = "build"
        draw.notif(f"DAY {game.day} - PLACE NEW STRUCTURES", CYAN)

UPKEYS = {pygame.K_1:0, pygame.K_2:1, pygame.K_3:2}
NUMKEYS = [pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_4,pygame.K_5,
           pygame.K_6,pygame.K_7,pygame.K_8,pygame.K_9]

running = True
while running:
    dt = clock.tick(FPS)
    draw.tick(dt)
    if game.phase == "sim":
        sim_timer += dt

    if game.phase == "menu" and random.random() < 0.05:
        life = random.uniform(3000,7000)
        draw.particles.append([
            float(random.randint(0,W)), float(H+5),
            random.uniform(-0.2,0.2), random.uniform(-1.4,-0.5),
            random.choice([BLUE,CYAN,PURPLE]), life, life
        ])

    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False

        if ev.type == pygame.KEYDOWN:
            k = ev.key

            if k == pygame.K_ESCAPE:
                if game.phase == "menu": running = False
                else: game.phase = "menu"

            elif game.phase == "menu":
                if k in (pygame.K_SPACE, pygame.K_RETURN): start_run()

            elif game.phase == "build":
                if k == pygame.K_SPACE:
                    go_sim()
                elif k == pygame.K_r and game.hover:
                    if game.remove(*game.hover):
                        draw.notif("DEMOLISHED (50% REFUND)", ORANGE)
                else:
                    for i, nk in enumerate(NUMKEYS):
                        if k == nk and i < len(game.unlocked):
                            game.sel_bld = game.unlocked[i]
                            draw.notif(f"SELECTED: {BNAMES[game.sel_bld].upper()}", BUILDINGS[game.sel_bld][2])

            elif game.phase == "sim":
                if sim_timer > 500: go_event()

            elif game.phase == "event":
                if game.ev_result:
                    if k in (pygame.K_SPACE, pygame.K_RETURN): go_upgrade()
                elif game.flavor and not game.event:
                    if k in (pygame.K_SPACE, pygame.K_RETURN): go_upgrade()
                elif game.event:
                    for i in range(4):
                        if k == NUMKEYS[i] and i < len(game.event[5]):
                            game.resolve_choice(i)

            elif game.phase == "upgrade":
                if k in UPKEYS and UPKEYS[k] < len(game.upg_cards):
                    finish_round(UPKEYS[k])

            elif game.phase == "gameover":
                if k == pygame.K_r:     start_run()
                elif k == pygame.K_ESCAPE: game.phase = "menu"

        if ev.type == pygame.MOUSEBUTTONDOWN:
            mx, my = ev.pos

            if game.phase == "menu": start_run()

            elif game.phase == "build":
                cell = px_to_grid(mx, my)
                if cell:
                    r, c = cell
                    if ev.button == 1 and game.sel_bld:
                        if game.place(r, c, game.sel_bld):
                            px2,py2 = grid_to_px(r,c)
                            draw.spawn(px2+CELL//2, py2+CELL//2, BUILDINGS[game.sel_bld][2], 15, 3)
                            draw.notif(f"PLACED: {BNAMES[game.sel_bld].upper()}", BUILDINGS[game.sel_bld][2])
                        else:
                            draw.notif("NOT ENOUGH CREDITS", RED)
                    elif ev.button == 3:
                        if game.remove(r, c): draw.notif("DEMOLISHED (50% REFUND)", ORANGE)
                else:
                    bx2 = GX + COLS*CELL + 12
                    bw2 = W - bx2 - 4
                    for i, btype in enumerate(game.unlocked):
                        by2 = 56 + i*70
                        if bx2+6 <= mx <= bx2+bw2-6 and by2 <= my <= by2+62:
                            game.sel_bld = btype
                            draw.notif(f"SELECTED: {BNAMES[btype].upper()}", BUILDINGS[btype][2])

            elif game.phase == "sim":
                if sim_timer > 500: go_event()

            elif game.phase == "event":
                cx, cy = W//2, H//2
                if game.ev_result or (game.flavor and not game.event):
                    go_upgrade()
                elif game.event:
                    for i, (ctext, ceffs, clog, is_story) in enumerate(game.event[5]):
                        by3 = cy-45 + i*68
                        if cx-315 <= mx <= cx+315 and by3 <= my <= by3+58:
                            game.resolve_choice(i)

            elif game.phase == "upgrade":
                cx, cy = W//2, H//2
                gap = 258
                for i, upg in enumerate(game.upg_cards[:3]):
                    ux = cx - gap + i*gap
                    bty = cy - 175 + 267
                    if ux-58 <= mx <= ux+58 and bty <= my <= bty+34:
                        finish_round(i)

            elif game.phase == "gameover": start_run()

        if ev.type == pygame.MOUSEMOTION and game.phase == "build":
            game.hover = px_to_grid(*ev.pos)

    if game.phase == "sim" and sim_timer > SIM_WAIT:
        go_event()

    if game.phase == "menu":
        draw.draw_menu()
    else:
        draw.background()
        draw.draw_grid(game)
        draw.draw_particles()
        draw.draw_left_panel(game)

        if game.phase in ("build","sim","event","upgrade"):
            draw.draw_build_panel(game)

        if game.phase == "sim":      draw.draw_sim(game)
        elif game.phase == "event":  draw.draw_event(game)
        elif game.phase == "upgrade":draw.draw_upgrade(game)
        elif game.phase == "gameover":draw.draw_gameover(game)

    draw.draw_notif()
    pygame.display.flip()

pygame.quit()
sys.exit()