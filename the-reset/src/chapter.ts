export type Stat = {label: string; value: number; unit: string};
export type Word = {text: string; start: number; end: number; style?: 'plain' | 'key' | 'serif' | 'huge' | 'accent'};
export type Chapter = {
  id: string; series: string[]; chapter: string; title: string; date: string;
  copy: {opening: string; elevator: string[]; promiseSmall: string; promiseBig: string; split: string; masked: string[]; aftermathSmall: string; aftermathSerif: string; ending: string[]; sign: string; continued: string};
  route: string;
  stats: {distance: Stat & {decimals: number}; pace: {label: string; seconds: number; unit: string}; duration: {label: string; seconds: number}; secondary: Stat[]};
  subtitles: string; voiceover: string | null;
};
/** Scene boundaries in frames at 30 fps, on a 120 BPM grid (15 frames per beat). */
export const CUTS = {opening: 0, elevator: 240, motion: 360, performance: 570, aftermath: 780, ending: 900, end: 1050};
