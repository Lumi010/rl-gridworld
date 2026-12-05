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
