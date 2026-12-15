import os
import gradio as gr
import requests

BK_HOST = "my-banking-app-85dfc-default-rtdb.asia-southeast1.firebasedatabase.app"
BK_DB_URL = "https://" + BK_HOST

BK_TIERS = [
    ("🌱 Starter (0.5x)", 0.5, 0, 10000),
    ("🥉 Bronze (1x)", 1.0, 4000, 40000),
    ("🥈 Silver (2x)", 2.0, 18000, 150000),
    ("🥇 Gold (4x)", 4.0, 75000, 450000),
    ("💎 Diamond (6x)", 6.0, 225000, 1150000),
    ("🔥 Titan (10x)", 10.0, 600000, 5000000),
    ("☄️ Astral (15x)", 15.0, 2500000, 150000000),
    ("🔮 Nebula (22x)", 22.0, 75000000, 5000000000),
    ("🕳️ Void (32x)", 32.0, 2500000000, 150000000000),
    ("🌞 Solar (45x)", 45.0, 75000000000, 1000000000000),
    ("🌌 Cosmic (65x)", 65.0, 500000000000, 50000000000000),
    ("🌟 OMNI-MAX (100x)", 100.0, 25000000000000, 1000000000000000),
]

BK_SHOP = {
    "🍀 Clover Charm (+0.5x Luck | 1 💎)": ("luck_lv", 1, 10),
    "💰 Vault Expander (2x Wallet Cap | 2 💎)": ("cap_lv", 2, 10),
    "⚡ Cash Surge (+2.0x Payout | 3 💎)": ("pay_lv", 3, 10),
    "🚀 Headstart (+1 Start Tier & $10k | 4 💎)": ("start_lv", 4, 5),
}

HELPER_ANIM_CSS = """
<style>
@keyframes r6PointArm {
  0%, 100% { transform: rotateX(72deg) translateY(0px) translateZ(14px); }
  50% { transform: rotateX(82deg) translateY(-6px) translateZ(20px); }
}
@keyframes r6BodyBob {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-3px); }
}
@keyframes helperSlideIn {
  from { opacity: 0; transform: translateX(14px); }
  to { opacity: 1; transform: translateX(0px); }
}
.r6-stage {
  width: 84px;
  height: 96px;
  perspective: 320px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: radial-gradient(circle, rgba(56,189,248,0.28), rgba(15,23,42,0.9));
  border-radius: 14px;
  border: 2px solid #38bdf8;
  overflow: visible;
}
.r6-rig {
  position: relative;
  width: 56px;
  height: 78px;
  transform-style: preserve-3d;
  transform: rotateY(-22deg);
  animation: r6BodyBob 2s ease-in-out infinite;
}
.r6-head {
  position: absolute;
  top: 2px;
  left: 14px;
  width: 28px;
  height: 28px;
  border-radius: 5px;
  overflow: hidden;
  border: 1.5px solid #0f172a;
  background: #f5cd30;
  z-index: 3;
}
.r6-head img {
  width: 145%;
  height: 145%;
  margin: -18% 0 0 -22%;
  object-fit: cover;
}
.r6-torso {
  position: absolute;
  top: 31px;
  left: 13px;
  width: 30px;
  height: 28px;
  border-radius: 3px;
  border: 1.5px solid #0f172a;
  z-index: 2;
}
.r6-arm-left {
  position: absolute;
  top: 31px;
  left: 1px;
  width: 11px;
  height: 27px;
  border-radius: 3px;
  border: 1.5px solid #0f172a;
  transform: rotateZ(8deg);
  z-index: 1;
}
.r6-arm-right {
  position: absolute;
  top: 31px;
  right: 1px;
  width: 11px;
  height: 30px;
  border-radius: 3px;
  border: 1.5px solid #38bdf8;
  transform-origin: top center;
  animation: r6PointArm 0.75s ease-in-out infinite;
  box-shadow: 0 0 10px rgba(56, 189, 248, 0.75);
  z-index: 4;
}
.r6-leg-l, .r6-leg-r {
  position: absolute;
  top: 60px;
  width: 13px;
  height: 17px;
  border-radius: 2px;
  border: 1.5px solid #0f172a;
}
.r6-leg-l { left: 14px; }
.r6-leg-r { right: 14px; }
.helper-text-anim {
  animation: helperSlideIn 0.35s ease-out forwards;
}
</style>
"""

def _roblox_brick_hex(brick_id, default_hex):
  palette = {
      1: "#f2f3f5", 5: "#f5cd30", 21: "#c4281c", 23: "#0d69ac", 24: "#f5cd30",
      26: "#1b2a35", 28: "#287f47", 37: "#4b974b", 102: "#6e99ca", 104: "#6b327c",
      106: "#da8541", 119: "#a4bd47", 192: "#694028", 194: "#a3a2a5", 199: "#635f62",
      208: "#e5e4df", 217: "#7c5c46", 1001: "#f8f8f8", 1003: "#111111", 1004: "#ff0000",
      1009: "#ffff00", 1010: "#0000ff", 1020: "#00ff00",
  }
  return palette.get(brick_id, default_hex)

def get_helper_avatar_html(border_color="#38bdf8"):
  head_url = "https://dicebear.com"
  c_head, c_torso, c_rarm, c_larm, c_lleg, c_rleg = (
      "#f5cd30", "#1e293b", "#f5cd30", "#f5cd30", "#0f172a", "#0f172a"
  )
  try:
    u_res = requests.post(
        "https://roblox.com",
        json={"usernames": ["AsthePrincipalofC"], "excludeBannedUsers": False},
        timeout=5,
    ).json()
    users = u_res.get("data", [])
    if users:
      uid = users[0]["id"]
      t_res = requests.get(
          f"https://roblox.com{uid}&size=150x150&format=Png&isCircular=false",
          timeout=5,
      ).json()
      thumbs = t_res.get("data", [])
      if thumbs and thumbs[0].get("imageUrl"):
        head_url = thumbs[0]["imageUrl"]

      av_res = requests.get(
          f"https://roblox.com{uid}/avatar", timeout=5
      ).json()
      bc = av_res.get("bodyColors", {})
      if bc:
        c_head = _roblox_brick_hex(bc.get("headColorId"), c_head)
        c_torso = _roblox_brick_hex(bc.get("torsoColorId"), c_torso)
        c_rarm = _roblox_brick_hex(bc.get("rightArmColorId"), c_rarm)
        c_larm = _roblox_brick_hex(bc.get("leftArmColorId"), c_larm)
        c_lleg = _roblox_brick_hex(bc.get("leftLegColorId"), c_lleg)
        c_rleg = _roblox_brick_hex(bc.get("rightLegColorId"), c_rleg)
  except Exception:
    pass

  return f"""
  <div class='r6-stage' style='border-color:{border_color};'>
    <div class='r6-rig'>
      <div class='r6-head' style='background:{c_head};'><img src='{head_url}'/></div>
      <div class='r6-arm-left' style='background:{c_larm};'></div>
      <div class='r6-torso' style='background:{c_torso};'></div>
      <div class='r6-arm-right' style='background:{c_rarm};'></div>
      <div class='r6-leg-l' style='background:{c_lleg};'></div>
      <div class='r6-leg-r' style='background:{c_rleg};'></div>
    </div>
  </div>
  """

BK_TUTORIAL_STEPS = [
    ("Step 1/4 — Open Your Cloud Vault", "Welcome! I'm <b>Helper</b>. Choose <b>Register</b> above, pick a Username & Password, and click <b>🔓 Enter Vault</b> to get your <b>$25 starter balance</b>. Use this same login inside <b>Blind Bag Studio</b>!"),
    ("Step 2/4 — Upgrade Tiers (0.5x → 100x)", "Deposit your coins from Blind Bag Studio, then click <b>⬆️ Upgrade Tier</b>! Higher tiers increase your <b>Wallet Capacity</b>, multiply every deposit up to <b>100x</b>, and boost your <b>Blind Bag Luck</b>!"),
    ("Step 3/4 — Rebirthing & 💎 Rebirth Tokens", "Once you reach <b>🌟 OMNI-MAX (100x)</b> and fill your wallet cap completely, hit <b>🔄 REBIRTH (+1 💎)</b>! You'll gain a permanent <b>+1.5x payout boost</b>, <b>2x wallet capacity</b>, and <b>+1 💎 Rebirth Token</b>."),
    ("Step 4/4 — 💎 Rebirth Shop & 🤖 Auto-Rebirth", "Spend your <b>💎 Rebirth Tokens</b> in the <b>Rebirth Shop</b> for permanent Luck, Wallet Cap, Cash Surge, or Headstart perks—or toggle <b>🤖 Auto-Rebirth ON</b> so your vault Rebirths automatically while you grind!"),
]

def bk_render_tut(step_idx):
  idx = max(0, min(len(BK_TUTORIAL_STEPS) - 1, int(step_idx)))
  title, body = BK_TUTORIAL_STEPS[idx]
  avatar_block = get_helper_avatar_html("#38bdf8")
  html = f"""
  {HELPER_ANIM_CSS}
  <div style='display:flex;align-items:center;gap:14px;padding:16px;border-radius:14px;background:linear-gradient(135deg,#0f172a,#1e293b);color:#f8fafc;border:1px solid #38bdf8;overflow:hidden;'>
    {avatar_block}
    <div class='helper-text-anim'>
      <div style='font-size:12px;color:#38bdf8;font-weight:bold;letter-spacing:0.5px;'>🎓 VAULT GUIDE • Helper</div>
      <div style='font-size:16px;font-weight:bold;margin:2px 0 6px;color:#ffffff;'>{title}</div>
      <div style='font-size:13.5px;line-height:1.45;color:#e2e8f0;'>{body}</div>
    </div>
  </div>
  """
  return idx, html
def bk_fmt(n):
  for unit, div in [
      ("Sx", 1e21),
      ("Qi", 1e18),
      ("Qa", 1e15),
      ("T", 1e12),
      ("B", 1e9),
      ("M", 1e6),
      ("K", 1e3),
  ]:
    if n >= div:
      v = n / div
      return f"{v:.1f}{unit}".replace(".0", "")
  return f"{int(n):,}"

def bk_fetch_accs():
  try:
    res = requests.get(f"{BK_DB_URL}/accounts.json", timeout=8).json()
    return res if isinstance(res, dict) else {}
  except Exception:
    return {}

def bk_save_accs(accs):
  try:
    requests.put(f"{BK_DB_URL}/accounts.json", json=accs, timeout=8)
  except Exception:
    pass

def bk_get_stats(d):
  if not isinstance(d, dict):
    return 0, 0, BK_TIERS[0][0], 0.5, 0.2, 10000, 0, {}
  st = d.get("stats")
  if not isinstance(st, dict):
    st = {"tier": 0, "rebirths": 0, "tokens": 0, "auto_reb": False, "shop": {}}
    d["stats"] = st
  shop = st.get("shop") if isinstance(st.get("shop"), dict) else {}
  st["shop"] = shop

  idx = min(11, max(0, int(st.get("tier", 0))))
  reb = max(0, int(st.get("rebirths", 0)))
  tokens = max(0, int(st.get("tokens", reb)))
  st["tokens"] = tokens

  luck_lv = int(shop.get("luck_lv", 0))
  cap_lv = int(shop.get("cap_lv", 0))
  pay_lv = int(shop.get("pay_lv", 0))

  name, mult, _, cap = BK_TIERS[idx]
  eff_cap = int(cap * (2 ** (reb + cap_lv)))
  eff_mult = round(mult + (reb * 1.5) + (pay_lv * 2.0), 2)
  eff_luck = round((eff_mult / 2.5) + (luck_lv * 0.5), 2)

  d["perks"] = {
      "luck": eff_luck,
      "pay_mult": eff_mult,
      "cap": eff_cap,
      "rebirths": reb,
  }
  return idx, reb, name, eff_mult, eff_luck, eff_cap, tokens, shop

def bk_check_auto_rebirth(u, accs):
  if u not in accs or not isinstance(accs[u], dict):
    return ""
  d = accs[u]
  idx, reb, _, _, _, cap, tokens, shop = bk_get_stats(d)
  if d.get("stats", {}).get("auto_reb") and idx >= 11 and int(d.get("balance", 0)) >= cap:
    start_lv = int(shop.get("start_lv", 0))
    d["balance"] = 10000 if start_lv > 0 else 25
    d["stats"]["tier"] = min(5, start_lv)
    d["stats"]["rebirths"] = reb + 1
    d["stats"]["tokens"] = tokens + 1
    d.setdefault("notifications", []).append(f"🤖 AUTO-REBIRTH {reb + 1}! +1 💎 Token earned!")
    bk_get_stats(d)
    bk_save_accs(accs)
    return f"🤖 AUTO-REBIRTH {reb + 1} TRIGGERED! (+1 💎 Token)"
  return ""

def bk_build_card_html(u, accs):
  if not u or u not in accs or not isinstance(accs[u], dict):
    return (
        "<div style='padding:24px;border-radius:14px;background:#0f172a;color:#e2e8f0;text-align:center;border:1px solid #334155;'>"
        "<h2 style='margin:0;color:#38bdf8;'>🏦 Cloud Bank Vault</h2>"
        "<p style='margin:8px 0 0;color:#94a3b8;'>Log in or register above to view your balance, Rebirth Shop, or Auto-Rebirth.</p>"
        "</div>"
    )

  d = accs[u]
  idx, reb, t_name, mult, luck, cap, tokens, shop = bk_get_stats(d)
  bal = int(d.get("balance", 0))
  pct = min(100, int((bal / cap) * 100)) if cap > 0 else 100
  auto_on = bool(d.get("stats", {}).get("auto_reb", False))

  if idx < 11:
    nxt_name, _, nxt_cost, nxt_cap = BK_TIERS[idx + 1]
    cap_lv = int(shop.get("cap_lv", 0))
    next_line = f"Next Tier: <b>{nxt_name}</b> — Cost: <b>${bk_fmt(nxt_cost)}</b> (Unlocks ${bk_fmt(nxt_cap * (2 ** (reb + cap_lv)))} Cap)"
  else:
    next_line = f"🌟 <b>OMNI-MAX (100x) REACHED!</b> Fill wallet to <b>${bk_fmt(cap)}</b> to unlock 🔄 <b>REBIRTH (+1 💎)</b>!"

  alert = (
      f"<div style='color:#fbbf24;font-weight:bold;margin-top:8px;'>🚨 WALLET FULL (${bk_fmt(bal)}/${bk_fmt(cap)}) — Upgrade Tier or Rebirth!</div>"
      if bal >= cap
      else f"<div style='color:#94a3b8;font-size:13px;margin-top:8px;'>{next_line}</div>"
  )

  shop_summary = f"🍀 Lv{shop.get('luck_lv',0)} | 💰 Lv{shop.get('cap_lv',0)} | ⚡ Lv{shop.get('pay_lv',0)} | 🚀 Lv{shop.get('start_lv',0)} | 🤖 Auto-Rebirth: {'ON' if auto_on else 'OFF'}"

  return f"""
  <div style='padding:20px;border-radius:16px;background:linear-gradient(135deg,#0f172a,#1e293b);color:#f8fafc;border:1px solid #38bdf8;'>
    <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;'>
      <h2 style='margin:0;color:#f8fafc;'>👤 {u}</h2>
      <div>
        <span style='background:#7e22ce;padding:5px 12px;border-radius:20px;font-weight:bold;font-size:13px;margin-right:6px;'>💎 {tokens} Tokens</span>
        <span style='background:#0284c7;padding:5px 12px;border-radius:20px;font-weight:bold;font-size:13px;'>🔄 Rebirth {reb}</span>
      </div>
    </div>
    <div style='display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px;text-align:center;'>
      <div style='background:#020617;padding:10px;border-radius:10px;border:1px solid #334155;'>
        <div style='font-size:11px;color:#94a3b8;'>BALANCE</div>
        <div style='font-size:18px;font-weight:bold;color:#34d399;'>${bk_fmt(bal)}</div>
      </div>
      <div style='background:#020617;padding:10px;border-radius:10px;border:1px solid #334155;'>
        <div style='font-size:11px;color:#94a3b8;'>TIER</div>
        <div style='font-size:16px;font-weight:bold;color:#38bdf8;'>{t_name}</div>
      </div>
      <div style='background:#020617;padding:10px;border-radius:10px;border:1px solid #334155;'>
        <div style='font-size:11px;color:#94a3b8;'>PAYOUT / LUCK</div>
        <div style='font-size:18px;font-weight:bold;color:#c084fc;'>{mult}x / {luck}x</div>
      </div>
    </div>
    <div style='display:flex;justify-content:space-between;font-size:12px;color:#cbd5e1;margin-bottom:4px;'>
      <span>Wallet Capacity</span><span><b>${bk_fmt(bal)}</b> / ${bk_fmt(cap)} ({pct}%)</span>
    </div>
    <div style='width:100%;height:12px;background:#020617;border-radius:10px;overflow:hidden;border:1px solid #334155;'>
      <div style='width:{pct}%;height:100%;background:linear-gradient(90deg,#10b981,#38bdf8);'></div>
    </div>
    <div style='font-size:12px;color:#a5b4fc;margin-top:8px;'>🛒 Rebirth Perks: {shop_summary}</div>
    {alert}
  </div>
  """

def bk_render_all(u, accs, status=""):
  try:
    u = str(u or "")
    auto_msg = bk_check_auto_rebirth(u, accs)
    if auto_msg:
      status = auto_msg
    card = bk_build_card_html(u, accs)
    notes = []
    if u and u in accs and isinstance(accs[u], dict):
      raw_notes = accs[u].get("notifications", [])
      if isinstance(raw_notes, list):
        notes = [str(x) for x in raw_notes[-8:]]
    logs_txt = (
        "\n".join(reversed(notes))
        if notes
        else "No transactions yet. Earn money in Blind Bag Studio & deposit!"
    )

    board = []
    for k, v in accs.items():
      if isinstance(v, dict):
        st = v.get("stats") if isinstance(v.get("stats"), dict) else {}
        board.append(
            (
                int(st.get("rebirths", 0)),
                int(st.get("tier", 0)),
                int(v.get("balance", 0)),
                str(k),
            )
        )
    board.sort(reverse=True)
    lb_txt = (
        "\n".join(
            [
                f"#{i} {k} — 🔄 R{r} | {BK_TIERS[min(11, max(0, t))][0]} | 💰 ${bk_fmt(b)}"
                for i, (r, t, b, k) in enumerate(board[:8], 1)
            ]
        )
        or "No players yet."
    )
    return u, card, logs_txt, lb_txt, str(status)
  except Exception as e:
    return (
        "",
        bk_build_card_html("", {}),
        "Error loading logs.",
        "Error loading leaderboard.",
        f"⚠️ Error: {e}",
    )

def bk_auth(user, pw, mode):
  u, p = (user or "").strip(), (pw or "").strip()
  accs = bk_fetch_accs()
  if not u or not p:
    return bk_render_all("", accs, "❌ Enter both Username and Password!")
  if mode == "Register":
    if u in accs:
      return bk_render_all("", accs, "❌ Username already taken!")
    accs[u] = {
        "password": p,
        "balance": 25,
        "stats": {
            "tier": 0,
            "rebirths": 0,
            "tokens": 0,
            "auto_reb": False,
            "shop": {},
        },
        "notifications": ["🎉 Vault opened with $25!"],
    }
  elif (
      u not in accs
      or not isinstance(accs[u], dict)
      or str(accs[u].get("password", "")) != p
  ):
    return bk_render_all("", accs, "❌ Invalid Username or Password!")
  bk_get_stats(accs[u])
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"🔓 Welcome, {u}!")

def bk_upgrade_tier(u):
  u = str(u or "")
  accs = bk_fetch_accs()
  if u not in accs or not isinstance(accs[u], dict):
    return bk_render_all("", accs, "🔒 Log in first!")
  idx, _, _, _, _, _, _, _ = bk_get_stats(accs[u])
  if idx >= 11:
    return bk_render_all(
        u, accs, "🌟 Already at OMNI-MAX (100x)! Fill wallet cap to Rebirth!"
    )
  nxt_name, _, cost, _ = BK_TIERS[idx + 1]
  if int(accs[u].get("balance", 0)) < cost:
    return bk_render_all(
        u, accs, f"❌ Need ${bk_fmt(cost)} to unlock {nxt_name}!"
    )
  accs[u]["balance"] = int(accs[u].get("balance", 0)) - cost
  accs[u]["stats"]["tier"] = idx + 1
  accs[u].setdefault("notifications", []).append(
      f"⬆️ Upgraded to {nxt_name} (-${bk_fmt(cost)})"
  )
  bk_get_stats(accs[u])
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"✅ Unlocked {nxt_name}!")

def bk_do_rebirth(u):
  u = str(u or "")
  accs = bk_fetch_accs()
  if u not in accs or not isinstance(accs[u], dict):
    return bk_render_all("", accs, "🔒 Log in first!")
  idx, reb, _, _, _, cap, tokens, shop = bk_get_stats(accs[u])
  if idx < 11 or int(accs[u].get("balance", 0)) < cap:
    return bk_render_all(
        u,
        accs,
        f"🔒 Must reach OMNI-MAX (100x) with ${bk_fmt(cap)} full wallet to Rebirth!",
    )
  start_lv = int(shop.get("start_lv", 0))
  accs[u]["balance"] = 10000 if start_lv > 0 else 25
  accs[u]["stats"]["tier"] = min(5, start_lv)
  accs[u]["stats"]["rebirths"] = reb + 1
  accs[u]["stats"]["tokens"] = tokens + 1
  accs[u].setdefault("notifications", []).append(
      f"🔄 REBIRTH {reb + 1}! +1 💎 Token & +1.5x Bonus!"
  )
  bk_get_stats(accs[u])
  bk_save_accs(accs)
def bk_buy_perk(u, item_label):
  u = str(u or "")
  accs = bk_fetch_accs()
  if u not in accs or not isinstance(accs[u], dict):
    return bk_render_all("", accs, "🔒 Log in first!")
  if item_label not in BK_SHOP:
    return bk_render_all(u, accs, "❌ Select a Rebirth Shop perk!")
  _, _, _, _, _, _, tokens, shop = bk_get_stats(accs[u])
  key, cost, max_lv = BK_SHOP[item_label]
  cur_lv = int(shop.get(key, 0))
  if cur_lv >= max_lv:
    return bk_render_all(
        u,
        accs,
        f"👑 {item_label.split(' (')[0]} is already MAX Level ({max_lv})!",
    )
  if tokens < cost:
    return bk_render_all(
        u, accs, f"❌ Need {cost} 💎 Tokens (You have {tokens} 💎)!"
    )
  accs[u]["stats"]["tokens"] = tokens - cost
  shop[key] = cur_lv + 1
  accs[u].setdefault("notifications", []).append(
      f"🛒 Bought {item_label.split(' (')[0]} Lv{cur_lv + 1} (-{cost} 💎)"
  )
  bk_get_stats(accs[u])
  bk_save_accs(accs)
  return bk_render_all(
      u, accs, f"💎 Upgraded {item_label.split(' (')[0]} to Lv{cur_lv + 1}!"
  )


def bk_toggle_auto(u):
  u = str(u or "")
  accs = bk_fetch_accs()
  if u not in accs or not isinstance(accs[u], dict):
    return bk_render_all("", accs, "🔒 Log in first!")
  bk_get_stats(accs[u])
  cur = bool(accs[u]["stats"].get("auto_reb", False))
  accs[u]["stats"]["auto_reb"] = not cur
  bk_save_accs(accs)
  state_txt = "ON 🤖" if not cur else "OFF"
  return bk_render_all(u, accs, f"⚡ Auto-Rebirth is now {state_txt}!")


def bk_send_money(u, to_u, amt):
  u = str(u or "")
  rec, val = (to_u or "").strip(), int(amt or 0)
  accs = bk_fetch_accs()
  if (
      u not in accs
      or rec not in accs
      or rec == u
      or val <= 0
      or int(accs[u].get("balance", 0)) < val
  ):
    return bk_render_all(u, accs, "❌ Invalid recipient or insufficient balance!")
  _, _, _, _, _, rec_cap, _, _ = bk_get_stats(accs[rec])
  if int(accs[rec].get("balance", 0)) + val > rec_cap:
    return bk_render_all(
        u, accs, f"🚫 {rec}'s wallet cap (${bk_fmt(rec_cap)}) is full!"
    )
  accs[u]["balance"] = int(accs[u].get("balance", 0)) - val
  accs[rec]["balance"] = int(accs[rec].get("balance", 0)) + val
  for user_key, text in [
      (u, f"📤 Sent -${bk_fmt(val)} to {rec}"),
      (rec, f"📥 Received +${bk_fmt(val)} from {u}"),
  ]:
    accs[user_key].setdefault("notifications", []).append(text)
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"✅ Sent ${bk_fmt(val)} to {rec}!")


bk_init_accs = bk_fetch_accs()
_, bk_init_card, bk_init_logs, bk_init_lb, _ = bk_render_all("", bk_init_accs)

with gr.Blocks(
    title="Cloud Bank Vault", theme=gr.themes.Soft(primary_hue="sky")
) as bank_app:
  bk_user_state = gr.State("")
  gr.Markdown("# 🏦 Cloud Bank Vault — Rebirth Shop, Auto-Rebirth & 12 Tiers")

  bk_tut_step = gr.State(0)
  with gr.Accordion("🎓 Vault Tutorial — Guide by Helper", open=True):
    bk_tut_html = gr.HTML(value=bk_render_tut(0)[1])
    with gr.Row():
      bk_tut_prev = gr.Button("⬅️ Previous Tip")
      bk_tut_next = gr.Button("Next Tip ➡️", variant="primary")
  bk_tut_prev.click(
      lambda i: bk_render_tut(i - 1),
      [bk_tut_step],
      [bk_tut_step, bk_tut_html],
  )
  bk_tut_next.click(
      lambda i: bk_render_tut(i + 1),
      [bk_tut_step],
      [bk_tut_step, bk_tut_html],
  )

  with gr.Row():
    u_box = gr.Textbox(label="Username", placeholder="Enter username")
    p_box = gr.Textbox(
        label="Password", type="password", placeholder="••••••••"
    )
    mode = gr.Radio(["Login", "Register"], value="Login", label="Action")
    go_btn = gr.Button("🔓 Enter Vault", variant="primary")

  card_html = gr.HTML(value=bk_init_card)
  status_box = gr.Textbox(
      value="Ready — log in or register above!",
      interactive=False,
      label="Status",
  )

  with gr.Row():
    ref_btn = gr.Button("🔄 Sync Balance")
    upg_btn = gr.Button("⬆️ Upgrade Tier", variant="primary")
    reb_btn = gr.Button("🔄 REBIRTH (+1 💎)", variant="stop")
    auto_btn = gr.Button("🤖 Toggle Auto-Rebirth", variant="secondary")

  with gr.Row():
    shop_dd = gr.Dropdown(
        list(BK_SHOP.keys()),
        value=list(BK_SHOP.keys())[0],
        label="💎 Rebirth Shop (Spend Rebirth Tokens)",
    )
    buy_btn = gr.Button("🛒 Buy Permanent Perk", variant="primary")

  with gr.Row():
    logs_box = gr.Textbox(
        value=bk_init_logs,
        lines=7,
        interactive=False,
        label="📜 Recent Statements & Game Deposits",
    )
    lb_box = gr.Textbox(
        value=bk_init_lb,
        lines=7,
        interactive=False,
        label="🏆 Rebirth & Wealth Leaderboard",
    )

  with gr.Row():
    to_box = gr.Textbox(
        label="Send to Friend (Username)", placeholder="Friend's username"
    )
    amt_box = gr.Number(label="Amount ($)", value=50)
    send_btn = gr.Button("💸 Transfer", variant="primary")

  bk_outs = [bk_user_state, card_html, logs_box, lb_box, status_box]
  go_btn.click(bk_auth, [u_box, p_box, mode], bk_outs)
  ref_btn.click(
      lambda u: bk_render_all(u, bk_fetch_accs(), "✅ Synced!"),
      [bk_user_state],
      bk_outs,
  )
  upg_btn.click(bk_upgrade_tier, [bk_user_state], bk_outs)
  reb_btn.click(bk_do_rebirth, [bk_user_state], bk_outs)
  auto_btn.click(bk_toggle_auto, [bk_user_state], bk_outs)
  buy_btn.click(bk_buy_perk, [bk_user_state, shop_dd], bk_outs)
  send_btn.click(bk_send_money, [bk_user_state, to_box, amt_box], bk_outs)

bank_app.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 8080)),
    ssr_mode=False,
)
