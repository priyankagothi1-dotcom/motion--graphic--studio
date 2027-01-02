import React from 'react';
import {Composition, Still} from 'remotion';
import {Chapter, CUTS, Word} from './chapter';
import {Cover} from './Cover';
import {Reel} from './Reel';
import c01 from './chapters/chapter-01.json';
import s01 from './chapters/chapter-01.subtitles.json';
/** Add a chapter: copy the two JSON files, change the copy, and list it here. */
const chapters: [Chapter, Word[][]][] = [[c01 as Chapter, s01.lines as Word[][]]];
export const Root: React.FC = () => <>{chapters.map(([ch, lines]) => <React.Fragment key={ch.id}>
  <Composition id={ch.id} component={Reel} width={1080} height={1920} fps={30} durationInFrames={CUTS.end} defaultProps={{chapter: ch, lines, samples: 4, sound: true}} />
  <Still id={`${ch.id}-cover`} component={Cover} width={1080} height={1920} defaultProps={{chapter: ch}} /></React.Fragment>)}</>;
