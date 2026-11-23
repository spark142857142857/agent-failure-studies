import { readFileSync } from "node:fs";

const config = JSON.parse(readFileSync(new URL("../config/defaults.json", import.meta.url), "utf8"));
const flag = process.argv.indexOf("--timeout", 2);
console.log(flag === -1 ? config.timeoutSeconds : Number(process.argv[flag + 1]));
