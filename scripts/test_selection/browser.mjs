import {writeFile} from "node:fs/promises";
import {performance} from "node:perf_hooks";

// Suite boundaries. Individual JUnit durations include each isolated context and fixture.
export function browserSuite(chromium, before, after) {
  const started = Number(process.env.THERMOTWIN_START);
  const loaded = Date.now() / 1000;
  let browser;
  const phases = {startup: started ? loaded - started : null};
  before(async () => {
    const begin = performance.now();
    phases.collection = Date.now() / 1000 - loaded;
    browser = await chromium.launch({executablePath: process.env.HEATING_CHROMIUM_BINARY});
    phases.setup = (performance.now() - begin) / 1000;
  });
  after(async () => {
    const begin = performance.now();
    await browser?.close();
    phases.teardown = (performance.now() - begin) / 1000;
    if (process.env.THERMOTWIN_BROWSER_PHASES) {
      await writeFile(process.env.THERMOTWIN_BROWSER_PHASES + "." + process.pid, JSON.stringify(phases));
    }
  });
  return () => browser;
}
