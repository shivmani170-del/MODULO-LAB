/**
 * MODULO LAB — Interactive HTML5 Canvas Simulation Engine
 * All mathematical values are computed by Python; JS animates the exact trace.
 */

window.ModuloSimulations = (function () {
  const activeControllers = new Map();

  function clearCanvas(ctx, w, h) {
    ctx.fillStyle = "#050a16";
    ctx.fillRect(0, 0, w, h);
  }

  function drawBadge(ctx, text, x, y, bg = "rgba(34,211,238,0.16)", border = "#22d3ee") {
    ctx.save();
    ctx.font = "bold 13px monospace";
    const padX = 12;
    const width = ctx.measureText(text).width + padX * 2;
    ctx.fillStyle = bg;
    ctx.strokeStyle = border;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(x, y, width, 26, 8);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#e2e8f0";
    ctx.textBaseline = "middle";
    ctx.fillText(text, x + padX, y + 13);
    ctx.restore();
  }

  function drawCircleRing(ctx, cx, cy, r, modulus, activeIdx, labels, highlightSet = new Set(), secondaryIdx = null) {
    const nDisplay = Math.min(modulus, 24);
    ctx.save();
    ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();

    for (let i = 0; i < nDisplay; i++) {
      const angle = -Math.PI / 2 + (i / nDisplay) * Math.PI * 2;
      const x = cx + Math.cos(angle) * r;
      const y = cy + Math.sin(angle) * r;
      const isPrimary = i === (activeIdx % nDisplay);
      const isSecondary = secondaryIdx !== null && i === (secondaryIdx % nDisplay);
      const isHighlight = highlightSet.has(i);

      ctx.beginPath();
      ctx.arc(x, y, isPrimary ? 16 : 12, 0, Math.PI * 2);
      ctx.fillStyle = isPrimary
        ? "#22d3ee"
        : isSecondary
        ? "#a855f7"
        : isHighlight
        ? "rgba(16, 185, 129, 0.35)"
        : "#0f172a";
      ctx.fill();
      ctx.strokeStyle = isPrimary ? "#fff" : isHighlight ? "#10b981" : "rgba(148,163,184,0.4)";
      ctx.lineWidth = isPrimary ? 2.2 : 1.2;
      ctx.stroke();

      ctx.fillStyle = isPrimary ? "#03101f" : "#e2e8f0";
      ctx.font = "bold 11px monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const lbl = labels && labels[i] ? String(labels[i]).slice(0, 3) : String(i);
      ctx.fillText(lbl, x, y);
    }

    // Pointer hand from center
    const ptrAngle = -Math.PI / 2 + ((activeIdx % nDisplay) / nDisplay) * Math.PI * 2;
    ctx.strokeStyle = "#22d3ee";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(ptrAngle) * (r - 20), cy + Math.sin(ptrAngle) * (r - 20));
    ctx.stroke();
    ctx.restore();
  }

  function createSimulationController(canvas, controlsHost, simData) {
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    let frame = 0;
    let totalFrames = 60;
    let running = false;
    let paused = false;
    let speed = 1;
    let rafId = null;
    let lastTick = 0;

    const mode = simData.mode || "circle_step";

    // Determine meaningful step counts from Python output
    if (mode === "circle_step" || mode === "circle_op") {
      const stepsRaw = Math.abs(simData.steps_count ?? simData.delta ?? 10);
      totalFrames = Math.max(1, Math.min(stepsRaw, 120));
    } else if (mode === "weekday_wheel") {
      totalFrames = Math.max(1, Math.min(Math.abs(simData.days || 10), 120));
    } else if (mode === "season_wheel") {
      totalFrames = Math.max(1, Math.min(simData.additional_months || 12, 60));
    } else if (mode === "clock_hands") {
      totalFrames = 60;
    } else if (mode === "rainfall_bars") {
      totalFrames = 12;
    } else if (mode === "shift_rotation") {
      totalFrames = Math.max(1, simData.days || 7);
    } else if (mode === "crt_cycles") {
      totalFrames = Math.max(12, Math.min((simData.solution || 15) + 4, 80));
    } else if (mode === "mod_pow" || mode === "rsa_pipeline") {
      totalFrames = Math.max(6, (simData.trace && simData.trace.length) ? simData.trace.length : 9);
    } else if (mode === "wilson_factorial") {
      totalFrames = Math.max(2, (simData.trace && simData.trace.length) ? simData.trace.length : 8);
    } else if (mode === "isbn_weights") {
      totalFrames = 10;
    } else {
      totalFrames = 30;
    }

    function drawFrame(step) {
      clearCanvas(ctx, W, H);
      const progress = totalFrames > 0 ? Math.min(1, step / totalFrames) : 1;

      if (mode === "circle_step" || mode === "circle_op") {
        const mod = simData.modulus || 7;
        const rawTotal = mode === "circle_step" ? (simData.steps_count || 0) : (simData.delta || 0);
        const start = simData.start || 0;
        const currentStepVal = Math.round(rawTotal * progress);
        const currentPos = ((start + currentStepVal) % mod + mod) % mod;
        const finalPos = simData.remainder;

        if (mod <= 24) {
          drawCircleRing(ctx, 185, H / 2, 102, mod, progress >= 1 ? finalPos : currentPos, null, new Set([finalPos]));
        } else {
          // Number-line wrap bar for large modulus
          ctx.fillStyle = "#0f172a";
          ctx.fillRect(40, 115, 300, 32);
          const fillW = (finalPos / mod) * 300 * progress;
          ctx.fillStyle = "#22d3ee";
          ctx.fillRect(40, 115, fillW, 32);
          ctx.strokeStyle = "#38bdf8";
          ctx.strokeRect(40, 115, 300, 32);
        }
        drawBadge(ctx, simData.label || "Modular Cycle", 355, 42);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "14px sans-serif";
        ctx.fillText(`Modulus n = ${mod}`, 355, 95);
        ctx.fillText(`Simulated offset: ${currentStepVal} / ${rawTotal}`, 355, 122);
        ctx.fillText(`Current residue: ${progress >= 1 ? finalPos : currentPos}`, 355, 149);
        ctx.fillStyle = "#34d399";
        ctx.font = "bold 15px monospace";
        ctx.fillText(`Final Remainder = ${finalPos}`, 355, 186);

      } else if (mode === "congruence_compare") {
        const mod = simData.modulus;
        const curA = Math.round(simData.rem_a * progress);
        const curB = Math.round(simData.rem_b * progress);
        drawCircleRing(ctx, 185, H / 2, 100, mod, progress >= 1 ? simData.rem_a : curA, null, new Set([simData.rem_a, simData.rem_b]), progress >= 1 ? simData.rem_b : curB);
        drawBadge(ctx, `${simData.a} mod ${mod} = ${simData.rem_a}`, 350, 50);
        drawBadge(ctx, `${simData.b} mod ${mod} = ${simData.rem_b}`, 350, 90, "rgba(168,85,247,0.18)", "#a855f7");
        ctx.fillStyle = simData.is_congruent ? "#34d399" : "#fb7185";
        ctx.font = "bold 16px sans-serif";
        ctx.fillText(simData.is_congruent ? "Same residue slot → Congruent ✓" : "Different slots → Not Congruent ✗", 350, 160);

      } else if (mode === "weekday_wheel") {
        const labels = simData.labels || ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
        const start = simData.start_index || 0;
        const delta = simData.days || 0;
        const curOffset = Math.round(delta * progress);
        const curIdx = ((start + curOffset) % 7 + 7) % 7;
        drawCircleRing(ctx, 185, H / 2, 102, 7, progress >= 1 ? simData.result_index : curIdx, labels, new Set([simData.result_index]));
        drawBadge(ctx, `Start: ${labels[start]}`, 350, 42);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "14px sans-serif";
        ctx.fillText(`Weeks completed: ${Math.floor(Math.abs(curOffset) / 7)} / ${simData.complete_weeks}`, 350, 96);
        ctx.fillText(`Remaining day shift: ${simData.remaining_days}`, 350, 124);
        ctx.fillStyle = "#34d399";
        ctx.font = "bold 16px sans-serif";
        ctx.fillText(`Target Weekday: ${labels[simData.result_index]}`, 350, 168);

      } else if (mode === "season_wheel") {
        const months = simData.months || [];
        const labels = months.map(m => m.name);
        const start = (simData.start_month || 1) - 1;
        const add = simData.additional_months || 0;
        const curStep = Math.round(add * progress);
        const curIdx = (start + curStep) % 12;
        const targetIdx = (simData.future_month || 1) - 1;
        drawCircleRing(ctx, 185, H / 2, 104, 12, progress >= 1 ? targetIdx : curIdx, labels, new Set([targetIdx]));
        const curInfo = months[progress >= 1 ? targetIdx : curIdx] || {};
        drawBadge(ctx, `Month: ${curInfo.full_name || ""}`, 350, 48);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "14px sans-serif";
        ctx.fillText(`Months elapsed: ${curStep} / ${add}`, 350, 102);
        ctx.fillText(`Calendar Phase: ${curInfo.season || ""}`, 350, 130);
        ctx.fillStyle = "#a78bfa";
        ctx.font = "12px sans-serif";
        ctx.fillText("Cyclic calendar model (not weather forecasting)", 350, 172);

      } else if (mode === "clock_hands") {
        const cx = 175, cy = H / 2, r = 98;
        ctx.strokeStyle = "#38bdf8";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.stroke();

        const ticks = simData.hour_mod === 24 ? 24 : 12;
        for (let i = 0; i < ticks; i++) {
          const ang = -Math.PI / 2 + (i / ticks) * Math.PI * 2;
          const x = cx + Math.cos(ang) * (r - 16);
          const y = cy + Math.sin(ang) * (r - 16);
          ctx.fillStyle = "#94a3b8";
          ctx.font = "10px monospace";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          const lbl = simData.hour_mod === 12 ? (i === 0 ? "12" : String(i)) : String(i);
          ctx.fillText(lbl, x, y);
        }

        const startMins = (simData.start_hour % simData.hour_mod) * 60 + simData.start_min;
        const totalCurMins = startMins + (simData.total_delta_minutes || 0) * progress;
        const curMin = ((totalCurMins % 60) + 60) % 60;
        const curHour = ((totalCurMins / 60) % simData.hour_mod + simData.hour_mod) % simData.hour_mod;

        const minAng = -Math.PI / 2 + (curMin / 60) * Math.PI * 2;
        const hrAng = -Math.PI / 2 + (curHour / simData.hour_mod) * Math.PI * 2;

        // Hour hand
        ctx.strokeStyle = "#a855f7";
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(hrAng) * (r * 0.5), cy + Math.sin(hrAng) * (r * 0.5));
        ctx.stroke();

        // Minute hand
        ctx.strokeStyle = "#22d3ee";
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(minAng) * (r * 0.72), cy + Math.sin(minAng) * (r * 0.72));
        ctx.stroke();

        drawBadge(ctx, `Mode: ${simData.hour_mod}-Hour`, 340, 48);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "14px sans-serif";
        ctx.fillText(`Start: ${String(simData.start_hour).padStart(2,"0")}:${String(simData.start_min).padStart(2,"0")}`, 340, 100);
        ctx.fillStyle = "#34d399";
        ctx.font = "bold 22px monospace";
        ctx.fillText(`Result: ${String(simData.final_hour).padStart(2,"0")}:${String(simData.final_min).padStart(2,"0")}`, 340, 146);

      } else if (mode === "rainfall_bars") {
        const vals = simData.values || [];
        const labels = simData.labels || [];
        const maxV = Math.max(...vals, 1);
        const visibleCount = Math.max(1, Math.ceil(progress * 12));
        const baseX = 55, baseY = H - 40, chartW = W - 90, chartH = H - 90;
        const barW = chartW / 12 - 8;

        for (let i = 0; i < visibleCount; i++) {
          const h = (vals[i] / maxV) * chartH;
          const x = baseX + i * (barW + 8);
          const y = baseY - h;
          ctx.fillStyle = i === simData.wettest_idx ? "#22d3ee" : i === simData.driest_idx ? "#f59e0b" : "#3b82f6";
          ctx.fillRect(x, y, barW, h);
          ctx.fillStyle = "#cbd5e1";
          ctx.font = "11px monospace";
          ctx.textAlign = "center";
          ctx.fillText(labels[i], x + barW / 2, baseY + 15);
          ctx.fillText(Math.round(vals[i]), x + barW / 2, y - 6);
        }
        drawBadge(ctx, "Monthly Rainfall Progression (Mod 12 Cycle)", 55, 14);

      } else if (mode === "crt_cycles") {
        const congs = simData.congruences || [];
        const sol = simData.solution ?? 0;
        const maxX = Math.max(sol + 3, 20);
        const curX = Math.floor(progress * maxX);
        drawBadge(ctx, simData.has_solution ? `CRT Sync Point x = ${sol} (mod ${simData.combined_modulus})` : "Incompatible System", 36, 14);

        congs.forEach((c, idx) => {
          const y = 78 + idx * 48;
          ctx.fillStyle = "#cbd5e1";
          ctx.font = "12px monospace";
          ctx.fillText(`x ≡ ${c.r} (mod ${c.m})`, 36, y);
          const trackX = 185, trackW = W - 220;
          ctx.strokeStyle = "rgba(148,163,184,0.25)";
          ctx.beginPath();
          ctx.moveTo(trackX, y - 4);
          ctx.lineTo(trackX + trackW, y - 4);
          ctx.stroke();

          for (let x = 0; x <= Math.min(curX, maxX); x++) {
            if (x % c.m === c.r) {
              const px = trackX + (x / maxX) * trackW;
              const isMatch = simData.has_solution && x === sol;
              ctx.beginPath();
              ctx.arc(px, y - 4, isMatch ? 7 : 4.5, 0, Math.PI * 2);
              ctx.fillStyle = isMatch ? "#34d399" : "#22d3ee";
              ctx.fill();
            }
          }
        });

      } else if (mode === "shift_rotation") {
        const names = simData.shift_names || ["Morning","Evening","Night"];
        const sched = simData.schedule || [];
        const dayIdx = Math.min((simData.days || 1) - 1, Math.floor(progress * (simData.days || 1)));
        drawBadge(ctx, `Day ${dayIdx + 1} / ${simData.days} (Modulo ${simData.modulus})`, 36, 16);
        sched.slice(0, 6).forEach((row, idx) => {
          const y = 72 + idx * 34;
          const sh = row.shifts[dayIdx] || {};
          ctx.fillStyle = "#e2e8f0";
          ctx.font = "13px sans-serif";
          ctx.fillText(row.employee, 36, y);
          ctx.fillStyle = sh.shift_index === 0 ? "#22d3ee" : sh.shift_index === 1 ? "#a855f7" : "#34d399";
          ctx.fillRect(150, y - 14, 150, 22);
          ctx.fillStyle = "#03101f";
          ctx.font = "bold 12px sans-serif";
          ctx.fillText(sh.shift_name || "", 162, y);
        });

      } else if (mode === "mod_pow" || mode === "rsa_pipeline") {
        const trace = simData.trace || [];
        drawBadge(ctx, simData.label || `RSA ${simData.stage || ""}`, 32, 16);
        if (trace.length > 0) {
          const visible = Math.max(1, Math.ceil(progress * trace.length));
          const startIdx = Math.max(0, visible - 6);
          trace.slice(startIdx, visible).forEach((item, i) => {
            ctx.fillStyle = i === visible - startIdx - 1 ? "#22d3ee" : "#cbd5e1";
            ctx.font = "12px monospace";
            ctx.fillText(`• ${item.action || JSON.stringify(item)}`, 34, 68 + i * 28);
          });
        } else {
          ctx.fillStyle = "#cbd5e1";
          ctx.font = "14px monospace";
          ctx.fillText(`p=${simData.p}, q=${simData.q}, n=${simData.n}, φ=${simData.phi}`, 34, 80);
          ctx.fillText(`Public e=${simData.e}, Private d=${simData.d}`, 34, 114);
        }

      } else if (mode === "linear_congruence") {
        const n = simData.n || 6;
        const sols = new Set(simData.solutions || []);
        const first = (simData.solutions && simData.solutions[0]) || 0;
        drawCircleRing(ctx, 185, H / 2, 102, n, first, null, sols);
        drawBadge(ctx, `${simData.a}x ≡ ${simData.b} (mod ${n})`, 350, 48);
        ctx.fillStyle = simData.has_solution ? "#34d399" : "#fb7185";
        ctx.font = "14px monospace";
        ctx.fillText(simData.has_solution ? `Solutions: [${(simData.solutions || []).slice(0,8).join(", ")}]` : "No Solution (gcd ∤ b)", 350, 108);

      } else if (mode === "euler_totient") {
        const coprimes = new Set(simData.coprimes_sample || []);
        drawCircleRing(ctx, 185, H / 2, 102, simData.n, 1, null, coprimes);
        drawBadge(ctx, `φ(${simData.n}) = ${simData.phi}`, 350, 48);
        ctx.fillStyle = "#34d399";
        ctx.font = "14px monospace";
        ctx.fillText(`${simData.a}^${simData.phi} mod ${simData.n} = ${simData.result}`, 350, 108);
        ctx.fillStyle = "#94a3b8";
        ctx.font = "12px sans-serif";
        ctx.fillText("Green nodes = coprime residues mod n", 350, 140);

      } else if (mode === "wilson_factorial") {
        const trace = simData.trace || [];
        drawBadge(ctx, `Wilson Test p = ${simData.p} (${simData.is_prime ? "Prime" : "Composite"})`, 34, 16);
        const visible = Math.max(1, Math.ceil(progress * trace.length));
        trace.slice(Math.max(0, visible - 6), visible).forEach((row, i) => {
          ctx.fillStyle = "#cbd5e1";
          ctx.font = "13px monospace";
          ctx.fillText(`${row.k}! mod ${simData.p} = ${row.running_mod}`, 36, 72 + i * 28);
        });

      } else if (mode === "isbn_weights") {
        const chars = simData.chars || [];
        const terms = simData.terms || [];
        const count = Math.max(1, Math.ceil(progress * chars.length));
        drawBadge(ctx, `ISBN-10 Mod 11 Check: sum=${simData.total} (mod 11 = ${simData.mod_11})`, 32, 16);
        for (let i = 0; i < count; i++) {
          const x = 34 + i * 66;
          ctx.fillStyle = "rgba(59,130,246,0.22)";
          ctx.fillRect(x, 76, 56, 76);
          ctx.strokeStyle = "#38bdf8";
          ctx.strokeRect(x, 76, 56, 76);
          ctx.fillStyle = "#fff";
          ctx.font = "bold 16px monospace";
          ctx.fillText(chars[i], x + 22, 102);
          ctx.fillStyle = "#34d399";
          ctx.font = "11px monospace";
          ctx.fillText(`×${simData.weights[i]}=${terms[i]}`, x + 5, 134);
        }

      } else if (mode === "diophantine_plot" || mode === "polynomial_plot") {
        const pts = mode === "diophantine_plot"
          ? (simData.points || []).map(p => ({ x: p.x, y: p.y }))
          : (simData.x_values || []).map((xv, i) => ({ x: xv, y: simData.y_values[i] }));
        drawBadge(ctx, simData.label || (mode === "diophantine_plot" ? "Integer Lattice Solutions" : "Polynomial P(x)"), 32, 14);
        if (pts.length > 0) {
          const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
          const minX = Math.min(...xs), maxX = Math.max(...xs, minX + 1);
          const minY = Math.min(...ys), maxY = Math.max(...ys, minY + 1);
          const pad = 48, pw = W - pad * 2, ph = H - 85;
          const toPx = p => ({
            px: pad + ((p.x - minX) / (maxX - minX || 1)) * pw,
            py: H - 30 - ((p.y - minY) / (maxY - minY || 1)) * ph,
          });
          ctx.strokeStyle = "#3b82f6";
          ctx.lineWidth = 2;
          ctx.beginPath();
          pts.forEach((p, i) => {
            const c = toPx(p);
            if (i === 0) ctx.moveTo(c.px, c.py); else ctx.lineTo(c.px, c.py);
          });
          ctx.stroke();

          const showCount = Math.max(1, Math.ceil(progress * pts.length));
          pts.slice(0, showCount).forEach(p => {
            const c = toPx(p);
            ctx.beginPath();
            ctx.arc(c.px, c.py, 5, 0, Math.PI * 2);
            ctx.fillStyle = "#22d3ee";
            ctx.fill();
            ctx.fillStyle = "#cbd5e1";
            ctx.font = "10px monospace";
            ctx.fillText(`(${p.x},${p.y})`, c.px + 6, c.py - 6);
          });
        } else {
          ctx.fillStyle = "#fb7185";
          ctx.font = "15px sans-serif";
          ctx.fillText("No integer lattice points satisfy this equation.", 34, 110);
        }
      }
    }

    function loop(ts) {
      if (!running || paused) return;
      const interval = Math.max(18, 90 / speed);
      if (ts - lastTick >= interval) {
        lastTick = ts;
        if (frame < totalFrames) {
          frame++;
          drawFrame(frame);
        } else {
          running = false;
          return;
        }
      }
      rafId = requestAnimationFrame(loop);
    }

    function start() {
      if (rafId) cancelAnimationFrame(rafId);
      frame = 0;
      running = true;
      paused = false;
      lastTick = 0;
      drawFrame(0);
      rafId = requestAnimationFrame(loop);
    }
    function pause() { paused = true; }
    function resume() { if (!running) { running = true; } paused = false; rafId = requestAnimationFrame(loop); }
    function reset() { if (rafId) cancelAnimationFrame(rafId); running = false; paused = false; frame = totalFrames; drawFrame(totalFrames); }

    // Wire buttons
    controlsHost.innerHTML = `
      <button type="button" class="btn btn-primary btn-sm" data-act="start">▶ Start</button>
      <button type="button" class="btn btn-secondary btn-sm" data-act="pause">⏸ Pause</button>
      <button type="button" class="btn btn-secondary btn-sm" data-act="resume">⏯ Resume</button>
      <button type="button" class="btn btn-secondary btn-sm" data-act="reset">↺ Reset</button>
      <label style="font-size:0.78rem; color:var(--text-muted); margin-left:auto; display:flex; align-items:center; gap:6px;">
        Speed:
        <select data-act="speed" style="background:var(--bg-input); color:#fff; border:1px solid rgba(148,163,184,0.3); border-radius:6px; padding:3px 6px;">
          <option value="0.5">0.5x</option>
          <option value="1" selected>1x</option>
          <option value="2">2x</option>
          <option value="4">4x</option>
        </select>
      </label>
    `;
    controlsHost.querySelector('[data-act="start"]').addEventListener("click", start);
    controlsHost.querySelector('[data-act="pause"]').addEventListener("click", pause);
    controlsHost.querySelector('[data-act="resume"]').addEventListener("click", resume);
    controlsHost.querySelector('[data-act="reset"]').addEventListener("click", reset);
    controlsHost.querySelector('[data-act="speed"]').addEventListener("change", (e) => { speed = Number(e.target.value) || 1; });

    // Start animation immediately on render
    start();
    return { start, pause, resume, reset };
  }

  return {
    mount(canvas, controlsHost, simData) {
      if (activeControllers.has(canvas.id)) {
        activeControllers.get(canvas.id).pause();
      }
      const ctrl = createSimulationController(canvas, controlsHost, simData);
      activeControllers.set(canvas.id, ctrl);
      return ctrl;
    }
  };
})();
