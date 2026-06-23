import os
import base64
import html
import json
import random
import time

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from hand_gesture import (
    CAMERA_OPTIONS,
    HAND_OPTIONS,
    MEDIAPIPE_CAMERA_UTILS_URL,
    MEDIAPIPE_HANDS_ASSET_BASE,
    MEDIAPIPE_HANDS_URL,
)


st.set_page_config(
    page_title="Gesture Car Racing Game",
    page_icon="car",
    layout="wide",
)

DATA_DIR = "data"
SCORE_FILE = os.path.join(DATA_DIR, "scores.csv")
SCORE_COLUMNS = ["player_name", "score", "date_time"]
ASSET_DIR = "assets"

os.makedirs(DATA_DIR, exist_ok=True)


def empty_scores_dataframe():
    return pd.DataFrame(columns=SCORE_COLUMNS)


def get_scores_dataframe():
    if not os.path.exists(SCORE_FILE) or os.path.getsize(SCORE_FILE) == 0:
        df = empty_scores_dataframe()
        df.to_csv(SCORE_FILE, index=False)
        return df

    try:
        df = pd.read_csv(SCORE_FILE)
    except pd.errors.EmptyDataError:
        df = empty_scores_dataframe()
        df.to_csv(SCORE_FILE, index=False)
        return df

    for column in SCORE_COLUMNS:
        if column not in df.columns:
            df[column] = pd.Series(dtype="object")

    return df[SCORE_COLUMNS]


def save_score(player_name, score):
    df = get_scores_dataframe()
    new_row = {
        "player_name": player_name,
        "score": score,
        "date_time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(SCORE_FILE, index=False)


def load_scores():
    df = get_scores_dataframe()
    if df.empty:
        return df
    return df.sort_values(by="score", ascending=False).head(10)


@st.cache_data(show_spinner=False)
def asset_data_uri(filename, max_width=900):
    path = os.path.join(ASSET_DIR, filename)
    with open(path, "rb") as image_file:
        image_bytes = image_file.read()

    mime_type = "image/png"
    try:
        from io import BytesIO

        from PIL import Image

        with Image.open(BytesIO(image_bytes)) as image:
            image.thumbnail((max_width, max_width * 2), Image.Resampling.LANCZOS)

            buffer = BytesIO()
            if image.mode in ("RGBA", "LA"):
                image.save(buffer, format="PNG", optimize=True)
                mime_type = "image/png"
            else:
                image.convert("RGB").save(buffer, format="JPEG", quality=84, optimize=True)
                mime_type = "image/jpeg"

            image_bytes = buffer.getvalue()
    except Exception:
        pass

    encoded = base64.b64encode(image_bytes).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def render_home_page(player_name):
    assets = {
        "background": asset_data_uri("background.png", max_width=1500),
        "start": asset_data_uri("start.png", max_width=900),
        "road": asset_data_uri("road.png", max_width=900),
        "player": asset_data_uri("car game .png", max_width=520),
        "enemy": asset_data_uri("enemy_car.png", max_width=520),
    }

    home_html = """
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: #080b10;
    color: #ffffff;
    font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }

  .home {
    position: relative;
    min-height: 820px;
    overflow: hidden;
    border-radius: 8px;
    background:
      linear-gradient(180deg, rgba(8, 11, 16, 0.46), #080b10 82%),
      center / cover no-repeat url("__BACKGROUND__");
  }

  .home::before {
    content: "";
    position: absolute;
    inset: 0;
    background:
      radial-gradient(circle at 50% 16%, rgba(183, 92, 255, 0.24), transparent 30%),
      linear-gradient(90deg, rgba(0, 0, 0, 0.68), transparent 30%, transparent 70%, rgba(0, 0, 0, 0.68));
    pointer-events: none;
  }

  .hero {
    position: relative;
    z-index: 1;
    max-width: 940px;
    margin: 0 auto;
    padding: 92px 22px 0;
    text-align: center;
    box-sizing: border-box;
  }

  .eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 18px;
    padding: 8px 12px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    background: rgba(12, 17, 27, 0.72);
    color: #dbe5f8;
    font-size: 13px;
    font-weight: 800;
  }

  .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #40f28a;
    box-shadow: 0 0 14px rgba(64, 242, 138, 0.85);
  }

  h1 {
    margin: 0;
    font-size: clamp(54px, 11vw, 104px);
    line-height: 0.92;
    letter-spacing: 0;
    font-weight: 950;
    background: linear-gradient(90deg, #63a7ff 0%, #c16cff 48%, #ff8be9 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    text-shadow: 0 22px 70px rgba(154, 98, 255, 0.28);
  }

  .subtitle {
    max-width: 700px;
    margin: 18px auto 0;
    color: #d4d9e7;
    font-size: clamp(17px, 2.2vw, 22px);
    line-height: 1.55;
    font-weight: 650;
  }

  .showcase {
    position: relative;
    width: min(86vw, 760px);
    height: 360px;
    margin: 54px auto 0;
    border-radius: 8px 8px 0 0;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background:
      linear-gradient(180deg, rgba(12, 17, 27, 0.2), rgba(12, 17, 27, 0.92)),
      center 42% / cover no-repeat url("__START__");
    box-shadow: 0 34px 90px rgba(0, 0, 0, 0.5);
  }

  .showcase::after {
    content: "";
    position: absolute;
    inset: 0;
    background:
      linear-gradient(180deg, transparent 40%, rgba(8, 11, 16, 0.88)),
      linear-gradient(90deg, rgba(8, 11, 16, 0.78), transparent 35%, transparent 65%, rgba(8, 11, 16, 0.78));
  }

  .preview-road {
    position: absolute;
    left: 50%;
    bottom: -170px;
    width: 240px;
    height: 520px;
    transform: translateX(-50%) perspective(520px) rotateX(58deg);
    transform-origin: bottom;
    border-radius: 8px;
    background: center / cover no-repeat url("__ROAD__");
    box-shadow: 0 24px 70px rgba(0, 0, 0, 0.55);
  }

  .car {
    position: absolute;
    z-index: 3;
    width: 88px;
    height: 132px;
    bottom: 38px;
    background-position: center;
    background-size: cover;
    filter: drop-shadow(0 18px 28px rgba(0, 0, 0, 0.55));
  }

  .car.player {
    left: calc(50% - 96px);
    background-image: url("__PLAYER_CAR__");
    transform: rotate(180deg);
  }

  .car.enemy {
    right: calc(50% - 112px);
    bottom: 108px;
    background-image: url("__ENEMY_CAR__");
  }

  .floating-label {
    position: absolute;
    z-index: 4;
    left: 26px;
    top: 26px;
    padding: 10px 12px;
    border-radius: 8px;
    background: rgba(7, 10, 16, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #e8eefc;
    font-weight: 850;
  }

  .floating-score {
    position: absolute;
    z-index: 4;
    right: 26px;
    top: 26px;
    padding: 10px 12px;
    border-radius: 999px;
    background: rgba(7, 10, 16, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #e8eefc;
    font-weight: 850;
  }

  @media (max-width: 720px) {
    .home {
      min-height: 760px;
    }

    .hero {
      padding-top: 64px;
    }

    .showcase {
      width: 94vw;
      height: 330px;
      margin-top: 42px;
    }

  }
</style>

<section class="home">
  <div class="hero">
    <div class="eyebrow"><span class="dot"></span> AI Hand Gesture Racing</div>
    <h1>Turbo<br>Racer</h1>
    <p class="subtitle">Control the car with your hand, dodge enemy cars, and chase your highest crash score in a fast arcade racing experience.</p>
    <div class="showcase">
      <div class="floating-label">Ready, __PLAYER__</div>
      <div class="floating-score">Best 50</div>
      <div class="preview-road"></div>
      <div class="car player"></div>
      <div class="car enemy"></div>
    </div>
  </div>
</section>
"""

    replacements = {
        "__BACKGROUND__": assets["background"],
        "__START__": assets["start"],
        "__ROAD__": assets["road"],
        "__PLAYER_CAR__": assets["player"],
        "__ENEMY_CAR__": assets["enemy"],
        "__PLAYER__": json.dumps(player_name)[1:-1],
    }

    for token, value in replacements.items():
        home_html = home_html.replace(token, value)

    components.html(home_html, height=860, scrolling=False)


def render_login_panel():
    st.markdown(
        """
        <div class="login-shell">
          <div class="login-copy">
            <div class="login-kicker">Player Login</div>
            <h2>Enter The Garage</h2>
            <p>Choose your racer name before starting. Your crash scores and best runs will show with this name on the leaderboard.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("player_login_form"):
        default_name = "" if st.session_state.player_name == "Player" else st.session_state.player_name
        player_name = st.text_input(
            "Racer name",
            value=default_name,
            placeholder="Enter your player name",
            max_chars=24,
        )
        gamer_id = st.text_input(
            "Gamer ID",
            value=st.session_state.get("gamer_id", ""),
            placeholder="Optional, example: SPEED99",
            max_chars=18,
        )
        remember_login = st.checkbox("Remember me on this device", value=True)
        submitted = st.form_submit_button("Login & Start Game")

    if submitted:
        cleaned_name = player_name.strip()
        if not cleaned_name:
            st.error("Please enter your racer name to continue.")
            return

        st.session_state.player_name = cleaned_name
        st.session_state.gamer_id = gamer_id.strip()
        st.session_state.remember_login = remember_login
        st.session_state.logged_in = True
        st.query_params["page"] = "Play Game"
        st.rerun()

    st.markdown(
        """
        <div class="login-benefits">
          <div><strong>Guest safe</strong><span>No password needed for this local game.</span></div>
          <div><strong>Leaderboard ready</strong><span>Your name appears with crash scores.</span></div>
          <div><strong>Instant play</strong><span>Login opens the racing screen directly.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_arcade_game(player_name):
    assets = {
        "road": asset_data_uri("road.png", max_width=760),
        "player": asset_data_uri("car game .png", max_width=460),
        "enemy": asset_data_uri("enemy_car.png", max_width=460),
        "start": asset_data_uri("start.png", max_width=760),
        "crash": asset_data_uri("crash.png", max_width=760),
    }

    hand_options = json.dumps(HAND_OPTIONS)

    game_html = """
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: #080b10;
    font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }

  .game-shell {
    width: min(100%, 460px);
    margin: 0 auto;
    padding: 14px;
    box-sizing: border-box;
    color: white;
  }

  .game-frame {
    position: relative;
    width: 100%;
    aspect-ratio: 9 / 13;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 8px;
    background: #10141c;
    box-shadow: 0 18px 50px rgba(0, 0, 0, 0.45);
    touch-action: none;
  }

  canvas {
    width: 100%;
    height: 100%;
    display: block;
    background: #121820;
  }

  .hud {
    position: absolute;
    left: 14px;
    right: 14px;
    top: 12px;
    z-index: 5;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-weight: 800;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.75);
    pointer-events: none;
  }

  .pill {
    padding: 8px 12px;
    border-radius: 999px;
    background: rgba(7, 10, 16, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(8px);
  }

  .overlay {
    position: absolute;
    inset: 0;
    z-index: 10;
    display: grid;
    place-items: center;
    padding: 22px;
    box-sizing: border-box;
    text-align: center;
    background-image:
      linear-gradient(180deg, rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.68)),
      url("__START__");
    background-size: auto, contain;
    background-position: center, center;
    background-repeat: no-repeat, no-repeat;
    background-color: #070b12;
  }

  .overlay-panel {
    width: min(92%, 340px);
    padding: 18px;
    border-radius: 8px;
    background: rgba(5, 8, 14, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.18);
    box-shadow: 0 20px 42px rgba(0, 0, 0, 0.5);
  }

  .overlay h2 {
    margin: 0 0 8px;
    font-size: clamp(28px, 7vw, 42px);
    line-height: 1;
    letter-spacing: 0;
  }

  .overlay p {
    margin: 0 0 16px;
    color: #d8e1f0;
    font-weight: 650;
  }

  .primary-btn,
  .control-btn {
    border: 0;
    color: #081018;
    font-weight: 900;
    cursor: pointer;
    user-select: none;
  }

  .primary-btn {
    min-width: 160px;
    padding: 13px 18px;
    border-radius: 8px;
    background: #ffcf33;
    box-shadow: 0 8px 0 #b77b00, 0 16px 24px rgba(0, 0, 0, 0.36);
  }

  .primary-btn:active {
    transform: translateY(4px);
    box-shadow: 0 4px 0 #b77b00, 0 10px 18px rgba(0, 0, 0, 0.36);
  }

  .controls {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-top: 12px;
  }

  .gesture-panel {
    display: grid;
    grid-template-columns: 96px 1fr;
    gap: 10px;
    align-items: center;
    margin-top: 10px;
    padding: 10px;
    border-radius: 8px;
    background: #121722;
    border: 1px solid rgba(255, 255, 255, 0.14);
  }

  .gesture-preview {
    position: relative;
    width: 96px;
    height: 72px;
    overflow: hidden;
    border-radius: 8px;
    background: #05070b;
  }

  .gesture-preview video,
  .gesture-preview canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .gesture-preview video,
  .gesture-preview canvas {
    transform: scaleX(-1);
  }

  .gesture-preview canvas {
    pointer-events: none;
  }

  .gesture-meta {
    min-width: 0;
  }

  .gesture-status {
    min-height: 22px;
    margin-bottom: 8px;
    color: #dbe6f6;
    font-size: 14px;
    font-weight: 750;
  }

  .gesture-hint {
    color: #9facbf;
    font-size: 12px;
    font-weight: 700;
    line-height: 1.35;
  }

  .control-btn {
    height: 48px;
    border-radius: 8px;
    background: #e8edf4;
    box-shadow: inset 0 -4px 0 rgba(0, 0, 0, 0.18);
    font-size: 18px;
  }

  .control-btn:active {
    transform: translateY(2px);
  }

  .nitro-btn {
    background: #4de3ff;
  }
</style>

<div class="game-shell">
  <div class="game-frame" id="gameFrame">
    <canvas id="gameCanvas" width="450" height="700"></canvas>
    <div class="hud">
      <div class="pill">Score: <span id="score">0</span></div>
      <div class="pill">Best: <span id="best">0</span></div>
      <div class="pill">Nitro: <span id="nitro">100</span>%</div>
    </div>
    <div class="overlay" id="overlay">
      <div class="overlay-panel">
        <h2 id="overlayTitle">Car Racing</h2>
        <p id="overlayText">__PLAYER__ | Finish at 200 points</p>
        <button class="primary-btn" id="startButton">Start Game</button>
      </div>
    </div>
  </div>
  <div class="controls">
    <button class="control-btn" data-action="left">Left</button>
    <button class="control-btn" data-action="brake">Brake</button>
    <button class="control-btn" data-action="right">Right</button>
    <button class="control-btn nitro-btn" data-action="nitro">Nitro</button>
  </div>
  <div class="gesture-panel">
    <div class="gesture-preview">
      <video id="gestureVideo" playsinline></video>
      <canvas id="gestureCanvas" width="160" height="120"></canvas>
    </div>
    <div class="gesture-meta">
      <div class="gesture-status" id="gestureStatus">Hand control is off</div>
      <button class="control-btn" id="gestureButton">Start Hand Control</button>
      <div class="gesture-hint">Open palm: move left, center, or right. Fist: brake.</div>
    </div>
  </div>
</div>

<script>
(() => {
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const overlay = document.getElementById("overlay");
  const overlayTitle = document.getElementById("overlayTitle");
  const overlayText = document.getElementById("overlayText");
  const startButton = document.getElementById("startButton");
  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const nitroEl = document.getElementById("nitro");
  const frame = document.getElementById("gameFrame");
  const gestureButton = document.getElementById("gestureButton");
  const gestureStatus = document.getElementById("gestureStatus");
  const gestureVideo = document.getElementById("gestureVideo");
  const gestureCanvas = document.getElementById("gestureCanvas");
  const gestureCtx = gestureCanvas.getContext("2d");

  const roadImg = new Image();
  const playerImg = new Image();
  const enemyImg = new Image();
  const crashImg = new Image();

  roadImg.src = "__ROAD__";
  playerImg.src = "__PLAYER_CAR__";
  enemyImg.src = "__ENEMY_CAR__";
  crashImg.src = "__CRASH__";

  const lanes = [0.25, 0.5, 0.75];
  const finishScore = 200;
  const state = {
    running: false,
    crashed: false,
    won: false,
    score: 0,
    best: Number(localStorage.getItem("gesture-racer-best") || 0),
    speed: 4,
    nitroFuel: 100,
    nitroUntil: 0,
    roadY: 0,
    playerLane: 1,
    targetLane: 1,
    playerX: 0,
    enemy: { lane: 0, y: -180, speed: 5 },
    keys: {},
    lastTime: 0,
    animationFrameId: null,
    frameW: 0,
    frameH: 0,
    gestureCamera: null,
    gestureReady: false,
    gestureSmoothedX: 0.5,
    gestureLaneCandidate: 1,
    gestureLaneHits: 0,
    gestureBrakeFrames: 0,
    lastGestureName: "none",
    gestureLoading: false,
    gestureBusy: false,
    lastGestureSendAt: 0,
    lastPreviewAt: 0,
    lastGestureStatusAt: 0,
    lastGestureStatus: "",
  };

  bestEl.textContent = state.best;

  function resizeCanvas() {
    const rect = frame.getBoundingClientRect();
    state.frameW = rect.width;
    state.frameH = rect.height;
    const dpr = Math.max(1, Math.min(window.devicePixelRatio || 1, 1.25));
    canvas.width = Math.round(rect.width * dpr);
    canvas.height = Math.round(rect.height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    canvas.style.width = rect.width + "px";
    canvas.style.height = rect.height + "px";
  }

  function view() {
    return { w: state.frameW || frame.clientWidth, h: state.frameH || frame.clientHeight };
  }

  function laneX(lane) {
    const { w } = view();
    return lanes[lane] * w;
  }

  function playerSize() {
    const { w, h } = view();
    return { w: w * 0.22, h: h * 0.19 };
  }

  function enemySize() {
    const { w, h } = view();
    return { w: w * 0.21, h: h * 0.18 };
  }

  function drawCoverImage(img, x, y, w, h) {
    if (!img.complete || !img.naturalWidth) {
      ctx.fillStyle = "#17202c";
      ctx.fillRect(x, y, w, h);
      return;
    }
    const scale = Math.max(w / img.naturalWidth, h / img.naturalHeight);
    const sw = w / scale;
    const sh = h / scale;
    const sx = (img.naturalWidth - sw) / 2;
    const sy = (img.naturalHeight - sh) / 2;
    ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h);
  }

  function drawCar(img, cx, y, size, cropTop = 0.1, cropBottom = 0.9, rotateHalfTurn = false) {
    if (!img.complete || !img.naturalWidth) {
      ctx.fillStyle = "#2f80ff";
      ctx.fillRect(cx - size.w / 2, y, size.w, size.h);
      return;
    }
    const sx = img.naturalWidth * 0.18;
    const sy = img.naturalHeight * cropTop;
    const sw = img.naturalWidth * 0.64;
    const sh = img.naturalHeight * (cropBottom - cropTop);
    if (rotateHalfTurn) {
      ctx.save();
      ctx.translate(cx, y + size.h / 2);
      ctx.rotate(Math.PI);
      ctx.drawImage(img, sx, sy, sw, sh, -size.w / 2, -size.h / 2, size.w, size.h);
      ctx.restore();
      return;
    }
    ctx.drawImage(img, sx, sy, sw, sh, cx - size.w / 2, y, size.w, size.h);
  }

  function randomEnemyLane(allowSameLane = false) {
    if (allowSameLane) {
      return Math.floor(Math.random() * lanes.length);
    }

    const availableLanes = lanes
      .map((_, index) => index)
      .filter((lane) => lane !== state.enemy.lane);

    return availableLanes[Math.floor(Math.random() * availableLanes.length)];
  }

  function resetEnemy(allowSameLane = false) {
    state.enemy.lane = randomEnemyLane(allowSameLane);
    state.enemy.y = -160 - Math.random() * 260;
    state.enemy.speed = state.speed + 1.5 + Math.random() * 1.8;
  }

  function loadScoreHistory() {
    try {
      const records = JSON.parse(localStorage.getItem("gesture-racer-scores") || "[]");
      return Array.isArray(records) ? records.slice(0, 50) : [];
    } catch {
      return [];
    }
  }

  function saveCrashScore() {
    const previous = loadScoreHistory();
    const crashCount = Number(localStorage.getItem("gesture-racer-crash-count") || previous.length || 0) + 1;
    const history = previous
      .slice()
      .sort((a, b) => Number(b.crash_number) - Number(a.crash_number))
      .slice(0, 49);
    const record = {
      player_name: "__PLAYER_NAME__",
      score: state.score,
      best_score: state.best,
      crash_number: crashCount,
      date_time: new Date().toLocaleString(),
    };

    history.unshift(record);
    localStorage.setItem("gesture-racer-crash-count", String(crashCount));
    localStorage.setItem("gesture-racer-scores", JSON.stringify(history.slice(0, 50)));
    return record;
  }

  function startGame() {
    if (state.animationFrameId) {
      cancelAnimationFrame(state.animationFrameId);
      state.animationFrameId = null;
    }

    state.running = true;
    state.crashed = false;
    state.won = false;
    state.score = 0;
    state.speed = 4;
    state.nitroFuel = 100;
    state.nitroUntil = 0;
    state.roadY = 0;
    state.playerLane = 1;
    state.targetLane = 1;
    state.playerX = laneX(1);
    resetEnemy(true);
    overlay.style.backgroundImage = 'linear-gradient(180deg, rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.68)), url("__START__")';
    overlay.style.display = "none";
    scoreEl.textContent = "0";
    nitroEl.textContent = "100";
    state.lastTime = performance.now();
    state.animationFrameId = requestAnimationFrame(loop);
  }

  function endGame() {
    state.running = false;
    state.crashed = true;
    state.best = Math.max(state.best, state.score);
    localStorage.setItem("gesture-racer-best", String(state.best));
    const crashRecord = saveCrashScore();
    bestEl.textContent = state.best;
    overlayTitle.textContent = "Game Over";
    overlayText.textContent = "Crashed at score " + crashRecord.score + " | Crash #" + crashRecord.crash_number;
    startButton.textContent = "Restart";
    overlay.style.backgroundImage = 'linear-gradient(180deg, rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.68)), url("__CRASH__")';
    overlay.style.display = "grid";
    state.animationFrameId = null;
  }

  function winGame() {
    state.running = false;
    state.won = true;
    state.best = Math.max(state.best, state.score);
    localStorage.setItem("gesture-racer-best", String(state.best));
    bestEl.textContent = state.best;
    overlayTitle.textContent = "You Win!";
    overlayText.textContent = "Finished the race with score " + state.score;
    startButton.textContent = "Race Again";
    overlay.style.backgroundImage = 'linear-gradient(180deg, rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.68)), url("__START__")';
    overlay.style.display = "grid";
    state.animationFrameId = null;
  }

  function moveLeft() {
    state.targetLane = Math.max(0, state.targetLane - 1);
  }

  function moveRight() {
    state.targetLane = Math.min(2, state.targetLane + 1);
  }

  function brake() {
    state.speed = Math.max(3.2, state.speed - 0.9);
  }

  function useNitro(now = performance.now()) {
    if (!state.running || state.nitroFuel < 18) {
      return;
    }

    state.nitroUntil = Math.max(state.nitroUntil, now) + 1100;
  }

  function showGestureStatus(message) {
    const now = performance.now();
    if (message === state.lastGestureStatus && now - state.lastGestureStatusAt < 450) {
      return;
    }

    state.lastGestureStatus = message;
    state.lastGestureStatusAt = now;
    gestureStatus.textContent = message;
  }

  function loadExternalScript(src) {
    return new Promise((resolve, reject) => {
      const existing = document.querySelector('script[src="' + src + '"]');
      if (existing) {
        existing.addEventListener("load", resolve, { once: true });
        existing.addEventListener("error", reject, { once: true });
        if (existing.dataset.loaded === "true") resolve();
        return;
      }

      const script = document.createElement("script");
      script.src = src;
      script.async = true;
      script.dataset.loaded = "false";
      script.onload = () => {
        script.dataset.loaded = "true";
        resolve();
      };
      script.onerror = reject;
      document.head.appendChild(script);
    });
  }

  async function ensureGestureLibraries() {
    if (window.Hands && window.Camera) {
      return true;
    }

    showGestureStatus("Loading hand control...");
    await loadExternalScript("__MEDIAPIPE_CAMERA_UTILS_URL__");
    await loadExternalScript("__MEDIAPIPE_HANDS_URL__");
    return Boolean(window.Hands && window.Camera);
  }

  function countExtendedFingers(landmarks) {
    const fingers = [
      [8, 6],
      [12, 10],
      [16, 14],
      [20, 18],
    ];
    return fingers.reduce((total, pair) => {
      const tip = landmarks[pair[0]];
      const pip = landmarks[pair[1]];
      return total + (tip.y < pip.y ? 1 : 0);
    }, 0);
  }

  function classifyGesture(landmarks) {
    const extended = countExtendedFingers(landmarks);
    const centerX = landmarks.reduce((sum, point) => sum + point.x, 0) / landmarks.length;
    const mirroredX = 1 - centerX;
    const smoothedX = state.gestureSmoothedX * 0.58 + mirroredX * 0.42;
    state.gestureSmoothedX = smoothedX;

    if (extended <= 1) {
      return { name: "brake", lane: state.targetLane, braking: true, x: smoothedX };
    }

    let lane = 1;
    if (smoothedX < 0.38) {
      lane = 0;
    } else if (smoothedX > 0.62) {
      lane = 2;
    }

    const name = lane === 0 ? "left" : lane === 2 ? "right" : "center";
    return { name, lane, braking: false, x: smoothedX };
  }

  function drawGesturePreview(results) {
    const now = performance.now();
    if (now - state.lastPreviewAt < 160) {
      return;
    }

    state.lastPreviewAt = now;
    gestureCtx.save();
    gestureCtx.clearRect(0, 0, gestureCanvas.width, gestureCanvas.height);

    const landmarks = results.multiHandLandmarks && results.multiHandLandmarks[0];
    if (landmarks) {
      gestureCtx.fillStyle = "#ffcf33";
      landmarks.forEach((point) => {
        gestureCtx.beginPath();
        gestureCtx.arc(
          point.x * gestureCanvas.width,
          point.y * gestureCanvas.height,
          2.5,
          0,
          Math.PI * 2
        );
        gestureCtx.fill();
      });
    }
    gestureCtx.restore();
  }

  function applyGestureAction(gesture) {
    if (!state.running) {
      if (!state.crashed && !state.won) {
        startGame();
      }
      return;
    }

    if (gesture.braking) {
      state.gestureBrakeFrames += 1;
      if (state.gestureBrakeFrames >= 2) {
        brake();
      }
    } else {
      state.gestureBrakeFrames = 0;
    }

    if (gesture.lane === state.gestureLaneCandidate) {
      state.gestureLaneHits += 1;
    } else {
      state.gestureLaneCandidate = gesture.lane;
      state.gestureLaneHits = 1;
    }

    if (state.gestureLaneHits >= 1) {
      state.targetLane = gesture.lane;
    }
  }

  async function startGestureControl() {
    if (state.gestureReady || state.gestureLoading) {
      return;
    }

    state.gestureLoading = true;
    gestureButton.disabled = true;

    try {
      const librariesReady = await ensureGestureLibraries();
      if (!librariesReady) {
        showGestureStatus("Hand control could not load");
        gestureButton.disabled = false;
        state.gestureLoading = false;
        return;
      }

      showGestureStatus("Opening camera...");

      const hands = new Hands({
        locateFile: (file) => "__MEDIAPIPE_HANDS_ASSET_BASE__" + file,
      });

      hands.setOptions(__HAND_OPTIONS__);

      hands.onResults((results) => {
        drawGesturePreview(results);

        if (!results.multiHandLandmarks || !results.multiHandLandmarks.length) {
          state.lastGestureName = "none";
          showGestureStatus("Show one hand to the camera");
          return;
        }

        const gesture = classifyGesture(results.multiHandLandmarks[0]);
        state.lastGestureName = gesture.name;
        showGestureStatus("Gesture: " + gesture.name + " | Lane: " + (gesture.lane + 1));
        applyGestureAction(gesture);
      });

      state.gestureCamera = new Camera(gestureVideo, {
        onFrame: async () => {
          const now = performance.now();
          if (state.gestureBusy || now - state.lastGestureSendAt < 90) {
            return;
          }

          state.gestureBusy = true;
          state.lastGestureSendAt = now;
          try {
            await hands.send({ image: gestureVideo });
          } finally {
            state.gestureBusy = false;
          }
        },
        width: __CAMERA_WIDTH__,
        height: __CAMERA_HEIGHT__,
      });

      await state.gestureCamera.start();
      state.gestureReady = true;
      state.gestureLoading = false;
      gestureButton.textContent = "Hand Control On";
      showGestureStatus("Show palm left/right, fist to brake");
    } catch (error) {
      gestureButton.disabled = false;
      state.gestureLoading = false;
      showGestureStatus("Camera blocked or unavailable");
      console.error(error);
    }
  }

  function handleAction(action) {
    if (!state.running) {
      if (!state.crashed && !state.won) {
        startGame();
      }
      return;
    }
    if (action === "left") moveLeft();
    if (action === "right") moveRight();
    if (action === "brake") brake();
    if (action === "nitro") useNitro();
  }

  function update(dt, now) {
    if (state.keys.ArrowLeft || state.keys.a) {
      moveLeft();
      state.keys.ArrowLeft = false;
      state.keys.a = false;
    }
    if (state.keys.ArrowRight || state.keys.d) {
      moveRight();
      state.keys.ArrowRight = false;
      state.keys.d = false;
    }
    if (state.keys.ArrowDown || state.keys.s || state.keys[" "]) {
      brake();
    }
    if (state.keys.Shift || state.keys.n) {
      useNitro(now);
      state.keys.Shift = false;
      state.keys.n = false;
    }

    const { h } = view();
    const targetX = laneX(state.targetLane);
    const nitroActive = state.nitroFuel > 0 && now < state.nitroUntil;
    const boost = nitroActive ? 1.75 : 1;
    const frameSpeed = state.speed * boost;

    state.playerX += (targetX - state.playerX) * Math.min(1, dt * 9);
    state.roadY = (state.roadY + frameSpeed * dt * 60) % h;
    state.enemy.y += (state.enemy.speed + (nitroActive ? 2.2 : 0)) * dt * 60;
    state.speed = Math.min(9.5, state.speed + dt * 0.035);
    state.nitroFuel = Math.max(
      0,
      Math.min(100, state.nitroFuel + (nitroActive ? -42 : 16) * dt)
    );
    nitroEl.textContent = String(Math.round(state.nitroFuel));

    if (state.enemy.y > h + 60) {
      state.score = Math.min(finishScore, state.score + 10);
      scoreEl.textContent = state.score;
      if (state.score >= finishScore) {
        winGame();
        return;
      }
      resetEnemy();
    }

    const pSize = playerSize();
    const eSize = enemySize();
    const playerBox = {
      x: state.playerX - pSize.w * 0.36,
      y: h - pSize.h - 28,
      w: pSize.w * 0.72,
      h: pSize.h * 0.82,
    };
    const enemyX = laneX(state.enemy.lane);
    const enemyBox = {
      x: enemyX - eSize.w * 0.35,
      y: state.enemy.y + eSize.h * 0.08,
      w: eSize.w * 0.7,
      h: eSize.h * 0.78,
    };

    if (
      playerBox.x < enemyBox.x + enemyBox.w &&
      playerBox.x + playerBox.w > enemyBox.x &&
      playerBox.y < enemyBox.y + enemyBox.h &&
      playerBox.y + playerBox.h > enemyBox.y
    ) {
      endGame();
    }
  }

  function drawFinishLine() {
    const { w, h } = view();
    const remainingScore = finishScore - state.score;
    if (remainingScore > 30) {
      return;
    }

    const y = Math.max(18, (remainingScore / 30) * h * 0.75);
    const rowHeight = Math.max(10, h * 0.025);
    const colWidth = w / 8;

    ctx.save();
    ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
    ctx.fillRect(0, y, w, rowHeight * 2);
    for (let row = 0; row < 2; row += 1) {
      for (let col = 0; col < 8; col += 1) {
        ctx.fillStyle = (row + col) % 2 === 0 ? "#ffffff" : "#111827";
        ctx.fillRect(col * colWidth, y + row * rowHeight, colWidth, rowHeight);
      }
    }

    ctx.fillStyle = "#ffcf33";
    ctx.font = "900 18px Inter, system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("FINISH", w / 2, y - 10);
    ctx.restore();
  }

  function draw() {
    const { w, h } = view();
    drawCoverImage(roadImg, 0, state.roadY - h, w, h);
    drawCoverImage(roadImg, 0, state.roadY, w, h);

    ctx.fillStyle = "rgba(0, 0, 0, 0.18)";
    ctx.fillRect(0, 0, w, h);
    drawFinishLine();

    const eSize = enemySize();
    drawCar(enemyImg, laneX(state.enemy.lane), state.enemy.y, eSize, 0.08, 0.9);

    const pSize = playerSize();
    const playerY = h - pSize.h - 28;
    drawCar(playerImg, state.playerX, playerY, pSize, 0.12, 0.9, true);

    if (state.crashed && crashImg.complete && crashImg.naturalWidth) {
      drawCoverImage(crashImg, state.playerX - pSize.w, playerY - pSize.h * 0.4, pSize.w * 2, pSize.h * 1.5);
    }
  }

  function loop(now) {
    if (!state.running) {
      draw();
      return;
    }

    const dt = Math.min(0.035, (now - state.lastTime) / 1000 || 0.016);
    state.lastTime = now;
    update(dt, now);
    draw();
    if (state.running) {
      state.animationFrameId = requestAnimationFrame(loop);
    } else {
      state.animationFrameId = null;
    }
  }

  startButton.addEventListener("click", startGame);
  gestureButton.addEventListener("click", startGestureControl);
  window.addEventListener("resize", () => {
    resizeCanvas();
    state.playerX = laneX(state.targetLane);
    draw();
  });

  document.querySelectorAll("[data-action]").forEach((button) => {
    button.addEventListener("click", () => handleAction(button.dataset.action));
    button.addEventListener("touchstart", (event) => {
      event.preventDefault();
      handleAction(button.dataset.action);
    }, { passive: false });
  });

  window.addEventListener("keydown", (event) => {
    if (["ArrowLeft", "ArrowRight", "ArrowDown", " ", "a", "d", "s", "Shift", "n"].includes(event.key)) {
      event.preventDefault();
      state.keys[event.key] = true;
      if (!state.running && !state.crashed && !state.won) startGame();
    }
  });

  resizeCanvas();
  state.playerX = laneX(1);
  resetEnemy(true);
  draw();
})();
</script>
"""

    replacements = {
        "__ROAD__": assets["road"],
        "__PLAYER_CAR__": assets["player"],
        "__ENEMY_CAR__": assets["enemy"],
        "__START__": assets["start"],
        "__CRASH__": assets["crash"],
        "__PLAYER_NAME__": json.dumps(player_name)[1:-1],
        "__PLAYER__": json.dumps(f"Ready, {player_name}")[1:-1],
        "__MEDIAPIPE_CAMERA_UTILS_URL__": MEDIAPIPE_CAMERA_UTILS_URL,
        "__MEDIAPIPE_HANDS_URL__": MEDIAPIPE_HANDS_URL,
        "__MEDIAPIPE_HANDS_ASSET_BASE__": MEDIAPIPE_HANDS_ASSET_BASE,
        "__HAND_OPTIONS__": hand_options,
        "__CAMERA_WIDTH__": str(CAMERA_OPTIONS["width"]),
        "__CAMERA_HEIGHT__": str(CAMERA_OPTIONS["height"]),
    }

    for token, value in replacements.items():
        game_html = game_html.replace(token, value)

    components.html(game_html, height=940, scrolling=False)


def render_score_dashboard():
    dashboard_html = """
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: #080b10;
    color: white;
    font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }

  .dashboard {
    max-width: 860px;
    margin: 0 auto;
    padding: 16px;
    box-sizing: border-box;
  }

  .stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 14px;
  }

  .stat,
  .panel {
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 8px;
    background: #121722;
  }

  .stat {
    padding: 14px;
  }

  .label {
    color: #aebbd0;
    font-size: 13px;
    font-weight: 750;
  }

  .value {
    margin-top: 6px;
    font-size: 28px;
    font-weight: 900;
  }

  .panel {
    max-height: 430px;
    overflow-y: auto;
    overflow-x: auto;
  }

  table {
    width: 100%;
    border-collapse: collapse;
  }

  th,
  td {
    padding: 12px 14px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    text-align: left;
    font-size: 14px;
  }

  th {
    color: #dce7f8;
    background: #171e2b;
    font-weight: 850;
    position: sticky;
    top: 0;
    z-index: 1;
  }

  tr:last-child td {
    border-bottom: 0;
  }

  .empty {
    padding: 24px;
    color: #c7d2e3;
    text-align: center;
    font-weight: 750;
  }

  .actions {
    display: flex;
    align-items: center;
    gap: 12px;
    justify-content: flex-end;
    margin-top: 16px;
    padding-bottom: 4px;
  }

  .reset-status {
    color: #aebbd0;
    font-size: 13px;
    font-weight: 750;
  }

  button {
    border: 0;
    border-radius: 8px;
    background: #ffcf33;
    color: #081018;
    cursor: pointer;
    font-weight: 900;
    min-width: 154px;
    padding: 11px 16px;
  }

  @media (max-width: 640px) {
    .stats {
      grid-template-columns: 1fr;
    }

    th,
    td {
      padding: 10px 8px;
      font-size: 12px;
    }
  }
</style>

<div class="dashboard">
  <div class="stats">
    <div class="stat">
      <div class="label">Total Crashes</div>
      <div class="value" id="totalCrashes">0</div>
    </div>
    <div class="stat">
      <div class="label">Best Score</div>
      <div class="value" id="bestScore">0</div>
    </div>
    <div class="stat">
      <div class="label">Last Crash Score</div>
      <div class="value" id="lastScore">0</div>
    </div>
  </div>

  <div class="panel" id="scorePanel"></div>

  <div class="actions">
    <span class="reset-status" id="resetStatus"></span>
    <button id="resetLeaderboard">Reset Leaderboard</button>
  </div>
</div>

<script>
(() => {
  const panel = document.getElementById("scorePanel");
  const totalCrashes = document.getElementById("totalCrashes");
  const bestScore = document.getElementById("bestScore");
  const lastScore = document.getElementById("lastScore");
  const resetLeaderboard = document.getElementById("resetLeaderboard");
  const resetStatus = document.getElementById("resetStatus");

  function loadScores() {
    try {
      const records = JSON.parse(localStorage.getItem("gesture-racer-scores") || "[]");
      return Array.isArray(records) ? records.slice(0, 50) : [];
    } catch {
      return [];
    }
  }

  function render() {
    const scores = loadScores();
    const latest = [...scores].sort((a, b) => Number(b.crash_number) - Number(a.crash_number))[0];
    const best = scores.reduce((max, item) => Math.max(max, Number(item.score || 0)), 0);

    const escapeHtml = (value) => String(value || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");

    totalCrashes.textContent = String(scores.length) + "/50";
    bestScore.textContent = String(best);
    lastScore.textContent = latest ? String(latest.score) : "0";

    if (!scores.length) {
      panel.innerHTML = '<div class="empty">No crash scores yet. Play the game and crash once to save a score.</div>';
      return;
    }

    const rows = scores
      .slice()
      .sort((a, b) => Number(b.score) - Number(a.score))
      .map((item, index) => `
        <tr>
          <td>${index + 1}</td>
          <td>${escapeHtml(item.player_name || "Player")}</td>
          <td>${Number(item.score || 0)}</td>
          <td>${Number(item.crash_number || 0)}</td>
          <td>${escapeHtml(item.date_time || "")}</td>
        </tr>
      `)
      .join("");

    panel.innerHTML = `
      <table>
        <thead>
          <tr>
            <th>Rank</th>
            <th>Player</th>
            <th>Crash Score</th>
            <th>Crash No.</th>
            <th>Time</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    `;
  }

  resetLeaderboard.addEventListener("click", () => {
    localStorage.removeItem("gesture-racer-scores");
    localStorage.removeItem("gesture-racer-best");
    localStorage.removeItem("gesture-racer-crash-count");
    resetStatus.textContent = "Leaderboard reset";
    render();
    window.setTimeout(() => {
      resetStatus.textContent = "";
    }, 1800);
  });

  render();
})();
</script>
"""

    components.html(dashboard_html, height=680, scrolling=False)


def render_how_to_play():
    guide_html = """
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: #080b10;
    color: white;
    font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }

  .guide {
    max-width: 960px;
    margin: 0 auto;
    padding: 18px;
    box-sizing: border-box;
  }

  .header {
    padding: 34px 20px;
    border-radius: 8px;
    text-align: center;
    background:
      linear-gradient(135deg, rgba(75, 141, 255, 0.18), rgba(187, 70, 255, 0.18)),
      #111722;
    border: 1px solid rgba(255, 255, 255, 0.14);
  }

  h1 {
    margin: 0;
    font-size: clamp(38px, 7vw, 70px);
    line-height: 1;
    letter-spacing: 0;
    background: linear-gradient(90deg, #63a7ff, #c16cff, #ff8be9);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  .subtitle {
    max-width: 680px;
    margin: 14px auto 0;
    color: #d2d9e8;
    font-size: 18px;
    line-height: 1.5;
    font-weight: 650;
  }

  .steps {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
    margin-top: 18px;
  }

  .step {
    min-height: 136px;
    padding: 18px;
    border-radius: 8px;
    background: #121722;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-sizing: border-box;
  }

  .number {
    display: inline-flex;
    width: 34px;
    height: 34px;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    margin-bottom: 10px;
    background: linear-gradient(90deg, #4b8dff, #bb46ff);
    font-weight: 950;
  }

  h2 {
    margin: 0 0 8px;
    font-size: 20px;
    letter-spacing: 0;
  }

  p {
    margin: 0;
    color: #c5cfdf;
    line-height: 1.45;
    font-weight: 650;
  }

  .cta-row {
    display: flex;
    justify-content: center;
    margin-top: 22px;
  }

  .play-btn {
    display: inline-flex;
    min-height: 52px;
    align-items: center;
    justify-content: center;
    padding: 0 24px;
    border-radius: 8px;
    color: white;
    background: linear-gradient(90deg, #4b8dff, #bb46ff);
    box-shadow: 0 18px 46px rgba(116, 84, 255, 0.35);
    text-decoration: none;
    font-weight: 900;
  }

  @media (max-width: 720px) {
    .steps {
      grid-template-columns: 1fr;
    }
  }
</style>

<main class="guide">
  <section class="header">
    <h1>How To Play</h1>
    <p class="subtitle">Use hand gestures or keyboard controls to move your car, avoid enemies, and save crash scores on the leaderboard.</p>
  </section>

  <section class="steps">
    <div class="step">
      <div class="number">1</div>
      <h2>Start The Game</h2>
      <p>Open Play Game and press Start Game. You can also start automatically when hand control detects your hand.</p>
    </div>
    <div class="step">
      <div class="number">2</div>
      <h2>Turn On Hand Control</h2>
      <p>Click Start Hand Control and allow camera permission in Chrome. Keep one hand visible inside the preview box.</p>
    </div>
    <div class="step">
      <div class="number">3</div>
      <h2>Use Gestures</h2>
      <p>Open palm left moves to lane 1, palm center moves to lane 2, palm right moves to lane 3. Make a fist to brake.</p>
    </div>
    <div class="step">
      <div class="number">4</div>
      <h2>Keyboard Backup</h2>
      <p>Use Left Arrow or A to move left, Right Arrow or D to move right, and Down Arrow, S, or Space to brake.</p>
    </div>
    <div class="step">
      <div class="number">5</div>
      <h2>Score Points</h2>
      <p>Every enemy car you dodge increases your score. The game becomes faster as you continue.</p>
    </div>
    <div class="step">
      <div class="number">6</div>
      <h2>Check Leaderboard</h2>
      <p>After every crash, your crash score is saved. The dashboard stores the latest 50 crash records.</p>
    </div>
  </section>

  <div class="cta-row">
    <a class="play-btn" href="?page=Play%20Game" target="_top">Open Game</a>
  </div>
</main>
"""

    components.html(guide_html, height=760, scrolling=False)


def render_about_dashboard():
    about_html = """
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: #080b10;
    color: white;
    font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }

  .about {
    max-width: 980px;
    margin: 0 auto;
    padding: 18px;
    box-sizing: border-box;
  }

  .hero {
    padding: 34px 22px;
    border-radius: 8px;
    background:
      linear-gradient(135deg, rgba(75, 141, 255, 0.2), rgba(187, 70, 255, 0.18)),
      #111722;
    border: 1px solid rgba(255, 255, 255, 0.14);
  }

  .eyebrow {
    color: #9fb2d1;
    font-size: 13px;
    font-weight: 850;
    text-transform: uppercase;
  }

  h1 {
    margin: 8px 0 10px;
    font-size: clamp(36px, 7vw, 66px);
    line-height: 1;
    letter-spacing: 0;
    background: linear-gradient(90deg, #63a7ff, #c16cff, #ff8be9);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  .summary {
    max-width: 780px;
    color: #d5dceb;
    font-size: 18px;
    line-height: 1.55;
    font-weight: 650;
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
    margin-top: 16px;
  }

  .card,
  .wide-card {
    padding: 18px;
    border-radius: 8px;
    background: #121722;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-sizing: border-box;
  }

  .wide-card {
    grid-column: 1 / -1;
  }

  h2 {
    margin: 0 0 12px;
    font-size: 21px;
    letter-spacing: 0;
  }

  .items {
    display: grid;
    gap: 10px;
  }

  .item {
    display: grid;
    grid-template-columns: 132px 1fr;
    gap: 12px;
    align-items: start;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  .item:last-child {
    padding-bottom: 0;
    border-bottom: 0;
  }

  .label {
    color: #8fb3ff;
    font-weight: 900;
  }

  .text {
    color: #c8d2e3;
    line-height: 1.45;
    font-weight: 650;
  }

  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .chip {
    padding: 8px 10px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.08);
    color: #e9f0ff;
    font-size: 13px;
    font-weight: 850;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }

  .flow {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  .flow-step {
    padding: 14px;
    border-radius: 8px;
    background: #0d121b;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #d7e0ef;
    font-weight: 750;
    line-height: 1.4;
  }

  @media (max-width: 760px) {
    .grid,
    .flow {
      grid-template-columns: 1fr;
    }

    .item {
      grid-template-columns: 1fr;
      gap: 4px;
    }
  }
</style>

<main class="about">
  <section class="hero">
    <div class="eyebrow">Project Dashboard</div>
    <h1>About The Car Game</h1>
    <div class="summary">
      This is an AI hand-gesture car racing game built in Streamlit. The app combines a Python dashboard with a browser-based canvas racing game so the game can run smoothly while still using Streamlit for pages, profile, guide, and leaderboard.
    </div>
  </section>

  <section class="grid">
    <div class="card">
      <h2>Technology Used</h2>
      <div class="items">
        <div class="item"><div class="label">Python</div><div class="text">Main app language and project structure.</div></div>
        <div class="item"><div class="label">Streamlit</div><div class="text">Creates the web app, sidebar navigation, pages, profile form, and dashboards.</div></div>
        <div class="item"><div class="label">HTML/CSS/JS</div><div class="text">Runs the arcade game canvas, animation loop, buttons, and webcam gesture control inside Streamlit.</div></div>
        <div class="item"><div class="label">Pandas/CSV</div><div class="text">Used for safe score-file handling and earlier CSV leaderboard support.</div></div>
        <div class="item"><div class="label">LocalStorage</div><div class="text">Stores the latest 50 crash records, best score, and crash counter in the browser.</div></div>
      </div>
    </div>

    <div class="card">
      <h2>AI Model Used</h2>
      <div class="items">
        <div class="item"><div class="label">Model</div><div class="text">MediaPipe Hands.</div></div>
        <div class="item"><div class="label">Purpose</div><div class="text">Detects one hand from the webcam and returns hand landmarks in real time.</div></div>
        <div class="item"><div class="label">Why Used</div><div class="text">It is fast, lightweight, works well in a browser, and does not need a custom trained dataset for basic hand tracking.</div></div>
        <div class="item"><div class="label">Gestures</div><div class="text">Open palm controls left, center, and right lanes. A closed fist applies brake.</div></div>
        <div class="item"><div class="label">Output</div><div class="text">Landmark positions are converted into game actions using simple gesture rules.</div></div>
      </div>
    </div>

    <div class="wide-card">
      <h2>Main Features</h2>
      <div class="chips">
        <span class="chip">Arcade racing game</span>
        <span class="chip">Hand gesture control</span>
        <span class="chip">Keyboard fallback</span>
        <span class="chip">Enemy cars</span>
        <span class="chip">Collision detection</span>
        <span class="chip">Game over screen</span>
        <span class="chip">Crash leaderboard</span>
        <span class="chip">Latest 50 records</span>
        <span class="chip">User guide</span>
      </div>
    </div>

    <div class="wide-card">
      <h2>How The App Works</h2>
      <div class="flow">
        <div class="flow-step">1. Streamlit loads the app pages and sends image assets to the browser.</div>
        <div class="flow-step">2. The browser canvas runs the racing game smoothly frame by frame.</div>
        <div class="flow-step">3. MediaPipe Hands reads webcam landmarks and converts gestures into lane/brake actions.</div>
        <div class="flow-step">4. When the car crashes, the browser saves the score and shows it in the leaderboard dashboard.</div>
      </div>
    </div>
  </section>
</main>
"""

    components.html(about_html, height=900, scrolling=False)


if "car_x" not in st.session_state:
    st.session_state.car_x = 2

if "enemy_x" not in st.session_state:
    st.session_state.enemy_x = random.randint(0, 4)

if "enemy_y" not in st.session_state:
    st.session_state.enemy_y = 0

if "score" not in st.session_state:
    st.session_state.score = 0

if "game_over" not in st.session_state:
    st.session_state.game_over = False

if "score_saved" not in st.session_state:
    st.session_state.score_saved = False

if "player_name" not in st.session_state:
    st.session_state.player_name = "Player"

if "gamer_id" not in st.session_state:
    st.session_state.gamer_id = ""

if "remember_login" not in st.session_state:
    st.session_state.remember_login = True

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

menu_options = ["Home", "Play Game", "Leaderboard", "How To Play", "About"]
requested_page = st.query_params.get("page", "Home")
if requested_page not in menu_options:
    requested_page = "Home"
menu = requested_page

if menu == "Play Game" and not st.session_state.logged_in:
    menu = "Home"
    st.query_params["page"] = "Home"

st.markdown(
    """
    <style>
      .stApp {
        background: #080b10;
        color: #ffffff;
      }

      [data-testid="stSidebar"] {
        background: #10141e;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
      }

      [data-testid="stSidebar"] * {
        color: #f4f7ff;
      }

      .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 2rem;
      }

      h1, h2, h3 {
        color: #ffffff;
        letter-spacing: 0;
      }

      div[data-testid="stTextInput"] input {
        background: #111722;
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 8px;
      }

      .stButton > button {
        border-radius: 8px;
        border: 0;
        background: linear-gradient(90deg, #4b8dff, #bb46ff);
        color: white;
        font-weight: 850;
      }

      .login-shell {
        margin: -18px 0 16px;
        padding: 20px;
        border-radius: 8px;
        background:
          linear-gradient(135deg, rgba(75, 141, 255, 0.2), rgba(255, 207, 51, 0.12)),
          #101722;
        border: 1px solid rgba(255, 255, 255, 0.14);
      }

      .login-copy {
        max-width: 760px;
      }

      .login-kicker {
        color: #ffcf33;
        font-size: 13px;
        font-weight: 900;
        text-transform: uppercase;
      }

      .login-copy h2 {
        margin: 7px 0 8px;
        font-size: clamp(30px, 5vw, 54px);
        line-height: 1;
      }

      .login-copy p {
        margin: 0;
        color: #d4dceb;
        font-size: 17px;
        line-height: 1.5;
        font-weight: 650;
      }

      .login-benefits {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
        margin-top: 16px;
      }

      .login-benefits > div {
        min-height: 86px;
        padding: 14px;
        border-radius: 8px;
        background: #111722;
        border: 1px solid rgba(255, 255, 255, 0.12);
      }

      .login-benefits strong,
      .login-benefits span {
        display: block;
      }

      .login-benefits strong {
        color: #ffffff;
        margin-bottom: 6px;
        font-size: 15px;
      }

      .login-benefits span {
        color: #aebbd0;
        font-size: 13px;
        line-height: 1.35;
        font-weight: 650;
      }

      div[data-testid="stForm"] {
        padding: 18px;
        border-radius: 8px;
        background: #0e141f;
        border: 1px solid rgba(255, 255, 255, 0.14);
      }

      @media (max-width: 760px) {
        .login-benefits {
          grid-template-columns: 1fr;
        }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    """
    <style>
      .side-actions {
        display: grid;
        gap: 9px;
        margin-top: 16px;
      }

      .side-action {
        position: relative;
        overflow: hidden;
        display: flex;
        min-height: 42px;
        align-items: center;
        justify-content: center;
        border-radius: 8px;
        color: #ffffff !important;
        font-size: 14px;
        font-weight: 900;
        text-decoration: none !important;
        transition: transform 150ms ease, box-shadow 150ms ease;
        animation: sideButtonBlink 2.1s ease-in-out infinite;
      }

      .side-action::after {
        content: "";
        position: absolute;
        inset: 0;
        background: rgba(255, 255, 255, 0.22);
        opacity: 0;
        transform: scaleX(0);
        transform-origin: left;
        transition: opacity 170ms ease, transform 170ms ease;
      }

      .side-action:hover {
        transform: translateX(4px);
      }

      .side-action:active {
        transform: translateX(4px) scale(0.98);
      }

      .side-action:active::after {
        opacity: 1;
        transform: scaleX(1);
      }

      .side-action.start {
        background: linear-gradient(90deg, #4b8dff, #bb46ff);
      }

      .side-action.leaderboard {
        background: #ffcf33;
        color: #081018 !important;
      }

      .side-action.guide {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
      }

      .side-action.about {
        background: rgba(77, 227, 255, 0.14);
        border: 1px solid rgba(77, 227, 255, 0.28);
      }

      .side-action.active {
        outline: 2px solid rgba(255, 255, 255, 0.72);
        outline-offset: 2px;
      }

      @keyframes sideButtonBlink {
        0%, 100% {
          box-shadow: 0 0 0 rgba(99, 167, 255, 0);
          filter: brightness(1);
        }

        50% {
          box-shadow: 0 0 18px rgba(193, 108, 255, 0.42);
          filter: brightness(1.12);
        }
      }
    </style>
    <div style="
      padding: 8px 0 18px;
      margin-bottom: 10px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    ">
      <div style="
        font-size: 13px;
        color: #9fb2d1;
        font-weight: 850;
        text-transform: uppercase;
        margin-bottom: 6px;
      ">Dashboard</div>
      <div style="
        font-size: 24px;
        line-height: 1.05;
        font-weight: 950;
        background: linear-gradient(90deg, #63a7ff, #c16cff, #ff8be9);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
      ">Turbo Racer</div>
      <div class="side-actions">
        <a class="side-action start __PLAY_ACTIVE__" href="__PLAY_HREF__" target="_top">__PLAY_TEXT__</a>
        <a class="side-action leaderboard __LEADERBOARD_ACTIVE__" href="?page=Leaderboard" target="_top">Leaderboard</a>
        <a class="side-action guide __GUIDE_ACTIVE__" href="?page=How%20To%20Play" target="_top">How to Play</a>
        <a class="side-action about __ABOUT_ACTIVE__" href="?page=About" target="_top">About</a>
      </div>
    </div>
    """
    .replace("__PLAY_ACTIVE__", "active" if menu == "Play Game" else "")
    .replace("__LEADERBOARD_ACTIVE__", "active" if menu == "Leaderboard" else "")
    .replace("__GUIDE_ACTIVE__", "active" if menu == "How To Play" else "")
    .replace("__ABOUT_ACTIVE__", "active" if menu == "About" else "")
    .replace("__PLAY_HREF__", "?page=Play%20Game" if st.session_state.logged_in else "?page=Home")
    .replace("__PLAY_TEXT__", "Start Game" if st.session_state.logged_in else "Login to Play"),
    unsafe_allow_html=True,
)

if st.session_state.logged_in:
    sidebar_player_name = html.escape(st.session_state.player_name)
    sidebar_gamer_id = html.escape(st.session_state.gamer_id or "Guest racer")
    st.sidebar.markdown(
        f"""
        <div style="
          margin-top: 10px;
          padding: 12px;
          border-radius: 8px;
          background: rgba(255, 255, 255, 0.07);
          border: 1px solid rgba(255, 255, 255, 0.12);
        ">
          <div style="font-size: 12px; color: #9fb2d1; font-weight: 850; text-transform: uppercase;">Signed in as</div>
          <div style="margin-top: 4px; font-size: 18px; font-weight: 950;">{sidebar_player_name}</div>
          <div style="margin-top: 2px; color: #b7c3d8; font-size: 13px; font-weight: 700;">{sidebar_gamer_id}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.sidebar.button("Logout / Change Player"):
        st.session_state.logged_in = False
        st.session_state.player_name = "Player"
        st.session_state.gamer_id = ""
        st.query_params["page"] = "Home"
        st.rerun()

if menu == "Home":
    render_home_page(st.session_state.player_name)

    if st.session_state.logged_in:
        st.success(f"Welcome back, {st.session_state.player_name}. You are ready to race.")
        if st.button("Continue To Game"):
            st.query_params["page"] = "Play Game"
            st.rerun()
    else:
        render_login_panel()

elif menu == "Play Game":
    render_arcade_game(st.session_state.player_name)

elif menu == "Leaderboard":
    st.subheader("Leaderboard")
    render_score_dashboard()

elif menu == "How To Play":
    render_how_to_play()

elif menu == "About":
    render_about_dashboard()
