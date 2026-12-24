# Dogssouls

**La Marcha de los Caídos** — juego de plataformas 2D estilo souls-like
(Demon's Souls / Elden Ring en 2D) protagonizado por un perro, hecho para
**GDevelop 5**.

![Dogssouls](assets/menu_bg.png)

## Características

- 🐕 **Perro con animaciones** (hoja de sprites de6 frames: reposo, carrera, salto)
- ❤️ **Barra de vida** con frames de invencibilidad y retroceso al recibir daño
- 🪙 **Monedas en el mapa** → abren la **tienda de potenciadores** con la tecla `E`
- 🛒 **Tienda**: Vitalidad, Fuerza, Zancada, Salto y Poción (stock limitado)
- 🏰 **3 etapas** con dificultad creciente: *La Cripta*, *El Foso*, *La Atalaya*
- ⚔️ **Combate**: ataque con `F`, enemigos con patrulla y vida, pinchos y precipicios
- 🎁 **Bonus por nivel**: 50 monedas × etapa + curación al completar cada etapa
- 💀 **Almas-like**: al morir pierdes el 25% de las monedas, conservas mejoras

## Cómo ejecutarlo en GDevelop 5

1. Descarga e instala [GDevelop 5](https://gdevelop.io/) (gratis).
2. Abre el archivo **`game.json`** de este repositorio (o descomprime
   **`Dogssouls_GDevelop5.zip`** y abre `Dogssouls/game.json`).
3. Pulsa **Vista previa** (▶ o `F4`) para jugar.

> El ZIP `Dogssouls_GDevelop5.zip` contiene el proyecto completo
> (game.json + assets + instrucciones) listo para abrir en GDevelop 5.

## Demo HTML5 (sin GDevelop)

También incluye una demo jugable en el navegador con la misma jugabilidad:

```bash
python3 -m http.server 8080
# abre http://localhost:8080/
```

Archivos: `index.html` + `game.js` + `assets/`.

## Controles

| Tecla | Acción |
|---|---|
| ← → / A D | moverse |
| Espacio / W / ↑ | saltar |
| F | atacar |
| E | abrir tienda |
| 1–5 | comprar en la tienda |
| Esc | volver de la tienda |
| Enter | menú / reintentar / victoria |

## Estructura

```
game.json              Proyecto GDevelop 5 (7 escenas, objetos y eventos)
assets/                Sprites PNG, fondos y efectos de sonido WAV
index.html / game.js   Demo HTML5 jugable
build/                 Generadores (assets, proyecto GDevelop) y tests
Dogssouls_GDevelop5.zip  Proyecto empaquetado para GDevelop 5
```

## Reconstruir

```bash
python3 build/gen_assets.py        # regenera sprites, fondos y SFX
python3 build/build_gdproject.py   # regenera game.json
node build/smoke_test.js           # test de la demo HTML5
```

Hecho con ❤️ para GDevelop 5 · `arcaneproyecto-byte`
