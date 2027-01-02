// times of touches and hits for the sound: node tools/tt.mjs
import { open } from './serve.mjs'; const { pg, close } = await open('index.html?render=1');
console.log(JSON.stringify(await pg.evaluate(async () => (await import('./film.js')).TT))); await close(); process.exit(0);
