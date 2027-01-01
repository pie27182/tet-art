// node look/add.mjs FOLDER AREA [NAME-TO-LEAVE-OUT ...]: puts finished drawings into tet-web.
//
// The rules of FOLDER/look.css become look/AREA.css of its page, and the entries of FOLDER/words.js go into its
// src/words.js. What the area had before is written anew.

import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

import { SITE } from "./lib.mjs";

const [folder, area, ...without] = process.argv.slice(2);
const read = (path) => readFileSync(path, "utf8");

const { WORDS: known } = await import(SITE + "src/words.js");
const { WORDS: drawn } = await import(resolve(folder, "words.js"));
for (const name of without) delete drawn[name];

writeFileSync(SITE + "src/words.js", withWords(read(SITE + "src/words.js")));
writeFileSync(`${SITE}look/${area}.css`, withoutRules(read(resolve(folder, "look.css"))));
writeFileSync(SITE + "index.html", withSheet(read(SITE + "index.html")));
console.log(`${Object.keys(drawn).length} drawings in ${area}.css`);


/** An area has its part of words.js, below a line with its name. */
function withWords(text) {
    const mark = `    // look/${area}.css\n`, entries = mark + Object.entries(drawn).map(entry).join("");
    const from = text.indexOf(mark);
    if (from >= 0) {
        const until = from + 1 + text.slice(from + 1).search(/\n    \/\/|\n};/) + 1;
        return text.slice(0, from) + entries + text.slice(until);
    }
    const twice = Object.keys(drawn).filter((name) => name in known);
    if (twice.length) throw new Error(`drawn already: ${twice.join(" ")}`);
    const end = text.lastIndexOf("};");
    return text.slice(0, end) + entries + text.slice(end);
}

/** An entry, in lines of 105 columns at most if its words allow it. */
function entry([name, words]) {
    const lines = [`    ${/^[a-z_]\w*$/i.test(name) ? name : JSON.stringify(name)}: [`];
    for (const word of words.map((one) => `[${one.map((part) => JSON.stringify(part)).join(", ")}]`)) {
        if (lines.at(-1).length + word.length > 100) lines.push("        ");
        lines[lines.length - 1] += (/[[ ]$/.test(lines.at(-1)) ? "" : " ") + word + ",";
    }
    return lines.join("\n").replace(/,$/, "") + "],\n";
}

/** The rules, without the names that are left out. */
function withoutRules(css) {
    if (!without.length) return css;
    const left = new RegExp(`\\.(${without.join("|")})(?![\\w-])`);
    return css.replace(/([^{}]*)(\{[^{}]*\})/g, (rule, selectors, body) => {
        const all = selectors.split(","), kept = all.filter((selector) => !left.test(selector));
        if (kept.length === all.length) return rule;
        return kept.length ? `${kept.join(",").trimEnd()} ${body}` : "";
    });
}

/** The page, with a link to the area's style sheet below the others. */
function withSheet(page) {
    const link = `<link rel="stylesheet" href="/look/${area}.css">\n`;
    if (page.includes(link)) return page;
    const end = page.indexOf("\n", page.lastIndexOf('<link rel="stylesheet" href="/look/')) + 1;
    return page.slice(0, end) + link + page.slice(end);
}
