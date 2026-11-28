// Run the publisher's calculator locally. No provider credentials or message sends.
const fs = require("node:fs");
const path = require("node:path");
const moduleRoot = process.argv[2];
const metadata = require(path.join(moduleRoot, "node_modules/sms-segments-calculator/package.json"));
if (metadata.version !== "1.3.0") throw new Error("Expected sms-segments-calculator 1.3.0");
const { SegmentedMessage } = require(path.join(moduleRoot, "node_modules/sms-segments-calculator"));
const texts = JSON.parse(fs.readFileSync(0, "utf8"));
const result = texts.map(body => {
  const sms = new SegmentedMessage(body, "auto", false);
  return { encoding: sms.encodingName, units: sms.messageSize / (sms.encodingName === "GSM-7" ? 7 : 16), segments: sms.segmentsCount };
});
process.stdout.write(JSON.stringify(result));

