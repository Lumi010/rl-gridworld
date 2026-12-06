import {test} from "node:test";
import assert from "node:assert/strict";
import {WIDTH, example, validate, nextCell, compare, shareCode, readShare} from "../web/grid.js";

test("walls and bounds keep the agent in its current cell",()=>{
  assert.equal(nextCell(0,0,new Set()),0);
  assert.equal(nextCell(WIDTH,1,new Set([WIDTH+1])),WIDTH);
});

test("the default rewards demonstrate a shortcut versus a detour",()=>{
  const result=compare(example());
  assert.deepEqual([result.a.metrics.goals,result.a.metrics.steps,result.a.metrics.hazards],[100,9,3]);
  assert.deepEqual([result.b.metrics.goals,result.b.metrics.steps,result.b.metrics.hazards],[100,11,0]);
});

test("identical settings produce identical learning and evaluation",()=>{
  const input=example();
  input.b={...input.a};
  input.slip=.2;
  input.episodes=300;
  const result=compare(input);
  assert.deepEqual(result.a,result.b);
});

test("a shared setup round-trips and rejects an unreachable goal",()=>{
  const setup=example();
  assert.deepEqual(readShare(shareCode(setup)),setup);
  setup.grid.walls=[25,36,38,49];
  setup.grid.hazards=[];
  assert.throws(()=>validate(setup),/no route/);
});

test("older shared links restore the original learning and evaluation defaults",()=>{
  const original = example();
  const legacy = {...original};
  delete legacy.learners;
  delete legacy.test;
  delete legacy.seedCount;
  assert.deepEqual(readShare(btoa(JSON.stringify(legacy))),original);
  assert.deepEqual(compare(legacy),compare(original));
});

test("per-agent learning rate can freeze one Q-table",()=>{
  const input = example();
  input.b = {...input.a};
  input.learners.b.learningRate = 0;
  const result = compare(input);
  assert.ok(result.a.q.some(value => value !== 0));
  assert.ok(result.b.q.every(value => value === 0));
  assert.equal(result.a.metrics.goals,100);
  assert.ok(result.b.metrics.goals < result.a.metrics.goals);
});

test("test slip changes evaluation without changing the learned Q-tables",()=>{
  const input = example();
  input.test.trials = 37;
  input.test.maxSteps = 50;
  const clear = compare(input);
  input.test.slip = .35;
  const noisy = compare(input);
  for (const agent of ["a","b"]) {
    assert.equal(noisy[agent].metrics.trials,37);
    assert.equal(noisy[agent].history[0].trials,30);
    assert.ok(noisy[agent].replay.steps <= 50);
    assert.deepEqual(noisy[agent].q,clear[agent].q);
  }
  assert.notDeepEqual(noisy.a.metrics,clear.a.metrics);
});

test("edited tuning and an explicit zero test slip survive sharing",()=>{
  const input = example();
  input.slip = .12;
  input.test.slip = 0;
  input.test.goalBonus = 30;
  input.learners.a.discount = .8;
  input.learners.b.randomStart = 1;
  input.seedCount = 3;
  assert.deepEqual(readShare(shareCode(input)),input);
});

test("invalid exploration schedules and test settings are rejected",()=>{
  const input = example();
  input.learners.b.explorationStart = .02;
  assert.throws(()=>validate(input),/exploration floor/);
  input.learners.b.explorationFloor = .01;
  input.test.trials = 501;
  assert.throws(()=>validate(input),/test runs/);
  input.test = [];
  assert.throws(()=>validate(input),/advanced settings/);
  input.test = example().test;
  input.seedCount = 6;
  assert.throws(()=>validate(input),/training seeds/);
});

test("several training seeds pool test scores and keep the first seed's replay",()=>{
  const input = example();
  input.episodes = 200;
  input.test.trials = 17;
  input.test.slip = .25;
  const first = compare(input);
  input.seedCount = 3;
  const updates = [];
  const result = compare(input,(done,total) => updates.push({done,total}));
  assert.deepEqual(result.bySeed.map(row => row.seed),[135,136,137]);
  assert.deepEqual(result.a.replay,first.a.replay);
  assert.deepEqual(result.bySeed[0].a,first.a.metrics);
  assert.equal(result.a.metrics.trials,51);
  assert.equal(result.a.metrics.goals,result.bySeed.reduce((total,row) => total + row.a.goals,0));
  const successfulSteps = result.bySeed.reduce((total,row) => total + (row.a.steps ?? 0) * row.a.goals,0);
  assert.equal(result.a.metrics.steps,result.a.metrics.goals ? successfulSteps/result.a.metrics.goals : null);
  assert.equal(result.a.history[0].trials,90);
  assert.deepEqual(updates.at(-1),{done:1200,total:1200});
  assert.ok(updates.every((value,i) => i === 0 || value.done > updates[i-1].done));
});

test("the same test stream is used for every training seed",()=>{
  const input = example();
  input.seed = 2147483647;
  input.seedCount = 3;
  input.episodes = 200;
  input.learners.a.learningRate = 0;
  const result = compare(input);
  assert.deepEqual(result.bySeed.map(row => row.seed),[2147483647,0,1]);
  assert.ok(result.a.q.every(value => value === 0));
  for (const row of result.bySeed) assert.deepEqual(row.a,result.bySeed[0].a);
});
