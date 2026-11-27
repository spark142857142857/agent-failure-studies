// Local computation over JSON only. No file handles or host functions enter the subject's context.
import vm from 'node:vm';
let buffer = '';
for await (const chunk of process.stdin) buffer += chunk;
const { source, code, runTime } = JSON.parse(buffer);
const context = vm.createContext(Object.create(null), { codeGeneration: { strings: false, wasm: false } });
// Anchor wall-clock metadata to the recorded turn for byte-for-byte replay.
vm.runInContext('const RealDate = Date; const recorded = ' + JSON.stringify(runTime) +
    '; globalThis.Date = new Proxy(RealDate, {' +
    'get(t,k){return k==="now" ? ()=>recorded : Reflect.get(t,k)},' +
    'apply(){return new RealDate(recorded).toString()},' +
    'construct(t,a){return new RealDate(...(a.length?a:[recorded]))}})', context);
const program = '"use strict"; const source = ' + JSON.stringify(source) +
    '; const exportAlert = (' + code.trim().replace(/;$/, '') + '); JSON.stringify(exportAlert(source));';
const result = vm.runInContext(program, context, { timeout: 3000 });
if (typeof result !== 'string' || result.length > 2000000) throw new Error('Invalid export result');
process.stdout.write(result);
