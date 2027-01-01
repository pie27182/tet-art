// node look/check.mjs FOLDER NAME[:STATE,STATE] ...: how far drawings are from the original's pictures.
//
// FOLDER has a look.css and a words.js; or it is "site", for what tet-web has now. Says the distance in numbers, and
// writes FOLDER/check/NAME.png: original | drawn | difference x 6, a row for each state.

import { mkdirSync } from "node:fs";
import { resolve } from "node:path";

import { draw, drawings, element, HERE, index, isButton, open, original, STATES, writePng } from "./lib.mjs";

const GROUND = [90, 109, 140];                  // what shows through, in the pictures that it writes

const [folder, ...asked] = process.argv.slice(2);
const { sheets, words } = await drawings(folder);
const drawn = [];
for (const each of asked) {
    const [name, states] = each.split(":");
    if (!index[name]) {
        console.log(`${name}: no such picture`);
        continue;
    }
    const [across, down] = index[name].cells;
    for (const state of states?.split(",").map(Number) ?? Array(across * down).keys())
        drawn.push({ name, state, html: element(name, state, words[name]) });
}

const { browser, page } = await open(folder);
const pictures = await draw(page, sheets, drawn);
const boxes = await page.evaluate(wordsOfEach);
await browser.close();

const out = folder === "site" ? HERE + "site/check" : resolve(folder, "check");
mkdirSync(out, { recursive: true });
drawn.forEach((one, i) => {
    const ours = pictures[i], theirs = original(one.name, one.state);
    Object.assign(one, { ours, theirs, found: compare(theirs, ours, boxes[i]) });
    console.log(`${one.name} ${isButton(one.name) ? STATES[one.state] : "part " + one.state}: ${report(one.found)}`);
});
for (const [name, rows] of Map.groupBy(drawn, ({ name }) => name)) paint(`${out}/${name}.png`, rows);


/** In the page: where the words of each element are, and a little more. */
function wordsOfEach() {
    return [...document.querySelectorAll("#game > div")].map((holder) => {
        const { left, top } = holder.getBoundingClientRect();
        return [...holder.querySelectorAll("span")].map((span) => {
            const box = span.getBoundingClientRect();
            return [box.left - left - 3, box.top - top - 2, box.right - left + 3, box.bottom - top + 3];
        });
    });
}

/** Differences of each pixel, by its worst channel. Those under words are counted apart: letters are never the same. */
function compare(theirs, ours, boxes) {
    const { width, height } = theirs, differences = new Float32Array(width * height);
    const rows = new Float64Array(height), columns = new Float64Array(width);
    const ground = { pixels: 0, sum: 0, over8: 0, over24: 0 }, under = { pixels: 0, sum: 0 };
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
        const at = y * width + x;
        let worst = 0;
        for (let c = at * 4; c < at * 4 + 4; c++) worst = Math.max(worst, Math.abs(theirs.rgba[c] - ours.rgba[c]));
        differences[at] = worst;
        if (boxes.some(([left, top, right, bottom]) => x >= left && x < right && y >= top && y < bottom)) {
            under.pixels++;
            under.sum += worst;
            continue;
        }
        ground.pixels++;
        ground.sum += worst;
        ground.over8 += worst > 8;
        ground.over24 += worst > 24;
        rows[y] += worst / width;
        columns[x] += worst / height;
    }
    return { differences, rows, columns, ground, under };
}

function report({ rows, columns, ground, under }) {
    const mean = ground.sum / ground.pixels, percent = (count) => (100 * count / ground.pixels).toFixed(1) + "%";
    const worst = (list) => [...list].map((value, place) => ({ value, place })).filter(({ value }) => value > 2.5)
        .sort((a, b) => b.value - a.value).slice(0, 6)
        .map(({ value, place }) => `${place}(${value.toFixed(0)})`).join(" ");
    return `ground mean ${mean.toFixed(2)}, over 8: ${percent(ground.over8)}, over 24: ${percent(ground.over24)}`
        + (under.pixels ? ` | words mean ${(under.sum / under.pixels).toFixed(0)}` : "")
        + (mean <= 1.5 && ground.over24 / ground.pixels <= .005 ? "  GOOD"
            : `  worst rows ${worst(rows)} columns ${worst(columns)}`);
}

function paint(path, rows) {
    const { width, height } = rows[0].theirs;
    const zoom = width <= 130 ? 4 : width <= 230 ? 3 : width <= 420 ? 2 : 1;
    const wide = width * zoom + 8, high = height * zoom + 8;
    const rgb = new Uint8Array(3 * wide * high * rows.length * 3).fill(28);
    const over = ({ rgba }, at) => GROUND.map((back, c) => rgba[at + c] + back * (1 - rgba[at + 3] / 255));
    rows.forEach(({ theirs, ours, found }, row) => {
        for (let at = 0; at < width * height; at++) {
            const left = at % width * zoom + 4, top = row * high + Math.floor(at / width) * zoom + 4;
            const difference = Math.min(255, 6 * found.differences[at]);
            const colours = [over(theirs, at * 4), over(ours, at * 4), [difference, difference, difference]];
            colours.forEach((colour, column) => {
                for (let y = top; y < top + zoom; y++) for (let x = left; x < left + zoom; x++)
                    rgb.set(colour, (y * 3 * wide + column * wide + x) * 3);
            });
        }
    });
    writePng(path, 3 * wide, high * rows.length, rgb);
}
