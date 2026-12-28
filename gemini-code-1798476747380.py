html_content = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Temporal Shutter — Time Complementarity</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      background: #0b0e14;
      color: #e6edf3;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      width: 100%;
      min-height: 100%;
      overflow-x: hidden;
      overflow-y: auto;
    }
    .widget-wrap {
      max-width: 860px;
      height: 640px;
      margin: 0 auto;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      background: #0b0e14;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      border-bottom: 1px solid #222;
      padding-bottom: 8px;
      flex-wrap: wrap;
      gap: 8px;
    }
    .title {
      font-size: 1.05rem;
      font-weight: 600;
      letter-spacing: 0.02em;
      color: #ffa400;
    }
    .subtitle {
      font-size: 0.78rem;
      color: #9da7b3;
    }
    .canvas-frame {
      position: relative;
      flex: 1;
      width: 100%;
      border: 1px solid #222;
      border-radius: 8px;
      overflow: hidden;
      background: #07090d;
    }
    canvas {
      display: block;
      width: 100%;
      height: 100%;
    }
    .controls {
      display: flex;
      flex-direction: column;
      gap: 10px;
      background: #111620;
      border: 1px solid #222;
      border-radius: 8px;
      padding: 12px 16px;
    }
    .slider-row {
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .end-label {
      font-size: 0.78rem;
      font-weight: 600;
      white-space: nowrap;
      user-select: none;
    }
    .label-cut { color: #01ffff; }
    .label-flow { color: #04ff00; }
    .slider-wrap {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .phase-badge {
      text-align: center;
      font-size: 0.76rem;
      font-weight: 600;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      transition: color 0.15s ease;
    }
    input[type="range"] {
      -webkit-appearance: none;
      appearance: none;
      width: 100%;
      height: 6px;
      border-radius: 3px;
      background: linear-gradient(90deg, #01ffff 0%, #fcff01 50%, #04ff00 100%);
      outline: none;
      cursor: pointer;
    }
    input[type="range"]::-webkit-slider-thumb {
      -webkit-appearance: none;
      appearance: none;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #fcff01;
      border: 2px solid #0b0e14;
      box-shadow: 0 0 8px rgba(252, 255, 1, 0.7);
      cursor: pointer;
    }
    input[type="range"]::-moz-range-thumb {
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #fcff01;
      border: 2px solid #0b0e14;
      box-shadow: 0 0 8px rgba(252, 255, 1, 0.7);
      cursor: pointer;
    }
    .telemetry-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      font-size: 0.78rem;
      color: #b1bac4;
      border-top: 1px solid #1e2430;
      padding-top: 8px;
    }
    .telemetry-stats {
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
    }
    .stat strong { color: #e6edf3; font-weight: 600; }
    .toggles {
      display: flex;
      gap: 10px;
    }
    button.toggle-btn {
      background: #18202c;
      color: #c9d1d9;
      border: 1px solid #303a4b;
      border-radius: 5px;
      padding: 4px 10px;
      font-size: 0.75rem;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    button.toggle-btn:hover {
      border-color: #ffa400;
      color: #fff;
    }
    button.toggle-btn.active {
      background: rgba(252, 255, 1, 0.14);
      border-color: #fcff01;
      color: #fcff01;
    }
  </style>
</head>
<body>
  <div class="widget-wrap">
    <div class="header">
      <div class="title">The Temporal Shutter &mdash; Bohr&rsquo;s Complementarity</div>
      <div class="subtitle">Discrete Frame Cuts (D) &rarr; Persistence Seam &rarr; Continuous Flow (A)</div>
    </div>

    <div class="canvas-frame" id="canvasFrame">
      <canvas id="timeCanvas"></canvas>
    </div>

    <div class="controls">
      <div class="slider-row">
        <span class="end-label label-cut">2 FPS (Cut)</span>
        <div class="slider-wrap">
          <div class="phase-badge" id="phaseBadge" style="color: #01ffff;">Staccato Cuts &mdash; Discrete Instants</div>
          <input type="range" id="shutterSlider" min="0" max="100" value="18" />
        </div>
        <span class="end-label label-flow">60 FPS (Flow)</span>
      </div>

      <div class="telemetry-row">
        <div class="telemetry-stats">
          <span class="stat">Cadence: <strong id="statFps">~12 FPS</strong></span>
          <span class="stat">Exposure: <strong id="statState" style="color:#01ffff;">Discrete Cuts</strong></span>
          <span class="stat">Persistence: <strong id="statPersist">Short (Crisp Edge)</strong></span>
        </div>
        <div class="toggles">
          <button class="toggle-btn" id="btnGhosts" type="button">Show Sample Marks</button>
          <button class="toggle-btn" id="btnPause" type="button">Pause</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    (function () {
      const canvas = document.getElementById("timeCanvas");
      const ctx = canvas.getContext("2d");
      const frame = document.getElementById("canvasFrame");
      const slider = document.getElementById("shutterSlider");
      const phaseBadge = document.getElementById("phaseBadge");
      const statFps = document.getElementById("statFps");
      const statState = document.getElementById("statState");
      const statPersist = document.getElementById("statPersist");
      const btnGhosts = document.getElementById("btnGhosts");
      const btnPause = document.getElementById("btnPause");

      let width = 828;
      let height = 430;
      let dpr = 1;
      let shutter = 18; // 0 -> 100
      let showMarks = false;
      let paused = false;

      let simTime = 0;
      let lastTimestamp = performance.now();
      let accumulator = 0;
      let sampledTime = 0;
      let trail = [];

      function getFps(val) {
        // Maps 0..100 logarithmically from 2 fps to 60 fps
        return Math.round(2 * Math.pow(30, val / 100));
      }

      function orbitPos(t) {
        const cx = width * 0.5;
        const cy = height * 0.48;
        const rx = Math.min(width * 0.34, 240);
        const ry = Math.min(height * 0.28, 120);
        const x = cx + Math.cos(t * 1.45) * rx;
        const y = cy + Math.sin(t * 2.9) * ry; // Lissajous figure-8 yin-yang loop
        return { x, y, cx, cy, rx, ry };
      }

      function drawBackground() {
        ctx.fillStyle = "#07090d";
        ctx.fillRect(0, 0, width, height);

        const cx = width * 0.5;
        const cy = height * 0.48;
        const rx = Math.min(width * 0.34, 240);
        const ry = Math.min(height * 0.28, 120);

        // Subtle reference path
        ctx.save();
        ctx.strokeStyle = "rgba(157, 167, 179, 0.14)";
        ctx.lineWidth = 1.5;
        ctx.setLineDash([4, 6]);
        ctx.beginPath();
        for (let i = 0; i <= 180; i++) {
          const a = (i / 180) * Math.PI * 2;
          const px = cx + Math.cos(a) * rx;
          const py = cy + Math.sin(a * 2) * ry;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();
        ctx.restore();

        // Subtle horizontal timeline bar at bottom
        const barY = height - 34;
        ctx.strokeStyle = "rgba(255, 255, 255, 0.1)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(40, barY);
        ctx.lineTo(width - 40, barY);
        ctx.stroke();
      }

      function renderScene(tNow) {
        drawBackground();

        const norm = shutter / 100; // 0 (cut) -> 1 (flow)
        const p = orbitPos(tNow);

        // Opposite phase node (yin-yang partner)
        const p2 = orbitPos(tNow + Math.PI);

        // Draw persistence / motion trail scaled by shutter openness
        if (trail.length > 1) {
          for (let i = 1; i < trail.length; i++) {
            const alpha = (i / trail.length) * (0.18 + norm * 0.62);
            const r = 4 + (i / trail.length) * 10;

            if (showMarks) {
              ctx.beginPath();
              ctx.arc(trail[i].x1, trail[i].y1, 3.5, 0, Math.PI * 2);
              ctx.strokeStyle = `rgba(1, 255, 255, ${Math.min(0.6, alpha + 0.15)})`;
              ctx.lineWidth = 1;
              ctx.stroke();

              ctx.beginPath();
              ctx.arc(trail[i].x2, trail[i].y2, 3.5, 0, Math.PI * 2);
              ctx.strokeStyle = `rgba(4, 255, 0, ${Math.min(0.6, alpha + 0.15)})`;
              ctx.lineWidth = 1;
              ctx.stroke();
            }

            if (norm > 0.25) {
              ctx.beginPath();
              ctx.moveTo(trail[i - 1].x1, trail[i - 1].y1);
              ctx.lineTo(trail[i].x1, trail[i].y1);
              ctx.strokeStyle = `rgba(1, 255, 255, ${alpha * 0.85})`;
              ctx.lineWidth = 2 + norm * 10;
              ctx.lineCap = "round";
              ctx.stroke();

              ctx.beginPath();
              ctx.moveTo(trail[i - 1].x2, trail[i - 1].y2);
              ctx.lineTo(trail[i].x2, trail[i].y2);
              ctx.strokeStyle = `rgba(4, 255, 0, ${alpha * 0.85})`;
              ctx.lineWidth = 2 + norm * 10;
              ctx.lineCap = "round";
              ctx.stroke();
            } else {
              ctx.beginPath();
              ctx.arc(trail[i].x1, trail[i].y1, r * 0.45, 0, Math.PI * 2);
              ctx.fillStyle = `rgba(1, 255, 255, ${alpha * 0.55})`;
              ctx.fill();

              ctx.beginPath();
              ctx.arc(trail[i].x2, trail[i].y2, r * 0.45, 0, Math.PI * 2);
              ctx.fillStyle = `rgba(4, 255, 0, ${alpha * 0.55})`;
              ctx.fill();
            }
          }
        }

        // Glow halos increase as shutter opens toward continuous flow
        const glowBlur = 6 + norm * 22;

        // Node 1 (Cyan — Cut/Discrete pole)
        ctx.save();
        ctx.shadowColor = "#01ffff";
        ctx.shadowBlur = glowBlur;
        ctx.beginPath();
        ctx.arc(p.x, p.y, 13, 0, Math.PI * 2);
        ctx.fillStyle = "#01ffff";
        ctx.fill();
        ctx.restore();

        // Node 2 (Green — Flow/Continuous pole)
        ctx.save();
        ctx.shadowColor = "#04ff00";
        ctx.shadowBlur = glowBlur;
        ctx.beginPath();
        ctx.arc(p2.x, p2.y, 13, 0, Math.PI * 2);
        ctx.fillStyle = "#04ff00";
        ctx.fill();
        ctx.restore();

        // Subtle phase line connecting the complementary poles
        ctx.save();
        ctx.strokeStyle = "rgba(252, 255, 1, 0.25)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.stroke();
        ctx.restore();

        // Center seam marker
        ctx.beginPath();
        ctx.arc(p.cx, p.cy, 4, 0, Math.PI * 2);
        ctx.fillStyle = "#fcff01";
        ctx.fill();

        // Bottom timeline tick readout
        const barY = height - 34;
        const barW = width - 80;
        const progress = ((tNow * 0.45) % 1 + 1) % 1;
        ctx.beginPath();
        ctx.arc(40 + progress * barW, barY, 5, 0, Math.PI * 2);
        ctx.fillStyle = "#ffa400";
        ctx.fill();

        ctx.fillStyle = "rgba(157, 167, 179, 0.7)";
        ctx.font = "11px -apple-system, BlinkMacSystemFont, sans-serif";
        ctx.fillText("Sampled Instant", 40, barY + 18);
        const rightLabel = "Continuous Wave";
        ctx.fillText(rightLabel, width - 40 - ctx.measureText(rightLabel).width, barY + 18);
      }

      function updateTelemetry() {
        const fps = getFps(shutter);
        statFps.textContent = `~${fps} FPS`;

        if (shutter < 35) {
          phaseBadge.textContent = "Staccato Cuts \u2014 Discrete Instants";
          phaseBadge.style.color = "#01ffff";
          statState.textContent = "Discrete Cuts";
          statState.style.color = "#01ffff";
          statPersist.textContent = "Short (Crisp Edge)";
        } else if (shutter <= 65) {
          phaseBadge.textContent = "Persistence Seam \u2014 Apparent Motion";
          phaseBadge.style.color = "#fcff01";
          statState.textContent = "The Seam";
          statState.style.color = "#fcff01";
          statPersist.textContent = "Filmic Blur Active";
        } else {
          phaseBadge.textContent = "Continuous Flow \u2014 Integrated Wave";
          phaseBadge.style.color = "#04ff00";
          statState.textContent = "Continuous Flow";
          statState.style.color = "#04ff00";
          statPersist.textContent = "Long (Smooth Trace)";
        }
      }

      function tick(now) {
        const dt = Math.min((now - lastTimestamp) / 1000, 0.05);
        lastTimestamp = now;

        if (!paused) {
          simTime += dt;
          const fps = getFps(shutter);
          const interval = 1 / fps;
          accumulator += dt;

          if (accumulator >= interval) {
            accumulator %= interval;
            sampledTime = simTime;
            const p1 = orbitPos(sampledTime);
            const p2 = orbitPos(sampledTime + Math.PI);
            trail.push({ x1: p1.x, y1: p1.y, x2: p2.x, y2: p2.y });

            const maxTrail = Math.round(6 + (shutter / 100) * 34);
            while (trail.length > maxTrail) {
              trail.shift();
            }
          }
        }

        renderScene(sampledTime);
        requestAnimationFrame(tick);
      }

      function resize() {
        const rect = frame.getBoundingClientRect();
        width = Math.max(300, Math.floor(rect.width));
        height = Math.max(240, Math.floor(rect.height));
        dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = width * dpr;
        canvas.height = height * dpr;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        trail = [];
        renderScene(sampledTime);
      }

      slider.addEventListener("input", function () {
        shutter = Number(slider.value);
        updateTelemetry();
      });

      btnGhosts.addEventListener("click", function () {
        showMarks = !showMarks;
        btnGhosts.classList.toggle("active", showMarks);
      });

      btnPause.addEventListener("click", function () {
        paused = !paused;
        btnPause.classList.toggle("active", paused);
        btnPause.textContent = paused ? "Resume" : "Pause";
      });

      window.addEventListener("resize", resize);
      updateTelemetry();
      resize();
      requestAnimationFrame(tick);
    })();
  </script>
</body>
</html>
"""

with open("temporal_shutter.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Saved temporal_shutter.html successfully.")