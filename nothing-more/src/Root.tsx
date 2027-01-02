import {Composition, Still} from 'remotion';
import {Launch} from './Launch';
import {Cover} from './Cover';
import {StoryFilm, STORIES} from './Stories';
import './fonts';

// 1080x1920 layout; render with --scale=2 for the 2160x3840 master.
export const Root = () => (
  <>
    <Composition id="Launch" component={Launch} durationInFrames={1344} fps={30} width={1080} height={1920} defaultProps={{clean: false}} />
    <Still id="Cover" component={Cover} width={1080} height={1920} />
    {Object.keys(STORIES).map((id) => <Composition key={id} id={id} component={StoryFilm} durationInFrames={210} fps={30} width={1080} height={1920} defaultProps={{id}} />)}
  </>
);
