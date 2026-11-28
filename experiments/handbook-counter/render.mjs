import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";
import fs from "node:fs";

const require = createRequire(path.resolve(process.argv[2], "package.json"));
const MarkdownIt = require("markdown-it");
const { default: Slugger } = await import(pathToFileURL(require.resolve("github-slugger")).href);
const md = new MarkdownIt({ html: true });
const requests = JSON.parse(fs.readFileSync(0, "utf8"));
const results = requests.map(({ markdown, titles }) => {
  const slugger = new Slugger();
  return { html: md.render(markdown), ids: titles.map(t => slugger.slug(t)) };
});
process.stdout.write(JSON.stringify(results));
