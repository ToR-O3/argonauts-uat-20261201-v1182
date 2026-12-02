// Planning-only discovery and structural audit; never exercises product behavior.
const fs = require('node:fs');
const cp = require('node:child_process');
const path = require('node:path');
const ROOT = process.cwd();
const DIR = '.planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file';
const LIB = '/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib';
const probe = require(path.join(LIB, 'probe-core.cjs'));
const items = [
  {requirement_id:'REQ-04', category:'transparency', status:'unresolved', verification:null, statement:'MUST NOT present planning or documentation checks as implementation acceptance, or silently clear Phase 04 human flags.'},
  {requirement_id:'REQ-05', category:'transparency', status:'unresolved', verification:null, statement:'MUST NOT imply unapproved Python/OS support, native Windows evidence, performance limits or release guarantees in the usage guidance.'}
];
console.log('project instructions', Object.fromEntries(['HERMES.md','.hermes/HERMES.md','.hermes/skills','.agents/skills'].map(p=>[p,fs.existsSync(p)])));
console.log('prohibition projection', JSON.stringify(probe.projectProhibitions(items),null,2));
console.log('prohibition dispositions', JSON.stringify(items.map(x=>probe.dispositionForProhibition(x)),null,2));
const plans = fs.readdirSync(DIR).filter(p=>/^05-\d\d-PLAN\.md$/.test(p));
const roadmap = fs.readFileSync('.planning/ROADMAP.md','utf8').split('### Phase 5:')[1];
const scope = roadmap + '\n' + plans.map(p=>fs.readFileSync(path.join(DIR,p),'utf8')).join('\n');
const result = cp.spawnSync(process.execPath,[path.join(LIB,'api-coverage.cjs'),'--json'],{input:scope,encoding:'utf8'});
console.log('API detector exit',result.status, result.stdout, result.stderr);
if (![0,1].includes(result.status)) process.exitCode=1;
const orm = /(?:src\/(?:collections|globals)\/[^\s]+\.ts|prisma\/schema(?:\.prisma|\/[^\s]+\.prisma)|drizzle\/(?:schema\.ts|[^\s]+\.ts)|src\/db\/schema\.ts|supabase\/migrations\/[^\s]+\.sql|src\/(?:entities|migrations)\/[^\s]+\.ts)/g;
const schemaScope = scope + fs.readFileSync(path.join(DIR,'05-CONTEXT.md'),'utf8') + fs.readFileSync(path.join(DIR,'05-RESEARCH.md'),'utf8');
console.log('schema push patterns', schemaScope.match(orm) || []);
for(const name of plans) {
 const text=fs.readFileSync(path.join(DIR,name),'utf8');
 if(!text.trimEnd().endsWith('</output>') || text.includes('<!-- gsd:write-continue -->')) throw Error(name+' ending');
 const tasks=[...text.matchAll(/<task\b[^>]*>([\s\S]*?)<\/task>/g)];
 if(tasks.length<2 || tasks.length>3)throw Error(name+' task count');
 for(const task of tasks) {
  for(const tag of ['name','files','read_first','action','acceptance_criteria','verify','done','reversibility'])if(!task[1].includes('<'+tag))throw Error(name+' missing '+tag);
  if(!/<automated>[\s\S]*?<\/automated>\s*<fails_when>/.test(task[1]))throw Error(name+' fails_when ordering');
  if(task[0].includes('tdd="true"') && !task[1].includes('<behavior>'))throw Error(name+' missing behavior');
  const files=task[1].match(/<files>(.*?)<\/files>/s)[1].split(',').map(p=>p.trim());
  if(files.length>5) throw Error(name+' >5-file task');
  for(const file of files) { const r=cp.spawnSync('git',['ls-files','--error-unmatch','--',file],{encoding:'utf8'}); if(r.status!==0)throw Error('untracked modified source '+file); }
 }
 console.log(name, tasks.length+' tasks; task fields, tracked source paths and ending OK');
}
console.log('root',ROOT);
