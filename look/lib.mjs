// What the tools here share: PNG files, the original's pictures, and a page that draws ours as tet-web does.

import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { crc32, deflateSync, inflateSync } from "node:zlib";

const { chromium } = createRequire(import.meta.url)("playwright");

export const HERE = new URL("./", import.meta.url).pathname;
export const SITE = new URL("../../tet-web/page/", import.meta.url).pathname;       // beside this repository

/** NAME: { path, type, cell: [width, height], cells: [across, down], shown }, by index.py. */
export const index = JSON.parse(readFileSync(HERE + "index.json", "utf8"));

/** The cells in the picture of a button are its states. Other pictures have parts, or are one. */
export const STATES = ["normal", "disabled", "hover", "pressed",
    "checked", "checked disabled", "checked hover", "checked pressed"];
export const isButton = (name) => /Button|Radio|CheckBox/.test(index[name].type);


// ---- PNG files of 8 bits. Colours are numbers that are multiplied by their alpha already.

const BEGIN = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

export function readPng(data) {
    const packed = [];
    let width, height, channels;
    for (let at = BEGIN.length; at < data.length;) {
        const size = data.readUInt32BE(at), type = data.toString("latin1", at + 4, at + 8);
        const body = data.subarray(at + 8, at + 8 + size);
        if (type === "IDAT") packed.push(body);
        if (type === "IHDR") {
            [width, height] = [body.readUInt32BE(0), body.readUInt32BE(4)];
            channels = body[9] === 6 ? 4 : 3;
        }
        at += size + 12;
    }
    const bytes = unfilter(inflateSync(Buffer.concat(packed)), width * channels, height, channels);
    const rgba = new Float32Array(width * height * 4);
    for (let from = 0, to = 0; from < bytes.length; from += channels, to += 4) {
        const alpha = channels === 4 ? bytes[from + 3] : 255;
        for (let c = 0; c < 3; c++) rgba[to + c] = bytes[from + c] * alpha / 255;
        rgba[to + 3] = alpha;
    }
    return { width, height, rgba };
}

/** Each row begins with the number of its filter. Its bytes are differences from a guess. */
function unfilter(raw, row, height, channels) {
    const out = new Uint8Array(row * height);
    for (let y = 0; y < height; y++) {
        const filter = raw[y * (row + 1)], from = y * (row + 1) + 1, to = y * row;
        for (let x = 0; x < row; x++) {
            const left = x >= channels ? out[to + x - channels] : 0;
            const up = y ? out[to + x - row] : 0;
            const corner = x >= channels && y ? out[to + x - row - channels] : 0;
            out[to + x] = raw[from + x] + guess(filter, left, up, corner);
        }
    }
    return out;
}

function guess(filter, left, up, corner) {
    if (filter === 1) return left;
    if (filter === 2) return up;
    if (filter === 3) return left + up >> 1;
    if (filter !== 4) return 0;
    const [toLeft, toUp, toCorner] = [up - corner, left - corner, left + up - 2 * corner].map(Math.abs);
    if (toLeft <= toUp && toLeft <= toCorner) return left;
    return toUp <= toCorner ? up : corner;
}

export function writePng(path, width, height, rgb) {
    const rows = Buffer.alloc((width * 3 + 1) * height);
    for (let y = 0; y < height; y++)
        rows.set(rgb.subarray(y * width * 3, (y + 1) * width * 3), y * (width * 3 + 1) + 1);
    const head = Buffer.alloc(13);
    head.writeUInt32BE(width, 0);
    head.writeUInt32BE(height, 4);
    head.set([8, 2], 8);                        // bits, RGB
    writeFileSync(path, Buffer.concat([
        BEGIN, chunk("IHDR", head), chunk("IDAT", deflateSync(rows, { level: 1 })), chunk("IEND", Buffer.alloc(0))]));
}

function chunk(type, body) {
    const size = Buffer.alloc(4), named = Buffer.concat([Buffer.from(type, "latin1"), body]), sum = Buffer.alloc(4);
    size.writeUInt32BE(body.length);
    sum.writeUInt32BE(crc32(named));
    return Buffer.concat([size, named, sum]);
}

function cut({ width: whole, rgba }, left, top, width, height) {
    const out = new Float32Array(width * height * 4);
    for (let y = 0; y < height; y++) {
        const from = ((top + y) * whole + left) * 4;
        out.set(rgba.subarray(from, from + width * 4), y * width * 4);
    }
    return { width, height, rgba: out };
}


// ---- The original's pictures, and what tet-web draws instead

const pictures = {};

/** The original's picture of a state of a button, or of a part. */
export function original(name, state) {
    const picture = pictures[name] ??= readPng(readFileSync(`${HERE}orig/${name}.png`));
    const { cell: [width, height], cells: [across] } = index[name];
    return cut(picture, state % across * width, Math.floor(state / across) * height, width, height);
}

/** The element that tet-web makes of a picture (its src/draw.js), with the words that are written on it. */
export function element(name, state, words = []) {
    const [width, height] = index[name].cell;
    const spans = words.map(([all, x, y, kind = "", w, h, left = x, top = y]) => {
        const text = all.includes("|") ? all.split("|")[state] ?? "" : all;
        const piece = w ? `;width:${w}px;height:${h}px;--x:${left}px;--y:${top}px` : "";
        const place = `left:${x}px;top:${y}px${piece}`;
        return `<span class="word ${kind}" data-words="${text}" style="${place}">${text}</span>`;
    }).join("");
    const style = `width:${width}px;height:${height}px;--picture:url(/orig/${name}.png)`;
    if (!isButton(name))
        return `<div class="drawn ${name}" data-part="${state}" style="${style};--part:${state}">${spans}</div>`;
    const classes = `${state >= 4 ? "checked " : ""}${["", "is-disabled", "is-hover", "is-hover is-active"][state % 4]}`;
    return `<button class="drawn ${name} ${classes}" style="${style};--width:${width}px">${spans}</button>`;
}

/** The style sheets and words of a folder with a look.css and a words.js, or of tet-web: "site". */
export async function drawings(folder) {
    const site = folder === "site", words = site ? SITE + "src/words.js" : resolve(folder, "words.js");
    return {
        sheets: site ? readFileSync(SITE + "index.html", "utf8").match(/<link rel="stylesheet"[^>]*>/g).join("")
            : '<link rel="stylesheet" href="/src/style.css"><link rel="stylesheet" href="/folder/look.css">',
        words: existsSync(words) ? (await import(words)).WORDS : {},
    };
}


// ---- A page that has tet-web's files, the folder's and the original's

const WIDE = 1600, GAP = 6;

/** A browser. In its style sheets classes stand for the states, .is-hover for :hover, so that a tool can set them. */
export async function open(folder) {
    const browser = await chromium.launch();
    const page = await browser.newPage({ viewport: { width: WIDE, height: 1200 } });
    await page.route("http://look.test/**", (route) => {
        const path = new URL(route.request().url()).pathname;
        if (path === "/") return route.fulfill({ contentType: "text/html", body: "" });
        const file = path.startsWith("/orig/") ? HERE + path
            : path.startsWith("/folder/") ? resolve(folder, path.slice("/folder/".length)) : SITE + path;
        if (!existsSync(file)) return route.fulfill({ status: 404 });
        if (!file.endsWith(".css")) return route.fulfill({ path: file });
        const css = readFileSync(file, "utf8").replaceAll(/:(hover|active|disabled)\b/g, ".is-$1");
        return route.fulfill({ contentType: "text/css", body: css });
    });
    await page.goto("http://look.test/");
    return { browser, page };
}

/** Draws elements ({ name, html }) in rows and gives the picture of each. */
export async function draw(page, sheets, elements) {
    let x = GAP, y = GAP, tallest = 0;
    const places = elements.map(({ name }) => {
        const [width, height] = index[name].cell;
        if (x + width + GAP > WIDE) [x, y, tallest] = [GAP, y + tallest + GAP, 0];
        const place = [x, y, width, height];
        x += width + GAP;
        tallest = Math.max(tallest, height);
        return place;
    });
    const height = y + tallest + GAP;
    await page.setViewportSize({ width: WIDE, height: Math.max(1200, height) });
    await page.setContent(`<!doctype html>${sheets}<style>
        :root, body { background: none; place-content: start; } #game { width: ${WIDE}px; height: ${height}px; }
        </style><div id="game">${elements.map(({ html }, i) => {
            const [left, top, w, h] = places[i];
            return `<div style="left:${left}px;top:${top}px;width:${w}px;height:${h}px">${html}</div>`;
        }).join("")}</div>`);
    await page.evaluate(() => document.fonts.ready);
    const shot = readPng(await page.screenshot({
        omitBackground: true, animations: "disabled", clip: { x: 0, y: 0, width: WIDE, height } }));
    return places.map((place) => cut(shot, ...place));
}
