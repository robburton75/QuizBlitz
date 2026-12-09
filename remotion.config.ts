/**
 * Remotion CLI / Studio configuration.
 * Applies to `npm run dev` (Studio) and `npx remotion render`.
 * The programmatic renderer in scripts/render.ts sets its own options.
 */
import { Config } from '@remotion/cli/config';

Config.setEntryPoint('./src/index.ts');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setCodec('h264');
Config.setPixelFormat('yuv420p');
Config.setOverwriteOutput(true);

// Use a locally installed Chrome/Chromium instead of downloading one, if provided.
if (process.env.REMOTION_BROWSER_EXECUTABLE) {
  Config.setBrowserExecutable(process.env.REMOTION_BROWSER_EXECUTABLE);
}
