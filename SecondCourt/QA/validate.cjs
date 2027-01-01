const fs=require("fs"),validation=require("gltf-validator");
const input=process.argv[2]||"../../模型/House307.glb";
const b=fs.readFileSync(input);
validation.validateBytes(new Uint8Array(b.buffer,b.byteOffset,b.byteLength),{uri:"House307.glb",maxIssues:12000}).then(report=>{
let r=report.issues;
console.log(r.numErrors,r.numWarnings,r.numInfos,r.numHints,r.truncated,r.messages.slice(0,6),report.info.totalTriangleCount);
fs.mkdirSync("checks",{recursive:true});if(r.numErrors)process.exitCode=1;fs.writeFileSync("checks/validate.json",JSON.stringify(report));});