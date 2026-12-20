#pragma once

#include <pgmspace.h>

// ============================================================================
// Embedded Responsive Dark-Mode Web Control Panel (GitHub Dark Palette)
// Live Polar Skyplot Canvas, Manual Jog Pad, Park 90° Zenith Wind-Stow,
// Emergency Stop, Home, Zero/Calibrate AS5600 Encoders, TMC & Slip Telemetry
// ============================================================================

const char WEB_UI_HTML[] PROGMEM = R"rawliteral(<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AzEl Heavy Mount</title>
<style>
:root{
  --bg:#0d1117;--card:#161b22;--card2:#1c2128;--border:#30363d;
  --text:#e6edf3;--muted:#8b949e;--accent:#58a6ff;--ok:#3fb950;
  --warn:#d29922;--danger:#f85149;--btn:#21262d;--btn-h:#30363d;
}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  background:var(--bg);color:var(--text);font-size:14px;line-height:1.4;padding:12px}
.wrap{max-width:1160px;margin:0 auto}
header{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
  gap:10px;padding:10px 14px;background:var(--card);border:1px solid var(--border);
  border-radius:10px;margin-bottom:12px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:16px}
.sub{font-size:12px;color:var(--muted);font-weight:400}
.badges{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.badge{padding:3px 9px;border-radius:999px;font-size:11px;font-weight:600;
  border:1px solid var(--border);background:var(--card2);color:var(--muted)}
.badge.ok{color:var(--ok);border-color:rgba(63,185,80,.45);background:rgba(63,185,80,.1)}
.badge.warn{color:var(--warn);border-color:rgba(210,153,34,.45);background:rgba(210,153,34,.1)}
.badge.err{color:var(--danger);border-color:rgba(248,81,73,.55);background:rgba(248,81,73,.15)}
.badge.info{color:var(--accent);border-color:rgba(88,166,255,.45);background:rgba(88,166,255,.1)}
.grid{display:grid;grid-template-columns:1.15fr 1fr;gap:12px}
@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px}
.card h2{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);
  margin-bottom:10px;display:flex;justify-content:space-between;align-items:center}
.sky-wrap{display:flex;flex-direction:column;align-items:center;gap:8px}
canvas#sky{width:100%;max-width:420px;aspect-ratio:1/1;background:#090d12;
  border:1px solid var(--border);border-radius:50%;cursor:crosshair;touch-action:none}
.legend{display:flex;gap:14px;font-size:12px;color:var(--muted)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:middle}
.kpi-row{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:10px}
.kpi{background:var(--card2);border:1px solid var(--border);border-radius:8px;padding:8px 10px}
.kpi .lbl{font-size:11px;color:var(--muted)}
.kpi .val{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums;color:var(--text)}
.kpi .tiny{font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}
input[type=number]{background:#0d1117;color:var(--text);border:1px solid var(--border);
  border-radius:6px;padding:7px 9px;width:96px;font-size:14px;font-variant-numeric:tabular-nums}
input[type=range]{flex:1;accent-color:var(--accent)}
button{background:var(--btn);color:var(--text);border:1px solid var(--border);border-radius:6px;
  padding:8px 12px;font-size:13px;font-weight:600;cursor:pointer;transition:.12s;user-select:none;
  -webkit-user-select:none;touch-action:manipulation}
button:hover{background:var(--btn-h)}
button:active{transform:scale(.97)}
button.primary{background:#1f6feb;border-color:#388bfd;color:#fff}
button.primary:hover{background:#388bfd}
button.park{background:#1b4332;border-color:#2ea043;color:#7ee787}
button.park:hover{background:#238636;color:#fff}
button.danger{background:#da3633;border-color:#f85149;color:#fff;font-size:14px;letter-spacing:.04em}
button.danger:hover{background:#f85149}
button.warn{background:#5a3e0a;border-color:#d29922;color:#f2cc60}
.jog{display:grid;grid-template-columns:repeat(3,64px);grid-template-rows:repeat(3,52px);
  gap:6px;justify-content:center;margin:6px auto 10px}
.jog button{padding:0;font-size:14px}
.tbl{width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums}
.tbl td{padding:5px 4px;border-bottom:1px solid #21262d}
.tbl td:first-child{color:var(--muted)}
.tbl td:last-child{text-align:right;font-weight:600}
.sw-row{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.toggles{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:var(--muted);margin-top:8px}
.toggles label{display:flex;align-items:center;gap:6px;cursor:pointer}
.toast{position:fixed;bottom:14px;right:14px;background:var(--card2);border:1px solid var(--border);
  padding:8px 12px;border-radius:8px;font-size:12px;opacity:0;pointer-events:none;transition:.2s}
.toast.show{opacity:1}
footer{text-align:center;color:var(--muted);font-size:11px;margin-top:12px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="brand">AzEl Heavy Mount <span class="badge info" id="bDriver">TMC2209</span></div>
      <div class="sub">66.0:1 Dual-Stage Belt Drive &bull; 586.67 &mu;steps/deg &bull; TCP 4533 (rotctld/EasyComm/GS-232B) &bull; TCP 4030 (LX200)</div>
    </div>
    <div class="badges">
      <span class="badge" id="bConn">OFFLINE</span>
      <span class="badge" id="bState">IDLE</span>
      <span class="badge" id="bSlip">SLIP OK</span>
    </div>
  </header>

  <div class="grid">
    <!-- Left: Polar Skyplot -->
    <div class="card sky-wrap">
      <h2 style="width:100%"><span>Polar Skyplot (Click to Slew)</span><span id="skyHint">Az -185..+185&deg; &bull; El -2..+92&deg;</span></h2>
      <canvas id="sky" width="420" height="420"></canvas>
      <div class="legend">
        <span><span class="dot" style="background:#3fb950"></span>Actual (AS5600)</span>
        <span><span class="dot" style="background:#58a6ff"></span>Target</span>
        <span><span class="dot" style="background:#f85149"></span>Slip / E-Stop</span>
      </div>
    </div>

    <!-- Right: Readouts & Controls -->
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="card">
        <h2><span>Position &amp; Tracking</span><span id="lblHome"></span></h2>
        <div class="kpi-row">
          <div class="kpi">
            <div class="lbl">AZIMUTH (Actual)</div>
            <div class="val" id="vAz">0.00&deg;</div>
            <div class="tiny">Tgt: <span id="vTgtAz">0.00</span>&deg; &bull; Cmd: <span id="vCmdAz">0.00</span>&deg;</div>
          </div>
          <div class="kpi">
            <div class="lbl">ELEVATION (Actual)</div>
            <div class="val" id="vEl">0.00&deg;</div>
            <div class="tiny">Tgt: <span id="vTgtEl">0.00</span>&deg; &bull; Cmd: <span id="vCmdEl">0.00</span>&deg;</div>
          </div>
        </div>

        <div class="row">
          <input type="number" id="inAz" step="0.1" min="-185" max="185" value="0.0" aria-label="Target Azimuth">
          <input type="number" id="inEl" step="0.1" min="-2" max="92" value="45.0" aria-label="Target Elevation">
          <button class="primary" onclick="sendGoto()">Go To</button>
          <button class="park" onclick="post('/api/park','Parking to Zenith 90°')">Park 90&deg;</button>
        </div>

        <div class="row" style="margin-bottom:4px">
          <span style="font-size:12px;color:var(--muted);min-width:96px">Speed: <b id="lblSpd">12.0</b> &deg;/s</span>
          <input type="range" id="inSpd" min="0.5" max="12.0" step="0.5" value="12.0"
                 oninput="$('lblSpd').textContent=Number(this.value).toFixed(1)"
                 onchange="post('/api/config?speed='+this.value,'Speed updated')">
        </div>

        <div class="jog">
          <div></div>
          <button onpointerdown="jog('el',1)" onpointerup="jog('el',0)" onpointerleave="jog('el',0)" onpointercancel="jog('el',0)">&#9650; +El</button>
          <div></div>
          <button onpointerdown="jog('az',-1)" onpointerup="jog('az',0)" onpointerleave="jog('az',0)" onpointercancel="jog('az',0)">&#9664; -Az</button>
          <button class="warn" onclick="post('/api/stop','Stop')">STOP</button>
          <button onpointerdown="jog('az',1)" onpointerup="jog('az',0)" onpointerleave="jog('az',0)" onpointercancel="jog('az',0)">+Az &#9654;</button>
          <div></div>
          <button onpointerdown="jog('el',-1)" onpointerup="jog('el',0)" onpointerleave="jog('el',0)" onpointercancel="jog('el',0)">&#9660; -El</button>
          <div></div>
        </div>

        <div class="row" style="justify-content:space-between;margin-bottom:0">
          <button class="danger" style="flex:1" onclick="post('/api/stop?hard=1','EMERGENCY STOP')">&#9888; EMERGENCY STOP</button>
          <button onclick="post('/api/reset','Faults cleared')">Reset</button>
          <button onclick="post('/api/home?axis=both','Homing axes...')">Home</button>
        </div>
      </div>

      <div class="card">
        <h2><span>Encoders, Current &amp; Interlocks</span><span id="vIp"></span></h2>
        <table class="tbl">
          <tr><td>AS5600 Azimuth (Wire)</td><td id="vEncAz">--</td></tr>
          <tr><td>AS5600 Elevation (Wire1)</td><td id="vEncEl">--</td></tr>
          <tr><td>Slip Error (Az / El)</td><td id="vSlipErr">0.00&deg; / 0.00&deg;</td></tr>
          <tr><td>Driver Current (Az / El)</td><td id="vCur">--</td></tr>
          <tr><td>Clients (rotctld / LX200)</td><td id="vCli">0 / 0</td></tr>
        </table>
        <div class="sw-row">
          <span class="badge" id="swHome">AZ_HOME</span>
          <span class="badge" id="swMin">EL_MIN</span>
          <span class="badge" id="swMax">EL_MAX</span>
          <span class="badge" id="swEstop">E-STOP</span>
        </div>
        <div class="row" style="margin-top:10px;margin-bottom:4px">
          <button onclick="zeroEnc('az')">Zero Az</button>
          <button onclick="zeroEnc('el')">Zero El</button>
          <button onclick="zeroEnc('both')">Zero Both</button>
        </div>
        <div class="toggles">
          <label><input type="checkbox" id="chkBl" onchange="post('/api/config?backlash='+(this.checked?1:0),'Backlash updated')"> Backlash Comp</label>
          <label><input type="checkbox" id="chkSync" onchange="post('/api/config?autoSync='+(this.checked?1:0),'Auto-sync updated')"> Auto-Sync Slip (Idle)</label>
        </div>
      </div>
    </div>
  </div>
  <footer id="foot">AzEl Heavy Mount Controller</footer>
</div>
<div class="toast" id="toast"></div>

<script>
const $ = id => document.getElementById(id);
const cv = $('sky'), ctx = cv.getContext('2d');
let st = {az:0,el:0,tgtAz:0,tgtEl:0,slipAlarm:false,estop:false};
let jogActive = {az:false, el:false};

function toast(msg){
  const t=$('toast'); t.textContent=msg; t.classList.add('show');
  clearTimeout(window._tt); window._tt=setTimeout(()=>t.classList.remove('show'),1800);
}

async function post(url, msg){
  try{
    const r = await fetch(url, {method:'POST'});
    const j = await r.json().catch(()=>({ok:r.ok}));
    if(msg) toast(j.ok===false ? ('Blocked: '+msg) : msg);
  }catch(e){ toast('Network error'); }
}

function sendGoto(){
  const az = parseFloat($('inAz').value)||0;
  const el = parseFloat($('inEl').value)||0;
  const sp = parseFloat($('inSpd').value)||12;
  post(`/api/goto?az=${encodeURIComponent(az)}&el=${encodeURIComponent(el)}&speed=${sp}`,
       `Slew → Az ${az.toFixed(1)}° El ${el.toFixed(1)}°`);
}

function jog(axis, dir){
  if(dir===0 && !jogActive[axis]) return;
  jogActive[axis] = (dir!==0);
  const sp = parseFloat($('inSpd').value)||12;
  post(`/api/jog?axis=${axis}&dir=${dir}&speed=${sp}`);
}

function zeroEnc(axis){
  if(!confirm(`Zero ${axis.toUpperCase()} encoder at current physical position?`)) return;
  post(`/api/zero?axis=${axis}`, `Zeroed ${axis.toUpperCase()} encoder`);
}

function setBadge(el, txt, cls){
  el.textContent = txt;
  el.className = 'badge' + (cls ? ' '+cls : '');
}

function drawSky(){
  const w=cv.width, h=cv.height, cx=w/2, cy=h/2, R=w*0.43;
  ctx.clearRect(0,0,w,h);

  // Background grid rings: 0°, 30°, 60°
  ctx.strokeStyle='#21262d'; ctx.lineWidth=1;
  [0,30,60].forEach(el=>{
    const r = R * (1 - el/90);
    ctx.beginPath(); ctx.arc(cx,cy,r,0,Math.PI*2); ctx.stroke();
    ctx.fillStyle='#6e7681'; ctx.font='11px sans-serif';
    ctx.fillText(el+'°', cx+4, cy-r+12);
  });

  // Crosshairs
  ctx.beginPath();
  ctx.moveTo(cx,cy-R); ctx.lineTo(cx,cy+R);
  ctx.moveTo(cx-R,cy); ctx.lineTo(cx+R,cy);
  ctx.stroke();

  // Outer horizon ring
  ctx.strokeStyle='#30363d'; ctx.lineWidth=2;
  ctx.beginPath(); ctx.arc(cx,cy,R,0,Math.PI*2); ctx.stroke();

  // Compass labels (N=0° top, E=90° right, S=180° bottom, W=270°/-90° left)
  ctx.fillStyle='#8b949e'; ctx.font='bold 13px sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
  ctx.fillText('N 0°', cx, cy-R-14);
  ctx.fillText('S ±180°', cx, cy+R+15);
  ctx.fillText('E 90°', cx+R+22, cy);
  ctx.fillText('W -90°', cx-R-24, cy);
  ctx.textAlign='left';

  const toXY = (az, el) => {
    const clampedEl = Math.max(0, Math.min(90, el));
    const r = R * (1 - clampedEl/90);
    const rad = (az - 90) * Math.PI / 180;
    return [cx + r*Math.cos(rad), cy + r*Math.sin(rad)];
  };

  // Line between actual and target
  const [tx,ty] = toXY(st.tgtAz, st.tgtEl);
  const [ax,ay] = toXY(st.az, st.el);
  ctx.strokeStyle='rgba(88,166,255,.35)'; ctx.setLineDash([4,4]); ctx.lineWidth=1.5;
  ctx.beginPath(); ctx.moveTo(ax,ay); ctx.lineTo(tx,ty); ctx.stroke(); ctx.setLineDash([]);

  // Target reticle
  ctx.strokeStyle='#58a6ff'; ctx.lineWidth=2;
  ctx.beginPath(); ctx.arc(tx,ty,9,0,Math.PI*2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(tx-13,ty); ctx.lineTo(tx+13,ty); ctx.moveTo(tx,ty-13); ctx.lineTo(tx,ty+13); ctx.stroke();

  // Actual marker
  const col = (st.estop || st.slipAlarm) ? '#f85149' : '#3fb950';
  ctx.fillStyle=col;
  ctx.beginPath(); ctx.arc(ax,ay,7,0,Math.PI*2); ctx.fill();
  ctx.strokeStyle='#0d1117'; ctx.lineWidth=2; ctx.stroke();
}

cv.addEventListener('click', e=>{
  const rect = cv.getBoundingClientRect();
  const scale = cv.width / rect.width;
  const x = (e.clientX - rect.left)*scale - cv.width/2;
  const y = (e.clientY - rect.top)*scale - cv.height/2;
  const R = cv.width*0.43;
  const d = Math.hypot(x,y);
  if(d > R*1.04) return;
  let el = Math.max(0, Math.min(90, 90*(1 - d/R)));
  let az = Math.atan2(y,x)*180/Math.PI + 90;
  if(az > 180) az -= 360;
  $('inAz').value = az.toFixed(1);
  $('inEl').value = el.toFixed(1);
  sendGoto();
});

async function poll(){
  try{
    const r = await fetch('/api/status', {cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    st = await r.json();
    setBadge($('bConn'), 'ONLINE', 'ok');
    setBadge($('bDriver'), st.driver, 'info');
    setBadge($('bState'), st.state, st.estop?'err':(st.moving?'info':(st.parked?'ok':'')));
    setBadge($('bSlip'), st.slipAlarm?'SLIP ALARM':'SLIP OK', st.slipAlarm?'err':'ok');

    $('vAz').textContent = st.az.toFixed(2)+'°';
    $('vEl').textContent = st.el.toFixed(2)+'°';
    $('vTgtAz').textContent = st.tgtAz.toFixed(2);
    $('vTgtEl').textContent = st.tgtEl.toFixed(2);
    $('vCmdAz').textContent = st.cmdAz.toFixed(2);
    $('vCmdEl').textContent = st.cmdEl.toFixed(2);
    $('lblHome').textContent = st.homing && st.homing!=='IDLE' ? ('Homing: '+st.homing) : '';

    $('vEncAz').textContent = `${st.encAz.toFixed(2)}° [${st.encAzStatus}] AGC:${st.encAzAgc}`;
    $('vEncEl').textContent = `${st.encEl.toFixed(2)}° [${st.encElStatus}] AGC:${st.encElAgc}`;
    $('vSlipErr').textContent = `${st.slipAz.toFixed(2)}° / ${st.slipEl.toFixed(2)}° (th ${st.slipTh.toFixed(2)}°)`;
    $('vCur').textContent = st.external ? 'External Driver (DIP)' : `${st.curAzMa} mA / ${st.curElMa} mA${(!st.tmcAzOk||!st.tmcElOk)?' [UART!]':''}`;
    $('vCli').textContent = `${st.rotClients} / ${st.lxClients}`;
    $('vIp').textContent = `${st.ip} (${st.rssi} dBm)`;

    setBadge($('swHome'),  'AZ_HOME', st.swHome?'warn':'ok');
    setBadge($('swMin'),   'EL_MIN',  st.swElMin?'warn':'ok');
    setBadge($('swMax'),   'EL_MAX',  st.swElMax?'warn':'ok');
    setBadge($('swEstop'), 'E-STOP',  st.swEstop||st.estop?'err':'ok');

    if(document.activeElement!==$('chkBl'))   $('chkBl').checked = !!st.backlash;
    if(document.activeElement!==$('chkSync')) $('chkSync').checked = !!st.autoSync;
    $('foot').textContent = `${st.fw} • ${st.board} • Uptime ${st.uptime}s`;
    drawSky();
  }catch(e){
    setBadge($('bConn'), 'OFFLINE', 'err');
  }
}

drawSky();
poll();
setInterval(poll, 250);
</script>
</body>
</html>
)rawliteral";
