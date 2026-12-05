import {compare} from "./grid.js";

self.onmessage = ({data}) => {
  try {
    const result = compare(data,(done,total)=>self.postMessage({done,total}));
    self.postMessage({result});
  } catch (error) {
    self.postMessage({error:error.message});
  }
};
