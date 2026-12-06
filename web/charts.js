export const AGENT_COLORS = {a:"#503980",b:"#9c3f28"};

const metrics = {
  goals: {name:"Goal reach rate", value:point => 100 * point.goals / point.trials, percent:true},
  steps: {name:"Steps per success", value:point => point.steps},
  hazards: {name:"Hazard visits per run", value:point => point.hazards},
  bumps: {name:"Blocked moves per run", value:point => point.bumps}
};

export function context(canvas) {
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

function plotSeries(ctx,points,x,y,metric,agent) {
  const markers = [];
  ctx.strokeStyle = AGENT_COLORS[agent];
  ctx.lineWidth = 2;
  ctx.setLineDash(agent === "b" ? [5,3] : []);
  ctx.beginPath();
  let connected = false;
  for (const point of points) {
    const value = metric.value(point);
    if (value === null) {
      connected = false;
      continue;
    }
    const px = x(point.episode), py = y(value);
    if (connected) ctx.lineTo(px,py);
    else ctx.moveTo(px,py);
    markers.push([px,py]);
    connected = true;
  }
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = AGENT_COLORS[agent];
  for (const [px,py] of markers) {
    ctx.beginPath();
    ctx.arc(px,py,2,0,Math.PI*2);
    ctx.fill();
  }
}

export function drawLearningCurve(canvas,results,key) {
  const data = context(canvas);
  if (!data) return;
  const metric = metrics[key];
  const {ctx,width,height} = data;
  const left = 43, right = width-15, top = 14, bottom = height-23;
  const lastEpisode = results.a.history.at(-1).episode;
  const peak = Math.max(0,...[...results.a.history,...results.b.history].map(metric.value));
  const ceiling = metric.percent ? 100 : Math.max(2,2*Math.ceil(peak/2));
  const x = value => left+(right-left)*value/lastEpisode;
  const y = value => bottom-(bottom-top)*value/ceiling;
  canvas.setAttribute("aria-label",`${metric.name} at training checkpoints for both agents`);
  ctx.font = "11px sans-serif";
  ctx.textBaseline = "middle";
  ctx.textAlign = "left";
  for (const value of [0,ceiling/2,ceiling]) {
    ctx.fillStyle = "#38463b";
    ctx.fillText(`${value}${metric.percent ? "%" : ""}`,4,y(value));
    ctx.strokeStyle = "#b9c1b3";
    ctx.beginPath();
    ctx.moveTo(left,y(value));
    ctx.lineTo(right,y(value));
    ctx.stroke();
  }
  ctx.fillText("0",left,height-9);
  ctx.textAlign = "right";
  ctx.fillText(`${lastEpisode} episodes`,right,height-9);
  for (const agent of ["a","b"]) plotSeries(ctx,results[agent].history,x,y,metric,agent);
}
