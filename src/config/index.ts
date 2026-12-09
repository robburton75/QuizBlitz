import rawConfig from '../../config/video.config.json';
import type { VideoConfig } from '../types';
import { validateConfig } from '../utils/validation';

/**
 * The default global configuration bundled into the Studio.
 * Command-line renders read config/video.config.json from disk at render
 * time instead (see scripts/render.ts), so editing the JSON never requires a
 * code change or rebuild.
 */
export const defaultConfig: VideoConfig = validateConfig(rawConfig, 'config/video.config.json');
