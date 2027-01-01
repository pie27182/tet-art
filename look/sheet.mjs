// node look/sheet.mjs OUT.png NAME[/PART] ...: the original above what tet-web has now, twice as large.

import { drawings, element, index, open } from "./lib.mjs";

const [out, ...names] = process.argv.slice(2);
const { sheets, words } = await drawings("site");
const pairs = names.map((each) => {
    const [name, part = 0] = each.split("/"), { cell: [width, height], cells: [across] } = index[name];
    const place = `${-width * (part % across)}px ${-height * Math.floor(part / across)}px`;
    return `<div class="pair" style="width:${width}px;height:${2 * height + 4}px">
        <div style="width:${width}px;height:${height}px;background:url(/orig/${name}.png) ${place}"></div>
        <div style="top:${height + 4}px">${element(name, Number(part), words[name])}</div></div>`;
});

const { browser, page } = await open("site");
await page.setContent(`<!doctype html>${sheets}<style>
    body { display: block; } #game { width: 900px; height: auto; overflow: visible; background: #3a5a9a; zoom: 2; }
    #game .pair { position: relative; display: inline-block; margin: 3px; vertical-align: top; }
    </style><div id="game">${pairs.join("")}</div>`);
await page.evaluate(() => document.fonts.ready);
await page.locator("#game").screenshot({ path: out });
await browser.close();
