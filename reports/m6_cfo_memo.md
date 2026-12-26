# M6 — 1-Page CFO Decision Memo: Zippto Night Owl

**To:** Chief Financial Officer & Head of Growth, Zippto  
**From:** Data Analytics  
**Date:** December 2026  
**Subject:** Decision on Midnight–4 AM Delivery & Free-Delivery Subsidy (Weeks 9–16 Audited Readout)

---

## Executive Decision

**Keep night delivery selectively — do not shut it down nationwide, and end the free-delivery subsidy immediately.**

Both sides of the debate are half right: nights currently burn **₹6.32L over 8 weeks** (`-₹21.52/order`), yet **85.72%** of night buyers repeat. The losses are driven by **waived delivery fees**, **low-density stores in Gurugram & Hyderabad**, and the **3–4 AM dead hour** — not by broken core unit economics. Execute a 3-step operational reset:

1. **End free delivery immediately and restore the ₹25 night fee across all 4 cities.** This alone flips Bengaluru (`+₹10.67/order`) and Mumbai (`+₹4.52/order`) contribution-margin positive at current volumes.
2. **Trim the 03:00–04:00 AM window (operate 00:00–03:00 IST).** Hour 3 generates only **10.1%** of night orders (`2,963`) but drives **₹3.69L** of loss (`-₹124.64/order`) — **58%** of total night losses.
3. **Consolidate night dark stores in Gurugram and Hyderabad from 4 → 2 stores each** (keeping all 4 night stores open in Bengaluru and Mumbai). Halving fixed overhead raises density from ~23 to ~46 orders/store-night — comfortably above the ~37 orders/store-night paid-fee breakeven.

---

## Three Pieces of Audited Evidence

1. **Variable Economics Are Positive; Fixed Overhead & Low Density Drive the Loss (M2):**  
   Across `29,343` clean night orders (Weeks 9–16), night orders earn **+₹48.71/order** in variable margin (`₹113.71` net revenue minus `₹58` rider and `₹7` packaging), but **₹70.23/order** of fixed store overhead (`₹2,300 × 16 stores × 56 nights = ₹20.61L`) pushes blended margin to **-₹21.52/order** (vs. **+₹97.17/order** day). Among paying `control` users (₹25 fee), **Bengaluru (+₹10.67)** and **Mumbai (+₹4.52)** are already profitable, while **Hyderabad (-₹52.14)** and **Gurugram (-₹50.65)** run at half the order density (`22.6` and `23.4` orders/store-night vs. `45.0` and `40.1`).

2. **Free Delivery Is Value-Destructive and Purely a Novelty Effect (M4):**  
   In the randomised experiment (`21,098` free vs. `20,902` control; SRM `p = 0.3389`), free delivery lifted pooled night orders/user by **+14.85%** (`p < 0.0001`), but **failed to lift conversion** (`+1.67%, p = 0.3773`) or **AOV** (`+0.21%, p = 0.7072`). Crucially, the lift peaked at **+36.57%** in Week 9 and **decayed to +7.47% in Week 15 (`p = 0.062`) and -0.03% in Week 16 (`p = 0.994`)**. Waiving the ₹25 fee destroyed **-₹12.48/assigned user** in night variable margin (`-30.96%, p < 0.0001`) and **-₹7.46/user** in total Day+Night variable margin (`p = 0.0204`).

3. **Real Night Habit, Zero Daytime Halo (M3 & Bonus):**  
   **85.72%** of night buyers (`7,687 / 8,968`) placed 2+ night orders, proving real midnight demand worth serving profitably. However, a Difference-in-Differences test across Pre-Launch (Weeks 1–8) vs. Post-Launch (Weeks 9–16) shows **no daytime halo** (`-0.053` day orders/user, `p = 0.0889`; `-₹31.69` day GMV/user, `p = 0.1102`), ruling out daytime cross-subsidy as a rationale for unprofitable night stores.

---

## Key Risks & Mitigations

| Risk | Why It Matters | Mitigation |
| :--- | :--- | :--- |
| **Volume dip after restoring ₹25 fee** | If orders fall below ~37/store-night in Bengaluru/Mumbai, stores dip negative again. | Week 16 lift was already `-0.03%`, indicating low steady-state elasticity; track store-night density weekly against the 37-order breakeven floor. |
| **SLA & refund drag from store consolidation** | Halving night stores in Gurugram/Hyderabad widens delivery radius, risking on-time % (`80.31%`) and night refunds (`2.72%` vs. `1.81%` day). | Retain the 15-min night SLA, close the lowest-density outer stores first, and gate further cuts on keeping refunds < 3.0%. |
| **Experiment & forecast uncertainty** | Shared rider pools (SUTVA), minor `+1.05 pp` pre-launch active-user imbalance (`p = 0.0017`), and downward 4-week forecast drift (`13,433` orders, `4.61%` MAPE). | Run a 2-week city-level P&L review post-reset before deciding whether to expand or exit Gurugram/Hyderabad permanently. |
