export const WIDTH = 12;
export const HEIGHT = 8;
export const SIZE = WIDTH * HEIGHT;
export const MOVES = [[0,-1],[1,0],[0,1],[-1,0]];
export const ARROWS = ["↑","→","↓","←"];
const SNAPSHOTS = 8;
const CHECKPOINT_TRIALS = 30;
const MAX_SEED = 2147483647;
const DEFAULT_LEARNER = Object.freeze({
  learningRate: .25, discount: .94,
  explorationStart: .95, explorationFloor: .06, randomStart: .27
});
const DEFAULT_TEST = Object.freeze({goalBonus: 18, maxSteps: 80, trials: 100, slip: null});

const index = (x,y) => y * WIDTH + x;
export function example() {
  return {
    grid: {
      start: index(1,3), goal: index(10,3),
      walls: [index(3,2),index(4,2),index(5,2),index(6,2),index(7,2),index(7,5),index(8,5),index(9,5)],
      hazards: [index(4,3),index(5,3),index(6,3)]
    },
    a: {step: -1, hazard: -.2},
    b: {step: -1, hazard: -10},
    slip: 0, episodes: 2200, seed: 135, seedCount: 1,
    learners: {a: {...DEFAULT_LEARNER}, b: {...DEFAULT_LEARNER}},
    test: {...DEFAULT_TEST}
  };
}

function validCell(cell) {
  return Number.isInteger(cell) && cell >= 0 && cell < SIZE;
}

function inRange(value, min, max) {
  return Number.isFinite(value) && value >= min && value <= max;
}

function settingsObject(settings) {
  if (!settings || typeof settings !== "object" || Array.isArray(settings)) {
    throw new Error("The advanced settings are invalid.");
  }
  return settings;
}

function validateLearner(settings = {}, agent) {
  const {learningRate,discount,explorationStart,explorationFloor,randomStart} = {...DEFAULT_LEARNER,...settingsObject(settings)};
  if (![learningRate,discount,explorationStart,explorationFloor,randomStart].every(value => inRange(value,0,1))) {
    throw new Error(`Choose valid learning settings for Agent ${agent}.`);
  }
  if (explorationFloor > explorationStart) {
    throw new Error(`Agent ${agent}'s exploration floor must be at or below its starting exploration.`);
  }
  return {learningRate,discount,explorationStart,explorationFloor,randomStart};
}

function validateProtocol(settings = {}) {
  const {goalBonus,maxSteps,trials,slip} = {...DEFAULT_TEST,...settingsObject(settings)};
  if (!inRange(goalBonus,0,100) || !Number.isInteger(maxSteps) || !inRange(maxSteps,10,200) ||
      !Number.isInteger(trials) || !inRange(trials,10,500) || (slip !== null && !inRange(slip,0,.35))) {
    throw new Error("Use a goal bonus of 0–100, a 10–200 step limit, 10–500 test runs, and 0–35% test slip.");
  }
  return {goalBonus,maxSteps,trials,slip};
}

export function validate(setup) {
  if (!setup || !setup.grid) throw new Error("Missing maze.");
  const {grid,a,b,slip,episodes,seed,seedCount = 1} = setup;
  const {start,goal,walls,hazards} = grid;
  if (!validCell(start) || !validCell(goal) || start === goal || !Array.isArray(walls) || !Array.isArray(hazards) ||
      walls.some(cell => !validCell(cell)) || hazards.some(cell => !validCell(cell))) {
    throw new Error("Use separate start and goal tiles and valid maze cells.");
  }
  const occupied = new Set([start,goal,...walls,...hazards]);
  if (occupied.size !== 2 + walls.length + hazards.length) throw new Error("Tiles must have one role each.");
  for (const reward of [a,b]) {
    if (!reward || !Number.isFinite(reward.step) || reward.step < -4 || reward.step > -.1 ||
        !Number.isFinite(reward.hazard) || reward.hazard < -25 || reward.hazard > 0) {
      throw new Error("Choose reward costs within the displayed ranges.");
    }
  }
  if (!Number.isFinite(slip) || slip < 0 || slip > .35 || !Number.isInteger(episodes) || episodes < 200 ||
      episodes > 6000 || !Number.isInteger(seed) || seed < 0 || seed > MAX_SEED) {
    throw new Error("Use 200–6,000 episodes, 0–35% slip, and a valid seed.");
  }
  if (!Number.isInteger(seedCount) || !inRange(seedCount,1,5)) {
    throw new Error("Choose one to five training seeds.");
  }
  if (!goalReachable(grid)) throw new Error("There is no route from start to goal. Remove a wall and try again.");
  const learners = setup.learners === undefined ? {} : settingsObject(setup.learners);
  return {
    grid: {start,goal,walls,hazards}, a, b, slip, episodes, seed, seedCount,
    learners: {
      a: validateLearner(learners.a,"A"),
      b: validateLearner(learners.b,"B")
    },
    test: validateProtocol(setup.test)
  };
}

export function nextCell(pos, move, walls) {
  const x = pos % WIDTH + MOVES[move][0];
  const y = Math.floor(pos / WIDTH) + MOVES[move][1];
  if (x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT) return pos;
  const next = index(x,y);
  return walls.has(next) ? pos : next;
}

function goalReachable(grid) {
  const walls = new Set(grid.walls);
  const seen = new Set([grid.start]);
  const todo = [grid.start];
  for (const pos of todo) {
    if (pos === grid.goal) return true;
    for (let move=0; move<4; move++) {
      const next = nextCell(pos,move,walls);
      if (!seen.has(next)) { seen.add(next); todo.push(next); }
    }
  }
  return false;
}

function rng(seed) {
  let n = seed >>> 0;
  return () => {
    n = (n + 0x6d2b79f5) >>> 0;
    let value = Math.imul(n ^ (n >>> 15), 1 | n);
    value = value ^ (value + Math.imul(value ^ (value >>> 7), 61 | value));
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

function maximum(q,pos) {
  const i = pos * 4;
  return Math.max(q[i],q[i+1],q[i+2],q[i+3]);
}

function choose(q,pos,random,epsilon) {
  if (random() < epsilon) return Math.floor(random() * 4);
  const highest = maximum(q,pos);
  const choices = [];
  for (let move=0;move<4;move++) if (q[pos*4+move] === highest) choices.push(move);
  return choices[Math.floor(random()*choices.length)];
}

function run(q,world,reward,policyRng,noiseRng,epsilon,learner=null,record=false) {
  let pos = world.start, visits = 0, bumps = 0, total = 0;
  const path = record ? [pos] : null;
  for (let tick=1;tick<=world.maxSteps;tick++) {
    const action = choose(q,pos,policyRng,epsilon);
    const slipDraw = noiseRng(), sideDraw = noiseRng();
    const move = slipDraw < world.slip ? (action + (sideDraw < .5 ? 1 : 3)) % 4 : action;
    const next = nextCell(pos,move,world.walls);
    const success = next === world.goal;
    const hazard = world.hazards.has(next);
    visits += Number(hazard);
    bumps += Number(next === pos);
    const final = success || tick === world.maxSteps;
    const gain = reward.step + (hazard ? reward.hazard : 0) + (success ? world.goalBonus : 0);
    total += gain;
    if (learner) {
      const i = pos * 4 + action;
      const target = gain + (final ? 0 : learner.discount * maximum(q,next));
      q[i] += learner.learningRate * (target - q[i]);
    }
    pos = next;
    path?.push(pos);
    if (final) return {success, steps:tick, visits, bumps, total, path};
  }
}

function evaluation(q,world,reward,count,seed) {
  let goals=0, steps=0, hazards=0, bumps=0;
  for (let trial=0;trial<count;trial++) {
    const n = (seed ^ Math.imul(trial+1,0x45d9f3b)) >>> 0;
    const result = run(q,world,reward,rng(n),rng(n^0x2bc934),0);
    if (result.success) { goals++; steps += result.steps; }
    hazards += result.visits;
    bumps += result.bumps;
  }
  return {trials:count, goals, steps: goals ? steps/goals : null, hazards:hazards/count, bumps:bumps/count};
}

function fit(training,test,reward,learner,{episodes,seed,evaluationSeed,progress}) {
  const q = new Float64Array(SIZE * 4);
  const random = rng(seed);
  const noise = rng(seed^0x824ac);
  const sample = rng(seed^0xab9428);
  const every = Math.ceil(episodes/SNAPSHOTS);
  const checkpoint = episode => ({episode,...evaluation(q,test,reward,CHECKPOINT_TRIALS,evaluationSeed^0x53038)});
  const history = [checkpoint(0)];
  for (let i=1;i<=episodes;i++) {
    const start = sample() < learner.randomStart
      ? training.trainingStarts[Math.floor(sample()*training.trainingStarts.length)] : training.start;
    const epsilon = Math.max(learner.explorationFloor,learner.explorationStart*Math.pow(1-i/episodes,2));
    run(q,{...training,start},reward,random,noise,epsilon,learner);
    if ((i <= 100 && i % 25 === 0) || i % every === 0 || i === episodes) {
      history.push(checkpoint(i));
      progress?.(i);
    }
  }
  const metrics = evaluation(q,test,reward,test.trials,evaluationSeed^0xf01656);
  const replay = run(q,test,reward,rng(evaluationSeed^0xbd267),rng(evaluationSeed^0x3786aa),0,null,true);
  return {metrics,history,replay,q:Array.from(q, value => Number(value.toFixed(3)))};
}

function poolMetrics(results) {
  let trials = 0, goals = 0, steps = 0, hazards = 0, bumps = 0;
  for (const result of results) {
    trials += result.trials;
    goals += result.goals;
    steps += (result.steps ?? 0) * result.goals;
    hazards += result.hazards * result.trials;
    bumps += result.bumps * result.trials;
  }
  return {trials, goals, steps: goals ? steps/goals : null, hazards: hazards/trials, bumps: bumps/trials};
}

function summarize(runs) {
  const first = runs[0];
  if (runs.length === 1) return first;
  return {
    ...first,
    metrics: poolMetrics(runs.map(run => run.metrics)),
    history: first.history.map(({episode},index) => ({
      episode,...poolMetrics(runs.map(run => run.history[index]))
    }))
  };
}

export function compare(input,notify) {
  const setup = validate(input);
  const {grid,slip,episodes,seed,seedCount,learners,test} = setup;
  const walls = new Set(grid.walls);
  const hazards = new Set(grid.hazards);
  const trainingStarts = Array.from({length:SIZE},(_,i)=>i).filter(i=>!walls.has(i) && !hazards.has(i) && i!==grid.goal);
  const world = {...grid,walls,hazards,goalBonus:test.goalBonus,maxSteps:test.maxSteps};
  const training = {...world,slip,trainingStarts};
  const evaluationWorld = {...world,slip:test.slip ?? slip,trials:test.trials};
  const seeds = Array.from({length:seedCount},(_,offset) => (seed + offset) % (MAX_SEED + 1));
  const total = episodes * 2 * seedCount;
  let completed = 0;
  function trainAgent(agent) {
    return seeds.map(trainingSeed => {
      const run = fit(training,evaluationWorld,setup[agent],learners[agent],{
        episodes, seed:trainingSeed, evaluationSeed:seed,
        progress:count=>notify?.(completed + count,total)
      });
      completed += episodes;
      return run;
    });
  }
  const a = trainAgent("a");
  const b = trainAgent("b");
  return {
    a:summarize(a), b:summarize(b),
    bySeed:seeds.map((trainingSeed,index) => ({seed:trainingSeed,a:a[index].metrics,b:b[index].metrics}))
  };
}

export function shareCode(setup) {
  return btoa(JSON.stringify(validate(setup)));
}

export function readShare(code) {
  if (code.length > 4096) throw new Error("The shared experiment is too large.");
  return validate(JSON.parse(atob(code)));
}
