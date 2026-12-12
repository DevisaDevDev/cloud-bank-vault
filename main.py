import gradio as gr
import requests

BK_HOST = "my-banking-app-85dfc-default-rtdb.asia-southeast1.firebasedatabase.app"
BK_DB_URL = "https://" + BK_HOST

BK_TIERS = [
    ("🌱 Starter (0.5x)", 0.5, 0, 1000),
    ("🥉 Bronze (1x)", 1.0, 1250, 4000),
    ("🥈 Silver (2x)", 2.0, 5000, 15000),
    ("🥇 Gold (4x)", 4.0, 22500, 45000),
    ("💎 Diamond (6x)", 6.0, 75000, 115000),
    ("🔥 Titan (10x)", 10.0, 200000, 500000),
    ("☄️ Astral (15x)", 15.0, 700000, 15000000),
    ("🔮 Nebula (22x)", 22.0, 16000000, 500000000),
    ("🕳️ Void (32x)", 32.0, 500000000, 15000000000),
    ("🌞 Solar (45x)", 45.0, 16000000000, 100000000000),
    ("🌌 Cosmic (65x)", 65.0, 120000000000, 5000000000000),
    ("🌟 OMNI-MAX (100x)", 100.0, 5000000000000, 100000000000000),
]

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
    return 0, 0, BK_TIERS[0][0], 0.5, 0.2, 1000
  st = d.get("stats")
  if not isinstance(st, dict):
    st = {"tier": 0, "rebirths": 0}
    d["stats"] = st
  idx = min(11, max(0, int(st.get("tier", 0))))
  reb = max(0, int(st.get("rebirths", 0)))
  name, mult, cost, cap = BK_TIERS[idx]
  eff_cap = cap * (2 ** reb)
  eff_mult = round(mult + reb * 1.5, 2)
  eff_luck = round(eff_mult / 2.5, 2)
  d["perks"] = {
      "luck": eff_luck,
      "pay_mult": eff_mult,
      "cap": eff_cap,
      "rebirths": reb,
  }
  return idx, reb, name, eff_mult, eff_luck, eff_cap

def bk_build_card_html(u, accs):
  if not u or u not in accs or not isinstance(accs[u], dict):
    return (
        "<div style='padding:24px;border-radius:14px;background:#0f172a;color:#e2e8f0;text-align:center;border:1px solid #334155;'>"
        "<h2 style='margin:0;color:#38bdf8;'>🏦 Cloud Bank Vault</h2>"
        "<p style='margin:8px 0 0;color:#94a3b8;'>Log in or register above to view your balance, upgrade multipliers, or Rebirth.</p>"
        "</div>"
    )

  d = accs[u]
  idx, reb, t_name, mult, luck, cap = bk_get_stats(d)
  bal = int(d.get("balance", 0))
  pct = min(100, int((bal / cap) * 100)) if cap > 0 else 100

  if idx < 11:
    nxt_name, _, nxt_cost, nxt_cap = BK_TIERS[idx + 1]
    next_line = f"Next Tier: <b>{nxt_name}</b> — Cost: <b>${nxt_cost:,}</b> (Unlocks ${nxt_cap * (2 ** reb):,} Cap)"
  else:
    next_line = f"🌟 <b>OMNI-MAX (100x) REACHED!</b> Fill wallet to <b>${cap:,}</b> to unlock 🔄 <b>REBIRTH</b>!"

  alert = (
      f"<div style='color:#fbbf24;font-weight:bold;margin-top:8px;'>🚨 WALLET FULL (${bal:,}/${cap:,}) — Upgrade Tier or Rebirth to deposit more!</div>"
      if bal >= cap
      else f"<div style='color:#94a3b8;font-size:13px;margin-top:8px;'>{next_line}</div>"
  )

  return f"""
  <div style='padding:20px;border-radius:16px;background:linear-gradient(135deg,#0f172a,#1e293b);color:#f8fafc;border:1px solid #38bdf8;'>
    <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;'>
      <h2 style='margin:0;color:#f8fafc;'>👤 {u}</h2>
      <span style='background:#0284c7;padding:5px 14px;border-radius:20px;font-weight:bold;font-size:13px;'>🔄 Rebirth {reb}</span>
    </div>
    <div style='display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px;text-align:center;'>
      <div style='background:#020617;padding:10px;border-radius:10px;border:1px solid #334155;'>
        <div style='font-size:11px;color:#94a3b8;'>BALANCE</div>
        <div style='font-size:18px;font-weight:bold;color:#34d399;'>${bal:,}</div>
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
      <span>Wallet Capacity</span><span><b>${bal:,}</b> / ${cap:,} ({pct}%)</span>
    </div>
    <div style='width:100%;height:12px;background:#020617;border-radius:10px;overflow:hidden;border:1px solid #334155;'>
      <div style='width:{pct}%;height:100%;background:linear-gradient(90deg,#10b981,#38bdf8);'></div>
    </div>
    {alert}
  </div>
  """

def bk_render_all(u, accs, status=""):
  try:
    u = str(u or "")
    card = bk_build_card_html(u, accs)
    notes = []
    if u and u in accs and isinstance(accs[u], dict):
      raw_notes = accs[u].get("notifications", [])
      if isinstance(raw_notes, list):
        notes = [str(x) for x in raw_notes[-8:]]
    logs_txt = "\n".join(reversed(notes)) if notes else "No transactions yet. Earn money in Blind Bag Studio & deposit!"

    board = []
    for k, v in accs.items():
      if isinstance(v, dict):
        st = v.get("stats") if isinstance(v.get("stats"), dict) else {}
        board.append((int(st.get("rebirths", 0)), int(st.get("tier", 0)), int(v.get("balance", 0)), str(k)))
    board.sort(reverse=True)
    lb_txt = "\n".join(
        [f"#{i} {k} — 🔄 R{r} | {BK_TIERS[min(11, max(0, t))][0]} | 💰 ${b:,}" for i, (r, t, b, k) in enumerate(board[:8], 1)]
    ) or "No players yet."
    return u, card, logs_txt, lb_txt, str(status)
  except Exception as e:
    return "", bk_build_card_html("", {}), "Error loading logs.", "Error loading leaderboard.", f"⚠️ Error: {e}"

def bk_auth(user, pw, mode):
  u, p = (user or "").strip(), (pw or "").strip()
  accs = bk_fetch_accs()
  if not u or not p:
    return bk_render_all("", accs, "❌ Enter both Username and Password!")
  if mode == "Register":
    if u in accs:
      return bk_render_all("", accs, "❌ Username already taken!")
    accs[u] = {"password": p, "balance": 25, "stats": {"tier": 0, "rebirths": 0}, "notifications": ["🎉 Vault opened with $25!"]}
  elif u not in accs or not isinstance(accs[u], dict) or str(accs[u].get("password", "")) != p:
    return bk_render_all("", accs, "❌ Invalid Username or Password!")
  bk_get_stats(accs[u])
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"🔓 Welcome, {u}!")

def bk_upgrade_tier(u):
  u = str(u or "")
  accs = bk_fetch_accs()
  if u not in accs or not isinstance(accs[u], dict):
    return bk_render_all("", accs, "🔒 Log in first!")
  idx, _, _, _, _, _ = bk_get_stats(accs[u])
  if idx >= 11:
    return bk_render_all(u, accs, "🌟 Already at OMNI-MAX (100x)! Fill wallet cap to Rebirth!")
  nxt_name, _, cost, _ = BK_TIERS[idx + 1]
  if int(accs[u].get("balance", 0)) < cost:
    return bk_render_all(u, accs, f"❌ Need ${cost:,} to unlock {nxt_name}!")
  accs[u]["balance"] = int(accs[u].get("balance", 0)) - cost
  accs[u]["stats"]["tier"] = idx + 1
  if not isinstance(accs[u].get("notifications"), list):
    accs[u]["notifications"] = []
  accs[u]["notifications"].append(f"⬆️ Upgraded to {nxt_name} (-${cost:,})")
  bk_get_stats(accs[u])
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"✅ Unlocked {nxt_name}!")

def bk_do_rebirth(u):
  u = str(u or "")
  accs = bk_fetch_accs()
  if u not in accs or not isinstance(accs[u], dict):
    return bk_render_all("", accs, "🔒 Log in first!")
  idx, reb, _, _, _, cap = bk_get_stats(accs[u])
  if idx < 11 or int(accs[u].get("balance", 0)) < cap:
    return bk_render_all(u, accs, f"🔒 Must reach OMNI-MAX (100x) with ${cap:,} full wallet to Rebirth!")
  accs[u]["balance"] = 25
  accs[u]["stats"] = {"tier": 0, "rebirths": reb + 1}
  if not isinstance(accs[u].get("notifications"), list):
    accs[u]["notifications"] = []
  accs[u]["notifications"].append(f"🔄 REBIRTH {reb + 1}! +1.5x Bonus & 2x Cap!")
  bk_get_stats(accs[u])
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"🔥 REBIRTH {reb + 1} COMPLETE!")

def bk_send_money(u, to_u, amt):
  u = str(u or "")
  rec, val = (to_u or "").strip(), int(amt or 0)
  accs = bk_fetch_accs()
  if u not in accs or rec not in accs or rec == u or val <= 0 or int(accs[u].get("balance", 0)) < val:
    return bk_render_all(u, accs, "❌ Invalid recipient or insufficient balance!")
  _, _, _, _, _, rec_cap = bk_get_stats(accs[rec])
  if int(accs[rec].get("balance", 0)) + val > rec_cap:
    return bk_render_all(u, accs, f"🚫 {rec}'s wallet cap (${rec_cap:,}) is full!")
  accs[u]["balance"] = int(accs[u].get("balance", 0)) - val
  accs[rec]["balance"] = int(accs[rec].get("balance", 0)) + val
  for user_key, text in [(u, f"📤 Sent -${val:,} to {rec}"), (rec, f"📥 Received +${val:,} from {u}")]:
    if not isinstance(accs[user_key].get("notifications"), list):
      accs[user_key]["notifications"] = []
    accs[user_key]["notifications"].append(text)
  bk_save_accs(accs)
  return bk_render_all(u, accs, f"✅ Sent ${val:,} to {rec}!")

bk_init_accs = bk_fetch_accs()
_, bk_init_card, bk_init_logs, bk_init_lb, _ = bk_render_all("", bk_init_accs)

with gr.Blocks(title="Cloud Bank Vault", theme=gr.themes.Soft(primary_hue="sky")) as bank_app:
  bk_user_state = gr.State("")
  gr.Markdown("# 🏦 Cloud Bank Vault (`0.5x` → `100x` & Rebirth)")
  with gr.Row():
    u_box = gr.Textbox(label="Username", placeholder="Enter username")
    p_box = gr.Textbox(label="Password", type="password", placeholder="••••••••")
    mode = gr.Radio(["Login", "Register"], value="Login", label="Action")
    go_btn = gr.Button("🔓 Enter Vault", variant="primary")

  card_html = gr.HTML(value=bk_init_card)
  status_box = gr.Textbox(value="Ready — log in or register above!", interactive=False, label="Status")

  with gr.Row():
    ref_btn = gr.Button("🔄 Sync Balance")
    upg_btn = gr.Button("⬆️ Upgrade Tier", variant="primary")
    reb_btn = gr.Button("🔄 REBIRTH", variant="stop")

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
  send_btn.click(bk_send_money, [bk_user_state, to_box, amt_box], bk_outs)

import os
bank_app.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 8080)))
