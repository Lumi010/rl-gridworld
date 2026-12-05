import {createServer} from "node:http";
import {createReadStream} from "node:fs";
import {stat} from "node:fs/promises";
import {join, resolve, extname, sep} from "node:path";
import {fileURLToPath} from "node:url";

const root = fileURLToPath(new URL("./web/", import.meta.url));
const allowed = {".html":"text/html; charset=utf-8", ".css":"text/css; charset=utf-8", ".js":"text/javascript; charset=utf-8",
                 ".json":"application/json", ".svg":"image/svg+xml"};
const port = Number(process.argv[2] ?? 8780);
createServer(async (request, response) => {
  try {
    const path = decodeURIComponent(new URL(request.url, "http://127.0.0.1").pathname);
    const file = resolve(join(root,path === "/" ? "index.html" : path));
    const mime = allowed[extname(file)];
    if (!file.startsWith(resolve(root) + sep) || !mime || !["GET","HEAD"].includes(request.method)) throw new Error("Missing path");
    const info = await stat(file);
    if (!info.isFile()) throw new Error("Missing file");
    response.writeHead(200,{"Content-Type":mime,"Content-Length":info.size});
    if (request.method === "HEAD") response.end(); else createReadStream(file).pipe(response);
  } catch {
    response.writeHead(404);
    response.end("Not found");
  }
}).listen(port,"127.0.0.1",()=>console.log(`GridWorld Reward Lab at http://127.0.0.1:${port}/`));
