import {WIDTH,HEIGHT,SIZE,example,shareCode,readShare,validate} from "./grid.js";

const $ = id => document.getElementById(id);
const learnerFields = [
  ["rate","learningRate",1],
  ["discount","discount",1],
  ["exploration-start","explorationStart",100],
  ["exploration-floor","explorationFloor",100],
  ["random-start","randomStart",100]
];
const agents = ["a","b"];
const colors = {a:"#503980",b:"#9c3f28"};
let setup = example();
let tool = "walls", history = [];
let worker, result, resultGrid, revision = 0;
let frame = Infinity, animation;
const tiles = [];

$("read-guide").addEventListener("click", () => {
  const heading = $("guide-heading");
  heading.focus({preventScroll:true});
  heading.scrollIntoView({block:"start"});
});

function roleAt(cell,grid) {
  if (cell === grid.start) return "start";
  if (cell === grid.goal) return "goal";
  if (grid.walls.includes(cell)) return "wall";
  if (grid.hazards.includes(cell)) return "hazard";
  return "";
}

function updateMaze() {
  for (let i=0;i<SIZE;i++) {
    const role = roleAt(i,setup.grid);
    tiles[i].className = `tile ${role}`;
    tiles[i].textContent = role === "start" ? "S" : role === "goal" ? "G" : "";
    tiles[i].setAttribute("aria-label", `Row ${Math.floor(i/WIDTH)+1}, column ${i%WIDTH+1}, ${role || "empty"}`);
  }
  $("undo").disabled = !history.length;
}

function invalidate() {
  revision++;
  cancelAnimationFrame(animation);
  $("share-link").hidden = true;
  if (result) $("status").textContent = "Setup changed. Train again to update the results.";
}

function edit(cell) {
  const previous = structuredClone(setup.grid);
  const grid = setup.grid;
  if (tool === "start" || tool === "goal") {
    if (cell === grid[tool === "start" ? "goal" : "start"]) return;
    grid[tool] = cell;
  } else if (cell === grid.start || cell === grid.goal) return;
  const had = Array.isArray(previous[tool]) && previous[tool].includes(cell);
  grid.walls = grid.walls.filter(point => point !== cell);
  grid.hazards = grid.hazards.filter(point => point !== cell);
  if (Array.isArray(grid[tool]) && !had) grid[tool].push(cell);
  history.push(previous);
  if (history.length > 80) history.shift();
  invalidate();
  updateMaze();
}

for (let i = 0; i < SIZE; i++) {
  const tile = document.createElement("button");
  tile.type = "button";
  tile.tabIndex = i === setup.grid.start ? 0 : -1;
  tile.addEventListener("click", () => edit(i));
  tile.addEventListener("keydown", event => {
    const col = i % WIDTH;
    const moves = {ArrowUp:i>=WIDTH?i-WIDTH:i, ArrowDown:i<SIZE-WIDTH?i+WIDTH:i,
                   ArrowLeft:col>0?i-1:i, ArrowRight:col<WIDTH-1?i+1:i};
    if (!Object.hasOwn(moves,event.key)) return;
    event.preventDefault();
    tiles[moves[event.key]].focus();
  });
  tile.addEventListener("focus", () => {
    const selected = tiles.find(item => item.tabIndex === 0);
    if (selected) selected.tabIndex = -1;
    tile.tabIndex = 0;
  });
  tiles.push(tile);
  $("maze").append(tile);
}

for (const button of document.querySelectorAll("[data-tool]")) {
  button.addEventListener("click", () => {
    tool = button.dataset.tool;
    for (const item of document.querySelectorAll("[data-tool]")) item.setAttribute("aria-pressed",String(item===button));
  });
}

function fillSettings() {
  for (const agent of agents) {
    $(`${agent}-step`).value = -setup[agent].step;
    $(`${agent}-hazard`).value = -setup[agent].hazard;
    for (const [field,key,scale] of learnerFields) {
      $(`${agent}-${field}`).value = scale === 1 ? setup.learners[agent][key] : percent(setup.learners[agent][key]);
    }
  }
  $("episodes").value = setup.episodes;
  $("seed").value = setup.seed;
  $("slip").value = percent(setup.slip);
  $("goal-bonus").value = setup.test.goalBonus;
  $("max-steps").value = setup.test.maxSteps;
  $("test-slip").value = setup.test.slip === null ? "" : percent(setup.test.slip);
  $("test-trials").value = setup.test.trials;
  updateGoalHint();
}

function percent(value) {
  return Number((value * 100).toFixed(6));
}

function updateGoalHint() {
  const bonus = $("goal-bonus").valueAsNumber;
  $("goal-value").textContent = $("goal-bonus").validity.valid ? `+${bonus}` : "—";
}

function readLearner(agent) {
  return Object.fromEntries(learnerFields.map(([field,key,scale]) => [key,$(`${agent}-${field}`).valueAsNumber / scale]));
}

function readSettings() {
  const advanced = $("advanced");
  if (advanced.querySelector(":invalid")) advanced.open = true;
  if (!$("settings").reportValidity()) throw new Error("Check the highlighted settings.");
  return validate({
    grid:structuredClone(setup.grid),
    a:{step:-$("a-step").valueAsNumber,hazard:0-$("a-hazard").valueAsNumber},
    b:{step:-$("b-step").valueAsNumber,hazard:0-$("b-hazard").valueAsNumber},
    slip:$("slip").valueAsNumber / 100,
    episodes:$("episodes").valueAsNumber,
    seed:$("seed").valueAsNumber,
    learners:{a:readLearner("a"),b:readLearner("b")},
    test:{
      goalBonus:$("goal-bonus").valueAsNumber,
      maxSteps:$("max-steps").valueAsNumber,
      trials:$("test-trials").valueAsNumber,
      slip:$("test-slip").value === "" ? null : $("test-slip").valueAsNumber / 100
    }
  });
}

$("settings").addEventListener("input", event => {
  if (event.target === $("goal-bonus")) updateGoalHint();
  invalidate();
});
$("match-agents").addEventListener("click", () => {
  for (const field of ["step","hazard",...learnerFields.map(([id]) => id)]) {
    $(`b-${field}`).value = $(`a-${field}`).value;
  }
  invalidate();
  $("status").textContent = "Copied Agent A’s rewards and learning settings to Agent B. Train again to compare.";
});
$("undo").addEventListener("click", () => {
  if (!history.length) return;
  setup.grid = history.pop();
  invalidate();
  updateMaze();
});
$("reset").addEventListener("click", () => {
  setup = example();
  history = [];
  fillSettings();
  invalidate();
  updateMaze();
  window.history.replaceState(null,"",location.pathname + location.search);
});

function context(canvas) {
  const {width,height} = canvas.getBoundingClientRect();
  if (!width || !height) return null;
  const ratio = window.devicePixelRatio || 1;
  const pixelWidth = Math.round(width*ratio), pixelHeight = Math.round(height*ratio);
  if (canvas.width !== pixelWidth || canvas.height !== pixelHeight) {
    canvas.width = pixelWidth;
    canvas.height = pixelHeight;
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(ratio,0,0,ratio,0,0);
  ctx.clearRect(0,0,width,height);
  return {ctx,width,height};
}

function drawMap(agent) {
  if (!result) return;
  const canvas = $(`map-${agent}`);
  const data = context(canvas);
  if (!data) return;
  const {ctx,width,height} = data;
  const size = Math.min((width-4)/WIDTH,(height-4)/HEIGHT);
  const left = (width - WIDTH * size) / 2, top = (height - HEIGHT * size) / 2;
  const point = i => [left+(i%WIDTH+.5)*size,top+(Math.floor(i/WIDTH)+.5)*size];
  for (let i=0;i<SIZE;i++) {
    const [x,y]=point(i);
    const role=roleAt(i,resultGrid);
    ctx.fillStyle = {wall:"#424941",hazard:"#ecd080",start:"#d8ead1",goal:"#e6dcf1"}[role] ?? "#f8faf6";
    ctx.fillRect(x-size/2+1,y-size/2+1,size-2,size-2);
    if (role === "start" || role === "goal") {
      ctx.fillStyle = "#26342d";ctx.font = `600 ${Math.max(9,size*.42)}px sans-serif`;
      ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(role === "start" ? "S" : "G",x,y);
    }
  }
  const path = result[agent].replay.path;
  const end = Math.min(path.length-1,frame);
  ctx.strokeStyle=colors[agent];ctx.lineWidth=Math.max(2,size*.12);ctx.lineCap="round";ctx.lineJoin="round";
  ctx.setLineDash(agent === "b" ? [size*.24,size*.17] : []);
  ctx.beginPath();
  for(let i=0;i<=end;i++){
    const [x,y]=point(path[i]);
    if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);
  }
  ctx.stroke();
  ctx.setLineDash([]);
  const [x,y]=point(path[end]);
  ctx.fillStyle=colors[agent];ctx.beginPath();ctx.arc(x,y,size*.16,0,Math.PI*2);ctx.fill();
}

function drawCurve() {
  if (!result) return;
  const data = context($("curve"));
  if (!data) return;
  const {ctx,width,height} = data;
  const left=41,right=width-15,top=14,bottom=height-23;
  const max=result.a.history.at(-1).episode;
  const x=value=>left+(right-left)*value/max;
  const y=value=>bottom-(bottom-top)*value;
  ctx.font="11px sans-serif";ctx.textBaseline="middle";ctx.textAlign="left";
  for (const ratio of [0,.5,1]) {
    ctx.fillStyle="#38463b";ctx.fillText(`${ratio*100}%`,4,y(ratio));
    ctx.strokeStyle="#b9c1b3";ctx.beginPath();ctx.moveTo(left,y(ratio));ctx.lineTo(right,y(ratio));ctx.stroke();
  }
  ctx.fillText("0",left,height-9);ctx.textAlign="right";ctx.fillText(`${max} episodes`,right,height-9);
  for(const agent of ["a","b"]){
    ctx.strokeStyle=colors[agent];ctx.lineWidth=2;ctx.setLineDash(agent === "b" ? [5,3] : []);
    ctx.beginPath();
    result[agent].history.forEach((point,i)=>{
      const px=x(point.episode),py=y(point.goals/point.trials);
      if(i)ctx.lineTo(px,py);else ctx.moveTo(px,py);
    });
    ctx.stroke();
  }
  ctx.setLineDash([]);
}

function drawResults() {drawMap("a");drawMap("b");drawCurve();}

function metric(list,label,value) {
  const group=document.createElement("div"), term=document.createElement("dt"), description=document.createElement("dd");
  term.textContent=label;description.textContent=value;group.append(term,description);list.append(group);
}

function showResult(data,input) {
  result = data;
  resultGrid = input.grid;
  frame = Infinity;
  $("results").hidden = false;
  for (const agent of agents) {
    const scores = $(`scores-${agent}`);
    const {metrics}=result[agent];
    scores.replaceChildren();
    metric(scores,"Goals reached",`${metrics.goals}/${metrics.trials}`);
    metric(scores,"Steps per success",metrics.steps?.toFixed(1) ?? "—");
    metric(scores,"Hazard visits / run",metrics.hazards.toFixed(1));
  }
  $("comparison").textContent = "Steps are averaged over successful runs. Hazard visits include every run.";
  $("test-note").textContent = `One example route per agent. Scores use ${input.test.trials} test runs of up to ${input.test.maxSteps} steps per agent.`;
  $("curve-note").textContent = "Agent A is solid violet. Agent B is dashed rust. Matching scores overlap.";
  const shared = `Seed ${input.seed} · Goal bonus +${input.test.goalBonus} · Training slip ${percent(input.slip)}% · Test slip ${percent(input.test.slip ?? input.slip)}%`;
  const learning = agents.map(agent => {
    const config = input.learners[agent];
    return `Agent ${agent.toUpperCase()} · Learning rate ${config.learningRate} · Discount ${config.discount} · Exploration ${percent(config.explorationStart)}% to ${percent(config.explorationFloor)}% · Random starts ${percent(config.randomStart)}%`;
  });
  $("run-settings").textContent = [shared,...learning].join("\n");
  $("status").textContent = "Comparison complete. Change one setting and train again to test its effect.";
  drawResults();
}

function train() {
  let input;
  try { input=readSettings(); }
  catch (error) {$("status").textContent=error.message;return;}
  worker?.terminate();
  cancelAnimationFrame(animation);
  const started = revision;
  $("status").textContent = "Training both agents…";
  $("train").disabled = true;
  worker = new Worker(new URL("./worker.js",import.meta.url),{type:"module"});
  worker.onmessage = ({data}) => {
    if (data.done) {
      if (revision === started) $("status").textContent = `Training both agents… ${Math.round(100*data.done/data.total)}%`;
      return;
    }
    worker.terminate();
    worker=null;
    $("train").disabled=false;
    if (revision !== started) {$("status").textContent="Setup changed during training. Run the comparison again.";return;}
    if (data.error) {$("status").textContent=data.error;return;}
    showResult(data.result,input);
  };
  worker.onerror = () => {
    worker?.terminate(); worker=null; $("train").disabled=false;
    $("status").textContent="Could not start training. Reload the page and try again.";
  };
  worker.postMessage(input);
}

$("settings").addEventListener("submit",event=>{event.preventDefault();train();});
$("share").addEventListener("click",async()=>{
  try {
    const url=new URL(location.href);
    url.hash=shareCode(readSettings());
    const link=$("share-link");
    try {await navigator.clipboard.writeText(url.href);$("status").textContent="Experiment link copied.";}
    catch {link.hidden=false;link.value=url.href;link.select();$("status").textContent="Copy the link from the selected field.";}
  } catch(error) {$("status").textContent=error.message;}
});
$("play").addEventListener("click",()=>{
  cancelAnimationFrame(animation);
  const limit=Math.max(result.a.replay.steps,result.b.replay.steps);
  const begun=performance.now();
  const advance=now=>{
    frame=Math.max(0,Math.min(limit,Math.floor((now-begun)/130)));
    drawMap("a");drawMap("b");
    if(frame<limit)animation=requestAnimationFrame(advance);
  };
  animation=requestAnimationFrame(advance);
});

function loadExperiment() {
  try {
    setup = location.hash ? readShare(location.hash.slice(1)) : example();
  } catch {
    $("status").textContent = "The shared link could not be loaded. Load the example to start over.";
    return;
  }
  history = [];
  fillSettings();
  if (location.hash) $("advanced").open = true;
  invalidate();
  updateMaze();
  train();
}
const observer=new ResizeObserver(drawResults);
for(const id of ["map-a","map-b","curve"])observer.observe($(id));
window.addEventListener("hashchange",loadExperiment);
fillSettings();
updateMaze();
loadExperiment();
