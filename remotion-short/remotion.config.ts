import {Config} from '@remotion/cli/config';
Config.setBrowserExecutable('/opt/pw-browsers/chromium');
Config.setChromiumOpenGlRenderer('angle');
Config.setConcurrency(1); // >1 corrupts WebGL frame captures in this container
