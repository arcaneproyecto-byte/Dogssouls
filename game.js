/* Dogssouls — demo HTML5 (misma jugabilidad que el proyecto GDevelop 5) */
"use strict";

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
ctx.imageSmoothingEnabled = false;
const W = 1280, H = 720;

/* ============================== assets ============================== */
const IMG_FILES = [
  "perro_0.png","perro_1.png","perro_2.png","perro_3.png","perro_4.png","perro_5.png",
  "enemigo.png","moneda_0.png","moneda_1.png","moneda_2.png","moneda_3.png",
  "suelo.png","plataforma.png","pinchos.png","puerta.png","golpe.png",
  "mercader.png","huesos.png","barra_fondo.png","barra_roja.png",
  "fondo1.png","fondo2.png","fondo3.png","fondo_tienda.png","menu_bg.png"
];
const SFX_FILES = ["moneda.wav","dano.wav","salto.wav","golpe.wav","compra.wav",
                   "muerte.wav","puerta.wav","precipicio.wav"];
const imgs = {};
const sfx = {};
let loaded = 0, total = IMG_FILES.length + SFX_FILES.length;

function loadAll(done) {
  IMG_FILES.forEach(f => {
    const im = new Image();
    im.onload = im.onerror = () => { if (++loaded === total) done(); };
    im.src = "assets/" + f;
    imgs[f] = im;
  });
  SFX_FILES.forEach(f => {
    const a = new Audio("assets/" + f);
    a.oncanplaythrough = a.onerror = () => { if (++loaded === total) done(); };
    a.load();
    sfx[f] = a;
  });
  // por si algun evento no dispara
  setTimeout(() => { if (loaded < total) { loaded = total; done(); } }, 4000);
}
function playSfx(name) {
  const base = sfx[name];
  if (!base) return;
  try { const a = base.cloneNode(); a.volume = 0.7; a.play().catch(()=>{}); } catch (e) {}
}

/* ============================== input ============================== */
const keys = new Set();
const justPressed = new Set();
const KEYMAP = {
  ArrowLeft:"left", ArrowRight:"right", ArrowUp:"up", ArrowDown:"down",
  " ":"jump", a:"left", d:"right", w:"up", s:"down",
  f:"attack", e:"shop", Escape:"esc", Enter:"enter",
  "1":"n1","2":"n2","3":"n3","4":"n4","5":"n5"
};
addEventListener("keydown", ev => {
  const k = KEYMAP[ev.key];
  if (k) {
    if (!keys.has(k)) justPressed.add(k);
    keys.add(k);
    ev.preventDefault();
  }
  canvas.focus();
});
addEventListener("keyup", ev => {
  const k = KEYMAP[ev.key];
  if (k) keys.delete(k);
});
canvas.addEventListener("mousedown", () => canvas.focus());
function pressed(k)  { return keys.has(k); }
function just(k)     { return justPressed.has(k); }

/* ============================== globals (estado partida) ============================== */
const G = { salud:100, saludMax:100, monedas:0, etapa:1, danio:25,
            cv:0, cd:0, cvl:0, csl:0 };

/* ============================== etapas ============================== */
const LEVELS = [
  { name:"Nivel 1", label:"ETAPA I  ·  LA CRIPTA", width:2600, spawn:{x:80,y:560},
    fallLimit:780, bg:"fondo1.png",
    platforms:[
      [0,640,700,80,1],[860,640,540,80,1],[1580,640,420,80,1],[2180,640,420,80,1],
      [300,520,128,16,0],[530,448,128,16,0],[950,512,160,16,0],[1210,440,128,16,0],
      [1690,512,160,16,0],[1930,440,128,16,0],[2260,520,128,16,0]],
    spikes:[[1080,624,96],[1810,624,64]],
    enemies:[[450,608,380,640,60,55],[1140,608,900,1360,60,55],
             [1660,608,1600,1950,60,60],[2330,608,2210,2560,60,60],
             [980,480,960,1080,60,45]],
    coins:[[200,590,0],[340,470,0],[560,396,0],[760,560,1],[980,460,0],
           [1250,388,0],[1470,560,1],[1730,460,0],[1970,388,0],
           [2120,560,0],[2300,468,0],[2470,590,1]],
    door:[2510,576], decor:[180,1020,1700,2300] },

  { name:"Nivel 2", label:"ETAPA II  ·  EL FOSO", width:3000, spawn:{x:70,y:560},
    fallLimit:780, bg:"fondo2.png",
    platforms:[
      [0,640,520,80,1],[660,640,380,80,1],[1180,640,300,80,1],[1640,640,460,80,1],
      [2260,640,340,80,1],[2760,640,240,80,1],
      [260,512,128,16,0],[560,440,128,16,0],[800,512,160,16,0],[1100,440,128,16,0],
      [1420,512,160,16,0],[1760,456,128,16,0],[2080,512,160,16,0],
      [2420,440,128,16,0],[2680,512,128,16,0]],
    spikes:[[760,624,96],[1250,624,96],[1830,624,128],[2340,624,96]],
    enemies:[[300,608,60,480,90,70],[760,608,680,1000,90,70],
             [1260,608,1200,1450,90,70],[1720,608,1660,2060,90,75],
             [2330,608,2280,2560,90,75],[2820,608,2780,2960,90,75],
             [1450,480,1430,1550,90,55]],
    coins:[[160,590,0],[300,460,0],[600,388,0],[720,560,1],[840,460,0],
           [1130,388,0],[1350,560,1],[1470,460,0],[1800,404,0],[2000,560,1],
           [2130,460,0],[2460,388,0],[2720,460,0],[2900,590,1]],
    door:[2920,576], decor:[150,700,1250,1700,2300,2800] },

  { name:"Nivel 3", label:"ETAPA III  ·  LA ATALAYA", width:3200, spawn:{x:70,y:560},
    fallLimit:780, bg:"fondo3.png",
    platforms:[
      [0,640,460,80,1],[620,640,340,80,1],[1120,640,260,80,1],[1540,640,380,80,1],
      [2080,640,300,80,1],[2540,640,280,80,1],[2980,640,220,80,1],
      [240,512,128,16,0],[520,440,128,16,0],[760,368,160,16,0],[1030,440,128,16,0],
      [1330,512,128,16,0],[1640,440,160,16,0],[1930,368,128,16,0],
      [2240,440,160,16,0],[2520,512,128,16,0],[2800,440,160,16,0],[3040,368,128,16,0]],
    spikes:[[660,624,128],[1150,624,128],[1600,624,160],
            [2120,624,128],[2580,624,128],[380,624,64]],
    enemies:[[260,608,40,420,120,80],[700,608,640,920,120,80],
             [1200,608,1140,1350,120,85],[1620,608,1560,1890,120,85],
             [2140,608,2100,2350,120,85],[2600,608,2560,2790,120,85],
             [3060,608,3000,3160,120,85],
             [790,336,770,890,120,60],[1960,336,1940,2030,120,60]],
    coins:[[140,590,0],[280,460,0],[560,388,0],[700,560,1],[800,316,0],
           [1070,388,0],[1300,460,0],[1450,560,1],[1690,388,0],[1970,316,0],
           [2180,560,1],[2290,388,0],[2570,460,0],[2850,388,0],
           [3080,316,1],[2440,560,0]],
    door:[3120,576], decor:[150,660,1150,1600,2150,2600,3050] },
];

/* ============================== escenas ============================== */
let scene = "menu";          // menu | nivel | tienda | gameover | victoria
let camX = 0;
let level = null;            // nivel activo
let enemies = [], coins = [], slashes = [];
let slashCd = 0, slashLife = 0;
let msg = "", msgT = 0;

const player = { x:0, y:0, w:64, h:32, vx:0, vy:0, onGround:false,
                 face:1, anim:"idle", animT:0, iframes:0, jumpHold:0 };

function startLevel(idx) {
  level = LEVELS[idx];
  player.x = level.spawn.x; player.y = level.spawn.y;
  player.vx = 0; player.vy = 0; player.iframes = 0; player.face = 1;
  player.anim = "idle"; player.animT = 0;
  enemies = level.enemies.map(e => ({
    x:e[0], y:e[1], w:32, h:32, pl:e[2], pr:e[3], life:e[4], spd:e[5], dir:1 }));
  coins = level.coins.map(c => ({
    x:c[0], y:c[1], w:c[2]?32:16, h:c[2]?32:16, big:!!c[2], t:Math.random()*4 }));
  slashes = [];
  slashCd = 0; slashLife = 0;
  camX = 0;
  scene = "nivel";
}

function resetRun() {
  G.saludMax = 100; G.salud = 100; G.monedas = 0; G.etapa = 1;
  G.danio = 25; G.cv = 0; G.cd = 0; G.cvl = 0; G.csl = 0;
  startLevel(0);
}

/* ============================== fisica ============================== */
const GRAV = 1900, ACC = 2200, DEC = 2600, MAXSPD = 320,
      JUMP = 780, SUSTAIN = 0.12, MAXFALL = 1100;

function aabb(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x &&
         a.y < b.y + b.h && a.y + a.h > b.y;
}
function maxSpeed() { return MAXSPD + 60 * G.cvl; }
function jumpSpeed() { return JUMP + 90 * G.csl; }

function moveAndCollide(dt) {
  // horizontal
  const dir = (pressed("right") ? 1 : 0) - (pressed("left") ? 1 : 0);
  const target = dir * maxSpeed();
  const rate = dir ? ACC : DEC;
  if (player.vx < target) player.vx = Math.min(target, player.vx + rate * dt);
  else if (player.vx > target) player.vx = Math.max(target, player.vx - rate * dt);

  player.x += player.vx * dt;
  for (const p of level.platforms) {
    const r = {x:p[0], y:p[1], w:p[2], h:p[3]};
    if (aabb(player, r)) {
      if (player.vx > 0) player.x = r.x - player.w;
      else if (player.vx < 0) player.x = r.x + r.w;
      player.vx = 0;
    }
  }
  if (player.x < 0) { player.x = 0; player.vx = 0; }
  if (player.x + player.w > level.width) { player.x = level.width - player.w; player.vx = 0; }

  // salto
  const jumpKey = pressed("jump");
  if (jumpKey && player.onGround) {
    player.vy = -jumpSpeed();
    player.onGround = false;
    player.jumpHold = SUSTAIN;
    playSfx("salto.wav");
  }
  if (jumpKey && player.jumpHold > 0) {
    player.jumpHold -= dt;
    player.vy -= GRAV * 0.45 * dt;      // mantener el salto (sustain)
  } else player.jumpHold = 0;

  player.vy = Math.min(MAXFALL, player.vy + GRAV * dt);
  player.y += player.vy * dt;
  player.onGround = false;
  for (const p of level.platforms) {
    const r = {x:p[0], y:p[1], w:p[2], h:p[3]};
    if (aabb(player, r)) {
      if (player.vy > 0) { player.y = r.y - player.h; player.vy = 0; player.onGround = true; }
      else if (player.vy < 0) { player.y = r.y + r.h; player.vy = 0; }
    }
  }

  // direccion / animacion
  if (dir) { player.face = dir; }
  const wantAnim = !player.onGround ? "jump" : (dir ? "run" : "idle");
  if (wantAnim !== player.anim) { player.anim = wantAnim; player.animT = 0; }
  player.animT += dt;
}

function hurt(dmg, popY) {
  if (player.iframes > 0) return;
  G.salud -= dmg;
  player.iframes = 1.1;
  player.vy = -popY;
  playSfx("dano.wav");
}
function respawn() {
  player.x = level.spawn.x; player.y = level.spawn.y;
  player.vx = 0; player.vy = 0;
  player.iframes = 1.5;
}

/* ============================== update ============================== */
function updateNivel(dt) {
  moveAndCollide(dt);
  if (player.iframes > 0) player.iframes -= dt;

  // ataque
  if (slashCd > 0) slashCd -= dt;
  if (slashLife > 0) slashLife -= dt;
  if (just("attack") && slashCd <= 0) {
    slashCd = 0.3; slashLife = 0.15;
    slashes.push({ x: player.x + (player.face > 0 ? 34 : -18),
                   y: player.y - 8, w:48, h:48, face: player.face });
    playSfx("golpe.wav");
  }
  for (const s of slashes) {
    for (const e of enemies) {
      if (e.life > 0 && aabb(s, e)) {
        e.life -= G.danio;
        if (e.life <= 0) {
          G.monedas += 3;
          playSfx("moneda.wav");
        }
      }
    }
  }
  slashes = slashes.filter(s => slashLife > 0);

  // patrulla
  for (const e of enemies) {
    e.x += e.dir * e.spd * dt;
    if (e.x >= e.pr) { e.x = e.pr; e.dir = -1; }
    if (e.x <= e.pl) { e.x = e.pl; e.dir = 1; }
  }

  // contacto con enemigos
  for (const e of enemies) {
    if (e.life > 0 && aabb(player, e)) {
      if (player.iframes <= 0) {
        hurt(16 + 4 * G.etapa, 380);
        player.vy = -380;
        player.y -= 6;
      }
    }
  }

  // pinchos
  for (const s of level.spikes) {
    if (aabb(player, {x:s[0], y:s[1], w:s[2], h:16})) hurt(22, 620);
  }

  // monedas
  for (const c of coins) {
    if (!c.got && aabb(player, c)) {
      c.got = true;
      G.monedas += c.big ? 5 : 1;
      playSfx("moneda.wav");
    }
  }
  coins = coins.filter(c => !c.got);
  enemies = enemies.filter(e => e.life > 0);

  // precipicio
  if (player.y > level.fallLimit) {
    G.salud -= 30;
    respawn();
    playSfx("precipicio.wav");
  }

  // puerta
  if (aabb(player, {x:level.door[0], y:level.door[1], w:48, h:64}) && G.salud > 0) {
    playSfx("puerta.wav");
    G.monedas += 50 * G.etapa;
    G.salud = G.saludMax;
    G.etapa += 1;
    if (G.etapa > 3) scene = "victoria";
    else startLevel(G.etapa - 1);
    return;
  }

  // tienda
  if (just("shop") && G.salud > 0) { scene = "tienda"; msg = ""; msgT = 0; return; }

  // muerte
  if (G.salud <= 0) {
    playSfx("muerte.wav");
    scene = "gameover";
    return;
  }

  // camara
  camX = Math.max(0, Math.min(level.width - W, player.x + player.w / 2 - W / 2));
}

function updateTienda() {
  if (msgT > 0) { msgT -= 1 / 60; if (msgT <= 0) msg = ""; }

  const buy = (key, price, canStock, onBuy, maxMsg, fullMsg) => {
    if (!just(key)) return;
    if (G.monedas >= price && canStock()) {
      G.monedas -= price;
      onBuy();
      playSfx("compra.wav");
      msg = maxMsg; msgT = 1.6;
    } else if (G.monedas < price) {
      msg = "MONEDAS INSUFICIENTES"; msgT = 1.6;
    } else {
      msg = fullMsg; msgT = 1.6;
    }
  };
  buy("n1", 40, () => G.cv < 3,
      () => { G.cv++; G.saludMax += 25; G.salud = G.saludMax; },
      `VITALIDAD MEJORADA (MAX ${G.cv}/3)`, "VITALIDAD AL MAXIMO");
  buy("n2", 50, () => G.cd < 3,
      () => { G.cd++; G.danio += 10; },
      `FUERZA MEJORADA: ${G.danio} DE DANIO`, "FUERZA AL MAXIMO");
  buy("n3", 45, () => G.cvl < 2,
      () => { G.cvl++; },
      `ZANCADA MEJORADA (MAX ${G.cvl}/2)`, "ZANCADA AL MAXIMO");
  buy("n4", 45, () => G.csl < 2,
      () => { G.csl++; },
      `SALTO MEJORADO (MAX ${G.csl}/2)`, "SALTO AL MAXIMO");
  buy("n5", 20, () => G.salud < G.saludMax,
      () => { G.salud = G.saludMax; },
      "POCION BEBIDA: VIDA AL MAXIMO", "YA ESTAS EN PLENITUD");

  if (just("esc")) scene = "nivel";
}

function update() {
  const dt = 1 / 60;
  if (scene === "menu") {
    if (just("enter")) resetRun();
  } else if (scene === "nivel") {
    updateNivel(dt);
  } else if (scene === "tienda") {
    updateTienda();
  } else if (scene === "gameover") {
    if (just("enter")) {
      G.monedas -= Math.floor(G.monedas / 4);
      G.salud = G.saludMax;
      startLevel(G.etapa - 1);
    }
  } else if (scene === "victoria") {
    if (just("enter")) scene = "menu";
  }
  justPressed.clear();
}

/* ============================== dibujo ============================== */
function text(str, x, y, size, color, align = "left", outline = true) {
  ctx.font = `bold ${size}px "Courier New", monospace`;
  ctx.textAlign = align;
  ctx.textBaseline = "top";
  if (outline) {
    ctx.lineWidth = Math.max(3, size / 7);
    ctx.strokeStyle = "rgba(0,0,0,0.9)";
    ctx.strokeText(str, x, y);
  }
  ctx.fillStyle = color;
  ctx.fillText(str, x, y);
}
function drawImg(name, x, y, w, h, flip) {
  const im = imgs[name];
  if (!im || !im.complete) return;
  if (w === undefined) { w = im.width; h = im.height; }
  if (flip) {
    ctx.save();
    ctx.translate(Math.round(x + w), Math.round(y));
    ctx.scale(-1, 1);
    ctx.drawImage(im, 0, 0, im.width, im.height, 0, 0, w, h);
    ctx.restore();
  } else {
    ctx.drawImage(im, Math.round(x), Math.round(y), w, h);
  }
}

function drawHUD() {
  // barra de vida
  drawImg("barra_fondo.png", 16, 16, 250, 30);
  const frac = Math.max(0, G.salud / G.saludMax);
  drawImg("barra_roja.png", 20, 20, Math.round(242 * frac), 22);
  text(`VIDA ${Math.max(0, Math.round(G.salud))}/${G.saludMax}`, 16, 52, 16, "#fff");
  if (level) text(level.label, 16, 76, 16, "#ebc878");
  text(`MONEDAS: ${G.monedas}`, 1264, 16, 18, "#ffd34d", "right");
  text("<- -> MOVER   ESPACIO SALTAR   F ATACAR   E TIENDA", 430, 18, 13, "#a8acba");
}

function drawNivel() {
  drawImg(level.bg, 0, 0, W, H);
  ctx.save();
  ctx.translate(-Math.round(camX), 0);

  for (const h of level.decor) drawImg("huesos.png", h, 626);
  for (const p of level.platforms) {
    const img = p[4] === 1 ? "suelo.png" : "plataforma.png";
    drawImg(img, p[0], p[1], p[2], p[3]);
  }
  for (const s of level.spikes) drawImg("pinchos.png", s[0], s[1], s[2], 16);
  drawImg("puerta.png", level.door[0], level.door[1], 48, 64);

  const cf = Math.floor(performance.now() / 120) % 4;
  for (const c of coins) drawImg(`moneda_${cf}.png`, c.x, c.y, c.w, c.h);

  for (const e of enemies) drawImg("enemigo.png", e.x, e.y, 32, 32, e.dir < 0);

  // perro
  if (!(player.iframes > 0 && Math.floor(performance.now() / 80) % 2 === 0)) {
    let frame = 0;
    if (player.anim === "run") frame = Math.floor(player.animT / 0.09) % 6;
    else if (player.anim === "jump") frame = 4;
    drawImg(`perro_${frame}.png`, player.x, player.y, 64, 32, player.face < 0);
  }

  for (const s of slashes) {
    ctx.save();
    if (s.face < 0) {
      ctx.translate(s.x + 48, s.y); ctx.scale(-1, 1);
      drawImg("golpe.png", 0, 0, 48, 48);
    } else drawImg("golpe.png", s.x, s.y, 48, 48);
    ctx.restore();
  }
  ctx.restore();

  drawHUD();
}

function drawMenu() {
  drawImg("menu_bg.png", 0, 0, W, H);
  ctx.fillStyle = "rgba(5,5,10,0.45)";
  ctx.fillRect(0, 0, W, H);
  text("DOGSSOULS", W / 2, 90, 72, "#ebc878", "center");
  text("La Marcha de los Caídos", W / 2, 190, 26, "#dcdce6", "center");
  text("Un perro sin amo atraviesa criptas, fosos y atalayas.", W / 2, 300, 18, "#c8ccD8", "center");
  text("Cada moneda cuenta. Cada golpe duele.", W / 2, 330, 18, "#c8ccd8", "center");
  text("FLECHAS / A D  MOVER     ESPACIO / W  SALTAR     F  ATACAR", W / 2, 430, 15, "#b2b8c8", "center");
  text("E  ABRIR TIENDA     1 - 5  COMPRAR     ESC  VOLVER", W / 2, 460, 15, "#b2b8c8", "center");
  text("Dificultad inicial estilo Demon's Souls en 2D: los enemigos golpean fuerte.", W / 2, 530, 15, "#eb9682", "center");
  if (Math.floor(performance.now() / 500) % 2 === 0)
    text("PULSA ENTER PARA JUGAR", W / 2, 620, 24, "#ffd34d", "center");
}

function drawTienda() {
  drawImg("fondo_tienda.png", 0, 0, W, H);
  ctx.fillStyle = "rgba(8,5,3,0.35)";
  ctx.fillRect(0, 0, W, H);
  drawImg("mercader.png", 92, 480, 192, 192);
  text("TIENDA DE ALMAS", W / 2, 48, 40, "#ffd34d", "center");
  text(`MONEDAS: ${G.monedas}`, 360, 120, 22, "#ffd34d");
  const items = [
    ["1 · VITALIDAD      +25 VIDA MAXIMA     40 MONEDAS   (x3)", G.cv],
    ["2 · FUERZA         +10 DE DANIO        50 MONEDAS   (x3)", G.cd],
    ["3 · ZANCADA        +60 VELOCIDAD       45 MONEDAS   (x2)", G.cvl],
    ["4 · SALTO          +90 DE SALTO        45 MONEDAS   (x2)", G.csl],
    ["5 · POCION         CURA AL MAXIMO      20 MONEDAS", -1],
  ];
  items.forEach((it, i) => {
    const y = 200 + i * 54;
    text(it[0], 360, y, 20, "#e6e6f0");
    if (it[1] >= 0) text(`[mejorado x${it[1]}]`, 980, y, 16, "#8cff9c");
  });
  if (msg) text(msg, W / 2, 520, 22, "#8cff9c", "center");
  text("ESC  ·  VOLVER A LA ETAPA", W / 2, 616, 18, "#b2b8c8", "center");
  text("Las mejoras se conservan aunque caigas.", W / 2, 664, 15, "#c8a096", "center");
}

function drawGameover() {
  drawImg("fondo3.png", 0, 0, W, H);
  ctx.fillStyle = "rgba(10,0,0,0.55)";
  ctx.fillRect(0, 0, W, H);
  text("HAS CAIDO", W / 2, 200, 76, "#c82828", "center");
  text("Pierdes el 25% de tus monedas.", W / 2, 330, 20, "#e1e1eb", "center");
  text("Tus mejoras se conservan: la tienda te espera.", W / 2, 366, 20, "#e1e1eb", "center");
  if (Math.floor(performance.now() / 500) % 2 === 0)
    text("PULSA ENTER PARA REINTENTAR", W / 2, 470, 24, "#ffd34d", "center");
}

function drawVictoria() {
  drawImg("menu_bg.png", 0, 0, W, H);
  ctx.fillStyle = "rgba(5,5,10,0.5)";
  ctx.fillRect(0, 0, W, H);
  text("VICTORIA", W / 2, 170, 76, "#ffd34d", "center");
  text("Has purgado las tres etapas.", W / 2, 300, 20, "#e1e1eb", "center");
  text("Los ecos del vacío callan ante la marcha del perro.", W / 2, 336, 20, "#e1e1eb", "center");
  text(`MONEDAS FINALES: ${G.monedas}`, W / 2, 420, 24, "#ffd34d", "center");
  if (Math.floor(performance.now() / 500) % 2 === 0)
    text("PULSA ENTER PARA VOLVER AL MENU", W / 2, 540, 22, "#c8ccd8", "center");
}

function draw() {
  ctx.clearRect(0, 0, W, H);
  if (scene === "menu") drawMenu();
  else if (scene === "nivel") drawNivel();
  else if (scene === "tienda") drawTienda();
  else if (scene === "gameover") drawGameover();
  else if (scene === "victoria") drawVictoria();
}

/* ============================== bucle ============================== */
let last = performance.now(), acc = 0;
function loop(now) {
  acc += Math.min(0.1, (now - last) / 1000);
  last = now;
  while (acc >= 1 / 60) { update(); acc -= 1 / 60; }
  draw();
  requestAnimationFrame(loop);
}

loadAll(() => {
  canvas.focus();
  requestAnimationFrame(loop);
});

/* pantalla de carga */
ctx.fillStyle = "#07070b";
ctx.fillRect(0, 0, W, H);
text("DOGSSOULS", W / 2, 300, 48, "#ebc878", "center");
text("cargando...", W / 2, 380, 20, "#a8acba", "center");