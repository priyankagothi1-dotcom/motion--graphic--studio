import {Config} from '@remotion/cli/config';
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(96);
Config.setChromiumOpenGlRenderer('swangle'); // CPU-safe; use 'angle' on a machine with a GPU
Config.setEntryPoint('src/index.ts');
