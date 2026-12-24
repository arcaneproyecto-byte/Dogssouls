#!/usr/bin/env python3
"""Construye el proyecto GDevelop 5 'Dogssouls' (game.json) con escenas, objetos y eventos.

Formato verificado contra:
  - proyecto real 'Lucky's Golden Run' (GDevelop 5.6.0 build 268)
  - fuente de GDevelop (Core/GDCore) para parametros de instrucciones.
"""
import json, os, uuid, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")

random.seed(20261224)

# =====================================================================
# Helpers de instrucciones / eventos
# =====================================================================
def C(t, *p, inverted=False):
    ty = {"value": t}
    if inverted:
        ty["inverted"] = True
    return {"type": ty, "parameters": list(p)}

def A(t, *p):
    return {"type": {"value": t}, "parameters": list(p)}

def STD(conds, actions, sub=None):
    e = {"type": "BuiltinCommonInstructions::Standard",
         "conditions": conds, "actions": actions}
    if sub:
        e["events"] = sub
    return e

def GROUP(name, events, color=(74, 176, 228)):
    return {"type": "BuiltinCommonInstructions::Group",
            "colorR": color[0], "colorG": color[1], "colorB": color[2],
            "creationTime": 0, "name": name, "source": "", "events": events}

def COMMENT(text):
    return {"type": "BuiltinCommonInstructions::Comment",
            "color": {"r": 255, "g": 230, "b": 109, "textR": 0, "textG": 0, "textB": 0},
            "comment": text, "comment2": ""}

def FOREACH(obj, events, conds=None, actions=None):
    return {"type": "BuiltinCommonInstructions::ForEach", "object": obj,
            "conditions": conds or [], "actions": actions or [], "events": events}

def q(s):            # cadena literal entre comillas para expresiones GDevelop
    return '"' + s + '"'

# =====================================================================
# Constructores de objetos
# =====================================================================
def _frame(img):
    return {"hasCustomCollisionMask": False, "image": "assets/" + img,
            "points": [],
            "originPoint": {"name": "origine", "x": 0, "y": 0},
            "centerPoint": {"automatic": True, "name": "centre", "x": 0, "y": 0}}

def sprite(name, animations, behaviors=None):
    """animations: [(nombre, [imagenes], timeBetweenFrames, looping)]"""
    anims = []
    for aname, imgs, tbf, loop in animations:
        anims.append({"name": aname, "useMultipleDirections": False,
                      "directions": [{"looping": loop, "timeBetweenFrames": tbf,
                                      "sprites": [_frame(i) for i in imgs]}]})
    return {"adaptCollisionMaskAutomatically": True, "assetStoreId": "",
            "name": name, "persistentUuid": str(uuid.uuid4()), "type": "Sprite",
            "updateIfNotVisible": False, "variables": [], "effects": [],
            "behaviors": behaviors or [], "animations": anims}

def text_obj(name, string, size, color=(255, 255, 255), align="left"):
    r, g, b = color
    return {"assetStoreId": "", "bold": False, "italic": False, "name": name,
            "persistentUuid": str(uuid.uuid4()), "smoothed": True,
            "type": "TextObject::Text", "underlined": False,
            "variables": [], "effects": [], "behaviors": [],
            "string": string, "font": "", "textAlignment": align,
            "characterSize": size, "color": {"r": r, "g": g, "b": b},
            "content": {"bold": False, "isOutlineEnabled": True,
                        "isShadowEnabled": False, "italic": False,
                        "outlineColor": "0;0;0", "outlineThickness": 2,
                        "shadowAngle": 90, "shadowBlurRadius": 2,
                        "shadowColor": "0;0;0", "shadowDistance": 4,
                        "shadowOpacity": 127, "smoothed": True,
                        "underlined": False, "text": string, "font": "",
                        "textAlignment": align, "verticalTextAlignment": "top",
                        "characterSize": size, "lineHeight": 0,
                        "color": "%d;%d;%d" % (r, g, b)}}

def platform_beh():
    return {"name": "Platform", "type": "PlatformBehavior::PlatformBehavior",
            "canBeGrabbed": False, "platformType": "NormalPlatform",
            "yGrabOffset": 0}

def platformer_beh():
    return {"name": "PlatformerObject",
            "type": "PlatformBehavior::PlatformerObjectBehavior",
            "acceleration": 2200, "canGoDownFromJumpthru": True,
            "canGrabPlatforms": False, "canGrabWithoutMoving": True,
            "deceleration": 2600, "gravity": 1900,
            "ignoreDefaultControls": False, "jumpSpeed": 780,
            "jumpSustainTime": 0.12, "ladderClimbingSpeed": 150,
            "maxFallingSpeed": 1100, "maxSpeed": 320, "slopeMaxAngle": 60,
            "useLegacyTrajectory": False, "useRepeatedJump": False,
            "xGrabTolerance": 10, "yGrabOffset": 0}

def inst(name, x, y, w=None, h=None, layer="", z=1, ivars=None):
    return {"angle": 0, "customSize": w is not None,
            "height": (h if h is not None else 0), "layer": layer,
            "locked": False, "name": name, "persistentUuid": str(uuid.uuid4()),
            "width": (w if w is not None else 0), "x": x, "y": y, "zOrder": z,
            "numberProperties": [], "stringProperties": [],
            "initialVariables": ivars or []}

# =====================================================================
# Esquemas copiados de un proyecto real GDevelop 5.6
# =====================================================================
UISETTINGS = {"grid": False, "gridType": "rectangular", "gridWidth": 32,
              "gridHeight": 32, "gridDepth": 32, "gridOffsetX": 0,
              "gridOffsetY": 0, "gridOffsetZ": 0, "gridColor": 10401023,
              "gridAlpha": 0.8, "snap": False, "zoomFactor": 0.5946035575013605,
              "windowMask": False, "selectedLayer": "",
              "gameEditorMode": "instances-editor"}

def make_layer(name, follow_base, with_camera):
    cams = ([{"defaultSize": True, "defaultViewport": True, "height": 0,
              "viewportBottom": 1, "viewportLeft": 0, "viewportRight": 1,
              "viewportTop": 0, "width": 0}] if with_camera else [])
    return {"ambientLightColorB": 200, "ambientLightColorG": 200,
            "ambientLightColorR": 200, "camera2DPlaneMaxDrawingDistance": 5000,
            "camera3DFarPlaneDistance": 10000, "camera3DFieldOfView": 45,
            "camera3DNearPlaneDistance": 3, "cameraType": "",
            "followBaseLayerCamera": follow_base, "isLightingLayer": False,
            "isLocked": False, "name": name, "renderingType": "",
            "visibility": True, "cameras": cams, "effects": []}

SHARED = [{"name": "Animation", "type": "AnimatableCapability::AnimatableBehavior"},
          {"name": "Effect", "type": "EffectCapability::EffectBehavior"},
          {"name": "Flippable", "type": "FlippableCapability::FlippableBehavior"},
          {"name": "Opacity", "type": "OpacityCapability::OpacityBehavior"},
          {"name": "Platform", "type": "PlatformBehavior::PlatformBehavior"},
          {"name": "PlatformerObject", "type": "PlatformBehavior::PlatformerObjectBehavior"},
          {"name": "Resizable", "type": "ResizableCapability::ResizableBehavior"},
          {"name": "Scale", "type": "ScalableCapability::ScalableBehavior"},
          {"name": "Text", "type": "TextContainerCapability::TextContainerBehavior"}]

def layout(name, objects, instances, events, variables=None, mangled=None):
    return {"b": random.randrange(200, 256), "disableInputWhenNotFocused": True,
            "mangledName": mangled or (name.replace(" ", "_") + "_" + str(random.randrange(100, 999))),
            "name": name, "r": random.randrange(200, 256),
            "standardSortMethod": True, "stopSoundsOnStartup": True,
            "title": "", "v": random.randrange(200, 256), "uiSettings": UISETTINGS,
            "objectsGroups": [], "variables": variables or [],
            "instances": instances, "objects": objects,
            "objectsFolderStructure": {"folderName": "__ROOT",
                                       "children": [{"objectName": o["name"]} for o in objects]},
            "events": events,
            "layers": [make_layer("", False, True), make_layer("UI", False, False)],
            "behaviorsSharedData": SHARED}

# =====================================================================
# Expresiones / acciones reutilizables
# =====================================================================
def set_text(obj, expr):
    return A("TextContainerCapability::TextContainerBehavior::SetValue",
             obj, "Text", "=", expr)

def set_bar_width(expr):
    return A("ResizableCapability::ResizableBehavior::SetWidth",
             "BarraVida", "Resizable", "=", expr)

def play(sound):
    return A("PlaySound", "", "assets/" + sound, "", "100", "")

def scene_change(name):
    return A("Scene", "", q(name), "")

def num_cond(var, op, val):
    return C("NumberVariable", var, op, val)

def num_act(var, op, val):
    return A("SetNumberVariable", var, op, val)

def key_pressed(k):
    return C("KeyFromTextPressed", "", q(k))

def key_just(k):
    return C("KeyFromTextJustPressed", "", q(k))

def collision(a, b):
    return C("CollisionNP", a, b, "", "", "")

def obj_num_cond(obj, var, op, val):
    return C("NumberObjectVariable", obj, var, op, val)

def obj_num_act(obj, var, op, val):
    return A("SetNumberObjectVariable", obj, var, op, val)

# =====================================================================
# HUD (comun a las tres etapas)
# =====================================================================
def hud_objects(etapa_label):
    return [
        sprite("BarraFondo", [("", ["barra_fondo.png"], 1, True)]),
        sprite("BarraVida", [("", ["barra_roja.png"], 1, True)]),
        text_obj("TextoVida", "VIDA 100/100", 16),
        text_obj("TextoEtapa", etapa_label, 16, (235, 200, 120)),
        text_obj("TextoMonedas", "MONEDAS: 0", 18, (255, 211, 77)),
        text_obj("TextoAyuda", "<- -> MOVER   ESPACIO SALTAR   F ATACAR   E TIENDA", 13, (168, 172, 186)),
    ]

def hud_instances():
    return [
        inst("BarraFondo", 16, 16, 250, 30, layer="UI", z=500),
        inst("BarraVida", 20, 20, 242, 22, layer="UI", z=501),
        inst("TextoVida", 16, 52, layer="UI", z=502),
        inst("TextoEtapa", 16, 76, layer="UI", z=502),
        inst("TextoMonedas", 1076, 16, layer="UI", z=502),
        inst("TextoAyuda", 430, 18, layer="UI", z=502),
    ]

def hud_events():
    return [
        GROUP("HUD", [
            COMMENT("Barra de vida y textos (se actualizan cada fotograma)"),
            STD([], [set_text("TextoVida",
                              '"VIDA " + ToString(GlobalVariable(gSalud)) + "/" + ToString(GlobalVariable(gSaludMax))'),
                     set_text("TextoMonedas",
                              '"MONEDAS: " + ToString(GlobalVariable(gMonedas))'),
                     set_bar_width("242 * GlobalVariable(gSalud) / GlobalVariable(gSaludMax)")]),
            COMMENT("Camara sigue al perro y no sale del nivel"),
            STD([], [A("CenterCameraOnObject", "", "Player", "", "", ""),
                     A("ClampCamera", "", "0", "0", "Variable(camR)", "720", "", "")]),
        ], color=(90, 200, 120)),
    ]

# =====================================================================
# Eventos del jugador (comunes a etapas)
# =====================================================================
def player_events():
    ev = []
    ev.append(GROUP("Jugador", [
        COMMENT("Controles extra en WASD (ademas de flechas y espacio)"),
        STD([key_pressed("a")], [A("PlatformBehavior::SimulateLeftKey", "Player", "PlatformerObject"),
                                 num_act("face", "=", "-1"),
                                 A("FlippableCapability::FlippableBehavior::FlipX", "Player", "Flippable", "yes")]),
        STD([key_pressed("d")], [A("PlatformBehavior::SimulateRightKey", "Player", "PlatformerObject"),
                                 num_act("face", "=", "1"),
                                 A("FlippableCapability::FlippableBehavior::FlipX", "Player", "Flippable", "no")]),
        STD([key_pressed("w")], [A("PlatformBehavior::SimulateJumpKey", "Player", "PlatformerObject")]),
        COMMENT("Direccion hacia la que mira el perro (flechas)"),
        STD([key_pressed("Left")], [num_act("face", "=", "-1"),
                                    A("FlippableCapability::FlippableBehavior::FlipX", "Player", "Flippable", "yes")]),
        STD([key_pressed("Right")], [num_act("face", "=", "1"),
                                     A("FlippableCapability::FlippableBehavior::FlipX", "Player", "Flippable", "no")]),
        COMMENT("Animaciones: salto, carrera, reposo (controladas con la variable Anim)"),
        STD([C("PlatformBehavior::IsOnFloor", "Player", "PlatformerObject", inverted=True),
             obj_num_cond("Player", "Anim", "!=", "2")],
            [A("AnimatableCapability::AnimatableBehavior::SetName", "Player", "Animation", "=", q("Jump")),
             obj_num_act("Player", "Anim", "=", "2")]),
        STD([C("PlatformBehavior::IsOnFloor", "Player", "PlatformerObject"),
             C("PlatformBehavior::IsMoving", "Player", "PlatformerObject"),
             obj_num_cond("Player", "Anim", "!=", "1")],
            [A("AnimatableCapability::AnimatableBehavior::SetName", "Player", "Animation", "=", q("Run")),
             obj_num_act("Player", "Anim", "=", "1")]),
        STD([C("PlatformBehavior::IsOnFloor", "Player", "PlatformerObject"),
             C("PlatformBehavior::IsMoving", "Player", "PlatformerObject", inverted=True),
             obj_num_cond("Player", "Anim", "!=", "0")],
            [A("AnimatableCapability::AnimatableBehavior::SetName", "Player", "Animation", "=", q("Idle")),
             obj_num_act("Player", "Anim", "=", "0")]),
        COMMENT("Sonido de salto (una vez por salto)"),
        STD([C("PlatformBehavior::IsJumping", "Player", "PlatformerObject"),
             C("BuiltinCommonInstructions::Once")], [play("salto.wav")]),
    ], color=(120, 170, 255)))
    return ev

# =====================================================================
# Eventos de combate / supervivencia (comunes a etapas)
# =====================================================================
def combat_events():
    ev = []
    ev.append(GROUP("Combate y supervivencia", [
        COMMENT("Ataque: crea el arco de golpe si el temporizador lo permite"),
        STD([key_just("f"),
             C("CompareTimer", "", q("GolpeT"), ">=", "0.3")],
            [A("ResetTimer", "", q("GolpeT")),
             A("Create", "", "Golpe",
               "Player.X() + Variable(face) * 46", "Player.Y() - 8", ""),
             play("golpe.wav")]),
        COMMENT("El golpe acierta a los enemigos: les resta vida"),
        STD([collision("Golpe", "Enemy")],
            [obj_num_act("Enemy", "Life", "-", "GlobalVariable(gDanio)")]),
        COMMENT("Enemigo sin vida: suelta monedas y desaparece"),
        STD([obj_num_cond("Enemy", "Life", "<=", "0")],
            [A("Delete", "Enemy", ""), play("moneda.wav"),
             num_act("gMonedas", "+", "3")]),
        COMMENT("Contacto con enemigo: danio, retroceso y frames de invencibilidad"),
        STD([collision("Player", "Enemy"), num_cond("iFrames", "<=", "0")],
            [num_act("gSalud", "-", "16 + 4 * GlobalVariable(gEtapa)"),
             num_act("iFrames", "=", "1.1"),
             A("SetY", "Player", "=", "Player.Y() - 70"),
             play("dano.wav")]),
        COMMENT("Los pinchos tambien hieren"),
        STD([collision("Player", "Pinchos"), num_cond("iFrames", "<=", "0")],
            [num_act("gSalud", "-", "22"),
             num_act("iFrames", "=", "1.1"),
             A("SetY", "Player", "=", "Player.Y() - 130"),
             play("dano.wav")]),
        COMMENT("Invencibilidad: decae con el tiempo"),
        STD([num_cond("iFrames", ">", "0")], [num_act("iFrames", "-", "TimeDelta()")]),
        COMMENT("Caida al vacio: 30 de danio y vuelta al inicio de la etapa"),
        STD([C("PosY", "Player", ">", "Variable(fallLimit)")],
            [num_act("gSalud", "-", "30"),
             num_act("iFrames", "=", "1.5"),
             A("SetXY", "Player", "=", "Variable(spawnX)", "=", "Variable(spawnY)"),
             play("precipicio.wav")]),
        COMMENT("Abrir la tienda con E"),
        STD([key_just("e"), num_cond("gSalud", ">", "0")], [scene_change("Tienda")]),
        COMMENT("Puerta al final de la etapa: bonus de monedas, curacion y siguiente etapa"),
        STD([collision("Player", "Puerta"), num_cond("gSalud", ">", "0")],
            [play("puerta.wav"),
             num_act("gMonedas", "+", "50 * GlobalVariable(gEtapa)"),
             num_act("gSalud", "=", "GlobalVariable(gSaludMax)"),
             num_act("gEtapa", "+", "1")]),
    ], color=(235, 120, 120)))
    return ev

def level_transition_events(next_scene):
    return [STD([num_cond("gEtapa", "=", "2")], [scene_change(next_scene)])] if next_scene else []

def patrol_events():
    return [GROUP("Patrulla de enemigos", [
        COMMENT("Cada enemigo camina entre sus limites PatrolL y PatrolR"),
        FOREACH("Enemy", [
            STD([obj_num_cond("Enemy", "Dir", "=", "1")],
                [A("SetX", "Enemy", "=", "Enemy.X() + Enemy.PatrolSpd * TimeDelta()")],
                sub=[STD([C("PosX", "Enemy", ">=", "Enemy.PatrolR")],
                         [A("SetX", "Enemy", "=", "Enemy.PatrolR"),
                          obj_num_act("Enemy", "Dir", "=", "-1"),
                          A("FlippableCapability::FlippableBehavior::FlipX", "Enemy", "Flippable", "yes")])]),
            STD([obj_num_cond("Enemy", "Dir", "=", "-1")],
                [A("SetX", "Enemy", "=", "Enemy.X() - Enemy.PatrolSpd * TimeDelta()")],
                sub=[STD([C("PosX", "Enemy", "<=", "Enemy.PatrolL")],
                         [A("SetX", "Enemy", "=", "Enemy.PatrolL"),
                          obj_num_act("Enemy", "Dir", "=", "1"),
                          A("FlippableCapability::FlippableBehavior::FlipX", "Enemy", "Flippable", "no")])]),
        ]),
    ], color=(255, 160, 90))]

# =====================================================================
# Definicion de etapas
# =====================================================================
class Level:
    def __init__(self, name, label, width, spawn, fall_limit, bg,
                 platforms, spikes, enemies, coins, door, decor):
        self.name = name; self.label = label; self.width = width
        self.spawn = spawn; self.fall_limit = fall_limit; self.bg = bg
        self.platforms = platforms      # (x, y, w, h, tipo)
        self.spikes = spikes            # (x, y, w)
        self.enemies = enemies          # (x, y, patrolL, patrolR, life, spd)
        self.coins = coins              # (x, y, grande?)
        self.door = door                # (x, y)
        self.decor = decor              # x de huesos (siempre sobre suelo firme)

# ---------------- ETAPA 1: La Cripta ----------------
L1 = Level(
    name="Nivel 1", label="ETAPA I  ·  LA CRIPTA", width=2600, spawn=(80, 560),
    fall_limit=780, bg="fondo1.png",
    platforms=[
        (0, 640, 700, 80, "suelo"), (860, 640, 540, 80, "suelo"),
        (1580, 640, 420, 80, "suelo"), (2180, 640, 420, 80, "suelo"),
        (300, 520, 128, 16, "plat"), (530, 448, 128, 16, "plat"),
        (950, 512, 160, 16, "plat"), (1210, 440, 128, 16, "plat"),
        (1690, 512, 160, 16, "plat"), (1930, 440, 128, 16, "plat"),
        (2260, 520, 128, 16, "plat"),
    ],
    spikes=[(1080, 624, 96), (1810, 624, 64)],
    enemies=[(450, 608, 380, 640, 60, 55), (1140, 608, 900, 1360, 60, 55),
             (1660, 608, 1600, 1950, 60, 60), (2330, 608, 2210, 2560, 60, 60),
             (980, 480, 960, 1080, 60, 45)],
    coins=[(200, 590, False), (340, 470, False), (560, 396, False),
           (760, 560, True), (980, 460, False), (1250, 388, False),
           (1470, 560, True), (1730, 460, False), (1970, 388, False),
           (2120, 560, False), (2300, 468, False), (2470, 590, True)],
    door=(2510, 576),
    decor=[180, 1020, 1700, 2300])

# ---------------- ETAPA 2: El Foso ----------------
L2 = Level(
    name="Nivel 2", label="ETAPA II  ·  EL FOSO", width=3000, spawn=(70, 560),
    fall_limit=780, bg="fondo2.png",
    platforms=[
        (0, 640, 520, 80, "suelo"), (660, 640, 380, 80, "suelo"),
        (1180, 640, 300, 80, "suelo"), (1640, 640, 460, 80, "suelo"),
        (2260, 640, 340, 80, "suelo"), (2760, 640, 240, 80, "suelo"),
        (260, 512, 128, 16, "plat"), (560, 440, 128, 16, "plat"),
        (800, 512, 160, 16, "plat"), (1100, 440, 128, 16, "plat"),
        (1420, 512, 160, 16, "plat"), (1760, 456, 128, 16, "plat"),
        (2080, 512, 160, 16, "plat"), (2420, 440, 128, 16, "plat"),
        (2680, 512, 128, 16, "plat"),
    ],
    spikes=[(760, 624, 96), (1250, 624, 96), (1830, 624, 128), (2340, 624, 96)],
    enemies=[(300, 608, 60, 480, 90, 70), (760, 608, 680, 1000, 90, 70),
             (1260, 608, 1200, 1450, 90, 70), (1720, 608, 1660, 2060, 90, 75),
             (2330, 608, 2280, 2560, 90, 75), (2820, 608, 2780, 2960, 90, 75),
             (1450, 480, 1430, 1550, 90, 55)],
    coins=[(160, 590, False), (300, 460, False), (600, 388, False),
           (720, 560, True), (840, 460, False), (1130, 388, False),
           (1350, 560, True), (1470, 460, False), (1800, 404, False),
           (2000, 560, True), (2130, 460, False), (2460, 388, False),
           (2720, 460, False), (2900, 590, True)],
    door=(2920, 576),
    decor=[150, 700, 1250, 1700, 2300, 2800])

# ---------------- ETAPA 3: La Atalaya ----------------
L3 = Level(
    name="Nivel 3", label="ETAPA III  ·  LA ATALAYA", width=3200, spawn=(70, 560),
    fall_limit=780, bg="fondo3.png",
    platforms=[
        (0, 640, 460, 80, "suelo"), (620, 640, 340, 80, "suelo"),
        (1120, 640, 260, 80, "suelo"), (1540, 640, 380, 80, "suelo"),
        (2080, 640, 300, 80, "suelo"), (2540, 640, 280, 80, "suelo"),
        (2980, 640, 220, 80, "suelo"),
        (240, 512, 128, 16, "plat"), (520, 440, 128, 16, "plat"),
        (760, 368, 160, 16, "plat"), (1030, 440, 128, 16, "plat"),
        (1330, 512, 128, 16, "plat"), (1640, 440, 160, 16, "plat"),
        (1930, 368, 128, 16, "plat"), (2240, 440, 160, 16, "plat"),
        (2520, 512, 128, 16, "plat"), (2800, 440, 160, 16, "plat"),
        (3040, 368, 128, 16, "plat"),
    ],
    spikes=[(660, 624, 128), (1150, 624, 128), (1600, 624, 160),
            (2120, 624, 128), (2580, 624, 128), (380, 624, 64)],
    enemies=[(260, 608, 40, 420, 120, 80), (700, 608, 640, 920, 120, 80),
             (1200, 608, 1140, 1350, 120, 85), (1620, 608, 1560, 1890, 120, 85),
             (2140, 608, 2100, 2350, 120, 85), (2600, 608, 2560, 2790, 120, 85),
             (3060, 608, 3000, 3160, 120, 85),
             (790, 336, 770, 890, 120, 60), (1960, 336, 1940, 2030, 120, 60)],
    coins=[(140, 590, False), (280, 460, False), (560, 388, False),
           (700, 560, True), (800, 316, False), (1070, 388, False),
           (1300, 460, False), (1450, 560, True), (1690, 388, False),
           (1970, 316, False), (2180, 560, True), (2290, 388, False),
           (2570, 460, False), (2850, 388, False), (3080, 316, True),
           (2440, 560, False)],
    door=(3120, 576),
    decor=[150, 660, 1150, 1600, 2150, 2600, 3050])

def build_level(lv, next_label):
    objects = [
        sprite("Fondo", [("", [lv.bg], 1, True)]),
        sprite("Suelo", [("", ["suelo.png"], 1, True)], [platform_beh()]),
        sprite("Plataforma", [("", ["plataforma.png"], 1, True)], [platform_beh()]),
        sprite("Pinchos", [("", ["pinchos.png"], 1, True)]),
        sprite("Moneda", [("",
                           ["moneda_0.png", "moneda_1.png", "moneda_2.png", "moneda_3.png"],
                           0.12, True)]),
        sprite("Enemigo", [("", ["enemigo.png"], 1, True)]),
        sprite("Puerta", [("", ["puerta.png"], 1, True)]),
        sprite("Golpe", [("", ["golpe.png"], 0.1, False)]),
        sprite("Huesos", [("", ["huesos.png"], 1, True)]),
        sprite("Player",
               [("Idle", ["perro_0.png"], 0.15, True),
                ("Run", ["perro_0.png", "perro_1.png", "perro_2.png",
                         "perro_3.png", "perro_4.png", "perro_5.png"], 0.09, True),
                ("Jump", ["perro_4.png"], 0.1, False)],
               [platformer_beh()]),
    ] + hud_objects(lv.label)

    instances = [
        inst("Fondo", 0, 0, 1280, 720, z=0),
        inst("Player", lv.spawn[0], lv.spawn[1], z=30,
             ivars=[{"name": "Anim", "type": "number", "value": 0}]),
    ]
    for (x, y, w, h, tipo) in lv.platforms:
        instances.append(inst("Suelo" if tipo == "suelo" else "Plataforma",
                              x, y, w, h, z=10))
    for (x, y, w) in lv.spikes:
        instances.append(inst("Pinchos", x, y, w, 16, z=11))
    for i, (x, y, pl, pr, life, spd) in enumerate(lv.enemies):
        instances.append(inst("Enemigo", x, y, z=20, ivars=[
            {"name": "Life", "type": "number", "value": life},
            {"name": "PatrolL", "type": "number", "value": pl},
            {"name": "PatrolR", "type": "number", "value": pr},
            {"name": "PatrolSpd", "type": "number", "value": spd},
            {"name": "Dir", "type": "number", "value": 1}]))
    for (x, y, grande) in lv.coins:
        instances.append(inst("Moneda", x, y,
                              32 if grande else 16, 32 if grande else 16, z=15))
    instances.append(inst("Puerta", lv.door[0], lv.door[1], z=12))
    for hx in lv.decor:
        instances.append(inst("Huesos", hx, 626, z=9))
    instances += hud_instances()

    scene_vars = [
        {"name": "spawnX", "type": "number", "value": lv.spawn[0]},
        {"name": "spawnY", "type": "number", "value": lv.spawn[1]},
        {"name": "camR", "type": "number", "value": lv.width},
        {"name": "fallLimit", "type": "number", "value": lv.fall_limit},
        {"name": "iFrames", "type": "number", "value": 0},
        {"name": "face", "type": "number", "value": 1},
    ]

    init_event = STD([C("SceneJustBegins", "")], [
        num_act("iFrames", "=", "0"),
        num_act("face", "=", "1"),
        A("ResetTimer", "", q("GolpeT")),
        A("PlatformBehavior::MaxSpeed", "Player", "PlatformerObject", "=",
          "320 + 60 * GlobalVariable(gComVel)"),
        A("PlatformBehavior::JumpSpeed", "Player", "PlatformerObject", "=",
          "780 + 90 * GlobalVariable(gComSalto)"),
        set_text("TextoVida",
                 '"VIDA " + ToString(GlobalVariable(gSalud)) + "/" + ToString(GlobalVariable(gSaludMax))'),
        set_text("TextoMonedas", '"MONEDAS: " + ToString(GlobalVariable(gMonedas))'),
        set_bar_width("242 * GlobalVariable(gSalud) / GlobalVariable(gSaludMax)"),
    ])

    # transicion: al terminar la etapa se incrementa gEtapa en el evento de la
    # puerta; aqui se salta a la escena que corresponde
    trans = []
    if next_label:
        trans.append(STD([num_cond("gEtapa", "=", str(int(lv.name[-1]) + 1))],
                         [scene_change(next_label)]))
    death = [STD([num_cond("gSalud", "<=", "0")],
                 [play("muerte.wav"), scene_change("Game Over")])]

    events = [init_event] + hud_events() + player_events() + patrol_events() \
        + combat_events() + trans + death

    return layout(lv.name, objects, instances, events, scene_vars)

# =====================================================================
# Escena: Menu
# =====================================================================
def build_menu():
    objects = [
        sprite("Fondo", [("", ["menu_bg.png"], 1, True)]),
        text_obj("Titulo", "DOGSSOULS", 72, (235, 200, 120), "center"),
        text_obj("Subtitulo", "La Marcha de los Camidos", 26, (220, 220, 230), "center"),
        text_obj("Historia",
                 "Un perro sin amo atraviesa criptas, fosos y atalayas.\n"
                 "Cada moneda cuenta. Cada golpe duele.",
                 18, (200, 204, 216), "center"),
        text_obj("Controles",
                 "FLECHAS / A D  MOVER      ESPACIO / W  SALTAR      F  ATACAR\n"
                 "E  ABRIR TIENDA      1 - 5  COMPRAR      ESC  VOLVER",
                 15, (178, 184, 200), "center"),
        text_obj("Dificultad",
                 "Dificultad inicial estilo Demon's Souls en 2D: los enemigos golpean fuerte.",
                 15, (235, 150, 130), "center"),
        text_obj("Empezar", "PULSA ENTER PARA JUGAR", 24, (255, 211, 77), "center"),
    ]
    instances = [
        inst("Fondo", 0, 0, 1280, 720, z=0),
        inst("Titulo", 240, 96, layer="UI", z=500),
        inst("Subtitulo", 240, 196, layer="UI", z=500),
        inst("Historia", 240, 300, layer="UI", z=500),
        inst("Controles", 240, 430, layer="UI", z=500),
        inst("Dificultad", 240, 530, layer="UI", z=500),
        inst("Empezar", 240, 620, layer="UI", z=500),
    ]
    start = STD([key_just("Return")], [
        num_act("gSalud", "=", "100"), num_act("gSaludMax", "=", "100"),
        num_act("gMonedas", "=", "0"), num_act("gEtapa", "=", "1"),
        num_act("gDanio", "=", "25"),
        num_act("gComVida", "=", "0"), num_act("gComDanio", "=", "0"),
        num_act("gComVel", "=", "0"), num_act("gComSalto", "=", "0"),
        scene_change("Nivel 1")])
    return layout("Menu", objects, instances, [start])

# =====================================================================
# Escena: Tienda
# =====================================================================
def build_tienda():
    objects = [
        sprite("Fondo", [("", ["fondo_tienda.png"], 1, True)]),
        sprite("Mercader", [("", ["mercader.png"], 1, True)]),
        text_obj("Titulo", "TIENDA DE ALMAS", 40, (255, 211, 77), "center"),
        text_obj("Item1", "1 · VITALIDAD      +25 VIDA MAXIMA     40 MONEDAS   (x3)", 20, (230, 230, 240)),
        text_obj("Item2", "2 · FUERZA         +10 DE DANIO        50 MONEDAS   (x3)", 20, (230, 230, 240)),
        text_obj("Item3", "3 · ZANCADA        +60 VELOCIDAD       45 MONEDAS   (x2)", 20, (230, 230, 240)),
        text_obj("Item4", "4 · SALTO          +90 DE SALTO        45 MONEDAS   (x2)", 20, (230, 230, 240)),
        text_obj("Item5", "5 · POCION         CURA AL MAXIMO      20 MONEDAS", 20, (230, 230, 240)),
        text_obj("TextoMonedas", "MONEDAS: 0", 22, (255, 211, 77)),
        text_obj("TextoMsg", "", 22, (140, 255, 160), "center"),
        text_obj("Volver", "ESC  ·  VOLVER A LA ETAPA", 18, (178, 184, 200), "center"),
        text_obj("Aviso", "Las mejoras se conservan aunque caigas.", 15, (200, 160, 150), "center"),
    ]
    instances = [
        inst("Fondo", 0, 0, 1280, 720, z=0),
        inst("Mercader", 92, 480, 192, 192, z=5),
        inst("Titulo", 240, 48, layer="UI", z=500),
        inst("Item1", 360, 200, layer="UI", z=500),
        inst("Item2", 360, 254, layer="UI", z=500),
        inst("Item3", 360, 308, layer="UI", z=500),
        inst("Item4", 360, 362, layer="UI", z=500),
        inst("Item5", 360, 416, layer="UI", z=500),
        inst("TextoMonedas", 360, 120, layer="UI", z=500),
        inst("TextoMsg", 360, 520, layer="UI", z=500),
        inst("Volver", 400, 616, layer="UI", z=500),
        inst("Aviso", 360, 664, layer="UI", z=500),
    ]
    scene_vars = [{"name": "msgT", "type": "number", "value": 0}]

    ev = []
    ev.append(STD([C("SceneJustBegins", "")], [
        set_text("TextoMonedas", '"MONEDAS: " + ToString(GlobalVariable(gMonedas))'),
        set_text("TextoMsg", '""'),
        num_act("msgT", "=", "0")]))

    def buy(key, price, stock_cond, stock_max, extra, msg):
        conds = [key_just(key), num_cond("gMonedas", ">=", str(price))] + stock_cond
        actions = [num_act("gMonedas", "-", str(price))]
        actions += extra
        actions += [play("compra.wav"), set_text("TextoMsg", msg), num_act("msgT", "=", "1.6")]
        return STD(conds, actions)

    def fail_money(key, price):
        return STD([key_just(key), num_cond("gMonedas", "<", str(price))],
                   [set_text("TextoMsg", '"MONEDAS INSUFICIENTES"'), num_act("msgT", "=", "1.6")])

    def fail_stock(key, price, stock_cond, msg):
        return STD([key_just(key), num_cond("gMonedas", ">=", str(price))] + stock_cond,
                   [set_text("TextoMsg", msg), num_act("msgT", "=", "1.6")])

    ev.append(GROUP("Compras", [
        COMMENT("1 Vitalidad: +25 de vida maxima (maximo 3)"),
        buy("Num1", 40, [num_cond("gComVida", "<", "3")], 3,
            [num_act("gComVida", "+", "1"), num_act("gSaludMax", "+", "25"),
             num_act("gSalud", "=", "GlobalVariable(gSaludMax)")],
            '"VITALIDAD MEJORADA (MAX " + ToString(GlobalVariable(gComVida)) + "/3)"'),
        fail_money("Num1", 40),
        fail_stock("Num1", 40, [num_cond("gComVida", ">=", "3")], '"VITALIDAD AL MAXIMO"'),
        COMMENT("2 Fuerza: +10 de dano (maximo 3)"),
        buy("Num2", 50, [num_cond("gComDanio", "<", "3")], 3,
            [num_act("gComDanio", "+", "1"), num_act("gDanio", "+", "10")],
            '"FUERZA MEJORADA: " + ToString(GlobalVariable(gDanio)) + " DE DANIO"'),
        fail_money("Num2", 50),
        fail_stock("Num2", 50, [num_cond("gComDanio", ">=", "3")], '"FUERZA AL MAXIMO"'),
        COMMENT("3 Zancada: +60 de velocidad (maximo 2)"),
        buy("Num3", 45, [num_cond("gComVel", "<", "2")], 2,
            [num_act("gComVel", "+", "1")],
            '"ZANCADA MEJORADA (MAX " + ToString(GlobalVariable(gComVel)) + "/2)"'),
        fail_money("Num3", 45),
        fail_stock("Num3", 45, [num_cond("gComVel", ">=", "2")], '"ZANCADA AL MAXIMO"'),
        COMMENT("4 Salto: +90 de salto (maximo 2)"),
        buy("Num4", 45, [num_cond("gComSalto", "<", "2")], 2,
            [num_act("gComSalto", "+", "1")],
            '"SALTO MEJORADO (MAX " + ToString(GlobalVariable(gComSalto)) + "/2)"'),
        fail_money("Num4", 45),
        fail_stock("Num4", 45, [num_cond("gComSalto", ">=", "2")], '"SALTO AL MAXIMO"'),
        COMMENT("5 Pocion: cura la vida al maximo"),
        buy("Num5", 20, [num_cond("gSalud", "<", "GlobalVariable(gSaludMax)")], None,
            [num_act("gSalud", "=", "GlobalVariable(gSaludMax)")],
            '"POCION BEBIDA: VIDA AL MAXIMO"'),
        fail_money("Num5", 20),
        fail_stock("Num5", 20, [num_cond("gSalud", ">=", "GlobalVariable(gSaludMax)")],
                   '"YA ESTAS EN PLENITUD"'),
    ], color=(140, 230, 150)))

    ev.append(GROUP("Mensajes", [
        STD([num_cond("msgT", ">", "0")], [num_act("msgT", "-", "TimeDelta()")]),
        STD([num_cond("msgT", "<=", "0")], [set_text("TextoMsg", '""')]),
        STD([], [set_text("TextoMonedas", '"MONEDAS: " + ToString(GlobalVariable(gMonedas))')]),
    ], color=(200, 200, 120)))

    ev.append(GROUP("Volver a la etapa", [
        STD([key_just("Escape"), num_cond("gEtapa", "=", "1")], [scene_change("Nivel 1")]),
        STD([key_just("Escape"), num_cond("gEtapa", "=", "2")], [scene_change("Nivel 2")]),
        STD([key_just("Escape"), num_cond("gEtapa", "=", "3")], [scene_change("Nivel 3")]),
    ], color=(180, 160, 255)))

    return layout("Tienda", objects, instances, ev, scene_vars)

# =====================================================================
# Escena: Game Over
# =====================================================================
def build_gameover():
    objects = [
        sprite("Fondo", [("", ["fondo3.png"], 1, True)]),
        text_obj("Titulo", "HAS CAIDO", 76, (200, 40, 40), "center"),
        text_obj("Texto",
                 "Pierdes el 25% de tus monedas.\n"
                 "Tus mejoras se conservan: la tienda te espera.",
                 20, (225, 225, 235), "center"),
        text_obj("Reintentar", "PULSA ENTER PARA REINTENTAR", 24, (255, 211, 77), "center"),
    ]
    instances = [
        inst("Fondo", 0, 0, 1280, 720, z=0),
        inst("Titulo", 240, 200, layer="UI", z=500),
        inst("Texto", 240, 330, layer="UI", z=500),
        inst("Reintentar", 240, 470, layer="UI", z=500),
    ]
    ev = [
        STD([key_just("Return")], [
            num_act("gMonedas", "-", "floor(GlobalVariable(gMonedas) / 4)"),
            num_act("gSalud", "=", "GlobalVariable(gSaludMax)")],
            sub=[STD([num_cond("gEtapa", "=", "1")], [scene_change("Nivel 1")]),
                 STD([num_cond("gEtapa", "=", "2")], [scene_change("Nivel 2")]),
                 STD([num_cond("gEtapa", "=", "3")], [scene_change("Nivel 3")])])]
    return layout("Game Over", objects, instances, ev)

# =====================================================================
# Escena: Victoria
# =====================================================================
def build_victoria():
    objects = [
        sprite("Fondo", [("", ["menu_bg.png"], 1, True)]),
        text_obj("Titulo", "VICTORIA", 76, (255, 211, 77), "center"),
        text_obj("Texto",
                 "Has purgado las tres etapas.\n"
                 "Los ecos del vacio callan ante la marcha del perro.",
                 20, (225, 225, 235), "center"),
        text_obj("Monedas", "MONEDAS FINALES: 0", 24, (255, 211, 77), "center"),
        text_obj("Volver", "PULSA ENTER PARA VOLVER AL MENU", 22, (200, 204, 216), "center"),
    ]
    instances = [
        inst("Fondo", 0, 0, 1280, 720, z=0),
        inst("Titulo", 240, 170, layer="UI", z=500),
        inst("Texto", 240, 300, layer="UI", z=500),
        inst("Monedas", 240, 420, layer="UI", z=500),
        inst("Volver", 240, 540, layer="UI", z=500),
    ]
    ev = [
        STD([C("SceneJustBegins", "")],
            [set_text("Monedas", '"MONEDAS FINALES: " + ToString(GlobalVariable(gMonedas))')]),
        STD([key_just("Return")], [scene_change("Menu")]),
    ]
    return layout("Victoria", objects, instances, ev)

# =====================================================================
# Ensamblado del proyecto
# =====================================================================
def build_project():
    globals_ = [
        {"name": "gSalud", "type": "number", "value": 100},
        {"name": "gSaludMax", "type": "number", "value": 100},
        {"name": "gMonedas", "type": "number", "value": 0},
        {"name": "gEtapa", "type": "number", "value": 1},
        {"name": "gDanio", "type": "number", "value": 25},
        {"name": "gComVida", "type": "number", "value": 0},
        {"name": "gComDanio", "type": "number", "value": 0},
        {"name": "gComVel", "type": "number", "value": 0},
        {"name": "gComSalto", "type": "number", "value": 0},
    ]

    resources = []
    for f in sorted(os.listdir(ASSETS_DIR)):
        if f.endswith(".png"):
            resources.append({"file": "assets/" + f, "kind": "image",
                              "metadata": "", "name": "assets/" + f,
                              "smoothed": False, "userAdded": False})
        elif f.endswith(".wav"):
            resources.append({"file": "assets/" + f, "kind": "audio",
                              "metadata": "", "name": "assets/" + f,
                              "preloadAsMusic": False, "preloadAsSound": False,
                              "preloadInCache": False, "userAdded": False})

    layouts = [
        build_menu(),
        build_level(L1, "Nivel 2"),
        build_level(L2, "Nivel 3"),
        build_level(L3, "Victoria"),
        build_tienda(),
        build_gameover(),
        build_victoria(),
    ]

    props = {
        "adaptGameResolutionAtRuntime": True, "antialiasingMode": "MSAA",
        "antialisingEnabledOnMobile": False, "folderProject": False,
        "orientation": "landscape", "packageName": "com.arcaneproyecto.dogssouls",
        "pixelsRounding": True, "projectUuid": str(uuid.uuid4()),
        "scaleMode": "nearest", "sizeOnStartupMode": "scaleOuter",
        "templateSlug": "", "version": "1.0.0", "name": "Dogssouls",
        "description": "Plataformas 2D estilo souls-like con un perro: etapas, "
                       "barra de vida, monedas y tienda de potenciadores.",
        "author": "arcaneproyecto-byte", "windowWidth": 1280, "windowHeight": 720,
        "latestCompilationDirectory": "", "maxFPS": 60, "minFPS": 20,
        "verticalSync": False,
        "platformSpecificAssets": {
            "android-icon-144": "", "android-icon-192": "", "android-icon-36": "",
            "android-icon-48": "", "android-icon-72": "", "android-icon-96": "",
            "android-windowSplashScreenAnimatedIcon": "", "desktop-icon-512": "",
            "ios-icon-100": "", "ios-icon-1024": "", "ios-icon-114": "",
            "ios-icon-120": "", "ios-icon-144": "", "ios-icon-152": "",
            "ios-icon-167": "", "ios-icon-180": "", "ios-icon-20": "",
            "ios-icon-29": "", "ios-icon-40": "", "ios-icon-50": "",
            "ios-icon-57": "", "ios-icon-58": "", "ios-icon-60": "",
            "ios-icon-72": "", "ios-icon-76": "", "ios-icon-80": "",
            "ios-icon-87": ""},
        "loadingScreen": {
            "backgroundColor": 0, "backgroundFadeInDuration": 0.2,
            "backgroundImageResourceName": "", "gdevelopLogoStyle": "light",
            "logoAndProgressFadeInDuration": 0.2, "logoAndProgressLogoFadeInDelay": 0,
            "minDuration": 1.5, "progressBarColor": 16777215,
            "progressBarHeight": 20, "progressBarMaxWidth": 200,
            "progressBarMinWidth": 40, "progressBarWidthPercent": 30,
            "showGDevelopSplash": True, "showProgressBar": True},
        "watermark": {"placement": "bottom-left", "showWatermark": True},
        "authorIds": [], "authorUsernames": [], "categories": [],
        "playableDevices": [], "extensionProperties": [],
        "platforms": [{"name": "GDevelop JS platform"}],
        "currentPlatform": "GDevelop JS platform",
    }

    project = {
        "firstLayout": "Menu",
        "gdVersion": {"build": 268, "major": 5, "minor": 6, "revision": 0},
        "properties": props,
        "resources": {"resources": resources},
        "objects": [],
        "objectsFolderStructure": {"folderName": "__ROOT", "children": []},
        "objectsGroups": [],
        "variables": globals_,
        "layouts": layouts,
        "externalEvents": [],
        "eventsFunctionsExtensions": [],
        "externalLayouts": [],
    }
    return project

if __name__ == "__main__":
    project = build_project()
    out = os.path.join(ROOT, "game.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(project, f, ensure_ascii=False, indent=1)
    print("Escrito", out)
    print("Escenas:", [l["name"] for l in project["layouts"]])
    print("Recursos:", len(project["resources"]["resources"]))
    total_events = sum(len(l["events"]) for l in project["layouts"])
    print("Eventos raiz:", total_events)