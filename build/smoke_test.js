/* Smoke test de game.js en Node: simula DOM/canvas/audio y ejecuta el bucle. */
const fs = require("fs"), vm = require("vm"), path = require("path");

let simTime = 0;
const rafCb = [];
const listeners = {};

global.addEventListener = (type, fn) => { (listeners[type] = listeners[type] || []).push(fn); };
const ctxStub = new Proxy({}, {
  get(t, p) {
    if (p === "canvas") return { width: 1280, height: 720 };
    if (typeof p === "string") return () => undefined;
    return undefined;
  },
  set() { return true; },
});
const elementStub = { getContext: () => ctxStub, focus() {}, addEventListener() {}, width: 1280, height: 720 };
global.document = { getElementById: () => elementStub };
global.Image = class {
  constructor() { this.width = 64; this.height = 32; this.complete = false; }
  set src(v) { this._src = v; setTimeout(() => { this.complete = true; this.onload && this.onload(); }, 0); }
  get src() { return this._src; }
};
global.Audio = class {
  constructor() { this.volume = 1; }
  load() { setTimeout(() => { this.oncanplaythrough && this.oncanplaythrough(); }, 0); }
  cloneNode() { return new global.Audio(); }
  play() { return Promise.resolve(); }
};
global.performance = { now: () => simTime };
global.requestAnimationFrame = fn => { rafCb.push(fn); };

const ROOT = path.join(__dirname, "..");
const code = fs.readFileSync(path.join(ROOT, "game.js"), "utf8");
vm.runInThisContext(code, { filename: "game.js" });

const R = expr => vm.runInThisContext(expr);
function step(n = 1) {
  for (let i = 0; i < n; i++) {
    simTime += 1000 / 60;
    const cbs = rafCb.splice(0);
    cbs.forEach(f => f(simTime));
  }
}
function key(k, down = true) {
  const ev = { key: k, preventDefault() {} };
  (listeners[down ? "keydown" : "keyup"] || []).forEach(f => f(ev));
}
function assert(cond, msg) {
  if (!cond) { console.error("FALLO:", msg); process.exitCode = 1; }
  else console.log("ok:", msg);
}

setTimeout(() => {
  try {
    step(5);
    assert(R("scene") === "menu", "arranca en el menu");

    key("Enter"); step(1); key("Enter", false);
    assert(R("scene") === "nivel", "Enter inicia la etapa 1");
    assert(R("G.etapa") === 1, "etapa 1");

    /* --- movimiento --- */
    const x0 = R("player.x");
    key("d", true); step(90); key("d", false);
    assert(R("player.x") > x0 + 100, "el perro corre a la derecha");

    /* --- salto (en zona segura, sin enemigos) --- */
    R("player.x = 150; player.y = 600; player.vy = 0; player.vx = 0; player.iframes = 999");
    step(10);
    assert(R("player.onGround") === true, "el perro aterriza");
    const y0 = R("player.y");
    key(" ", true); step(6);
    assert(R("player.y") < y0 - 20, "el perro salta");
    key(" ", false); step(40);

    /* --- ataque --- */
    R("slashCd = 0");
    key("f"); step(1); key("f", false);
    assert(R("slashes.length") === 1, "el ataque crea el arco de golpe");
    step(20);

    /* --- dano por enemigo --- */
    R("G.salud = 100; player.x = enemies[0].x; player.y = enemies[0].y; player.iframes = 0");
    const hp0 = R("G.salud");
    step(2);
    assert(R("G.salud") < hp0, "el contacto con el enemigo hace dano");

    /* --- moneda --- */
    R("player.x = coins[0].x; player.y = coins[0].y; player.iframes = 999");
    const m0 = R("G.monedas");
    step(2);
    assert(R("G.monedas") > m0, "la moneda se recoge");

    /* --- precipicio --- */
    R("G.salud = 100; player.x = 760; player.y = 800; player.iframes = 0");
    const hp1 = R("G.salud");
    step(2);
    assert(R("G.salud") === hp1 - 30, "caer al vacio resta 30 de vida");
    assert(R("player.y") < 700 && R("player.x") === R("level.spawn.x"),
           "el perro reaparece en el inicio de la etapa");

    /* --- tienda --- */
    key("e"); step(1); key("e", false);
    assert(R("scene") === "tienda", "E abre la tienda");
    R("G.monedas = 200");
    key("1"); step(1); key("1", false);
    assert(R("G.cv") === 1 && R("G.saludMax") === 125 && R("G.salud") === 125,
           "compra Vitalidad (+25 max y cura)");
    R("G.salud = 50");
    key("5"); step(1); key("5", false);
    assert(R("G.salud") === 125, "la pocion cura al maximo");
    R("G.monedas = 500");
    key("2"); step(1); key("2", false);
    assert(R("G.cd") === 1 && R("G.danio") === 35, "compra Fuerza (+10 dano)");
    key("Escape"); step(1); key("Escape", false);
    assert(R("scene") === "nivel", "ESC vuelve a la etapa");

    /* --- completar etapa por la puerta --- */
    R("player.x = level.door[0]; player.y = level.door[1]; player.iframes = 999; G.salud = 100");
    const coins0 = R("G.monedas");
    step(2);
    assert(R("G.etapa") === 2, "la puerta avanza a la etapa 2");
    assert(R("G.monedas") === coins0 + 50,
           `bonus de 50 monedas (50 x etapa 1): antes=${coins0} despues=${R("G.monedas")}`);
    assert(R("scene") === "nivel" && R("level.name") === "Nivel 2", "carga la etapa 2");

    /* --- muerte -> game over -> reintento --- */
    R("G.salud = 0");
    step(1);
    assert(R("scene") === "gameover", "salud 0 lleva a Game Over");
    const lost = R("G.monedas");
    key("Enter"); step(1); key("Enter", false);
    assert(R("scene") === "nivel", "Enter reintenta la etapa");
    assert(R("G.monedas") === lost - Math.floor(lost / 4), "pierde el 25% de monedas");
    assert(R("G.salud") === R("G.saludMax"), "la vida se restaura al maximo");

    /* --- victoria --- */
    R("G.etapa = 3; startLevel(2)");
    step(1);
    R("player.x = level.door[0]; player.y = level.door[1]; player.iframes = 999; G.salud = 100");
    step(2);
    assert(R("scene") === "victoria", "terminar la etapa 3 da victoria");
    key("Enter"); step(1); key("Enter", false);
    assert(R("scene") === "menu", "Enter vuelve al menu");

    /* --- recorrido largo sin excepciones --- */
    key("Enter"); step(1); key("Enter", false);
    key("d", true);
    step(60 * 20);
    key("d", false);
    assert(true, "20 segundos de juego sin excepciones");

    console.log(process.exitCode ? "\nRESULTADO: FALLOS" : "\nRESULTADO: TODO OK");
  } catch (err) {
    console.error("EXCEPCION:", err);
    process.exitCode = 1;
  }
}, 300);