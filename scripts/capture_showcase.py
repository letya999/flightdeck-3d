"""Record the repository's 3D showcase from the actual offline WebGL player."""

import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from qa import launch, sync_playwright, wait_frame


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 960, 540
FPS = 16


def sample_frames(bridge, under, boat, flight_ms):
    for i in range(round(.40 * FPS)):
        yield bridge, .65 + i / FPS
    flight_frames = round(flight_ms / 1000 * FPS)
    for i in range(flight_frames):
        yield bridge + i / flight_frames, 1.05 + i / FPS
    for i in range(round(1.90 * FPS)):
        yield under, i / FPS
    for i in range(round(2.80 * FPS)):
        yield boat, .35 + i / FPS


def seek(page, cue, seconds):
    report = page.evaluate('''([cue, seconds])=>{
      Flight.seek(cue, seconds);
      const {failed, calls, triangles} = Flight.state();
      return {failed, calls, triangles};
    }''', [cue, seconds])
    if report['failed'] or not report['calls'] or not report['triangles']:
        raise RuntimeError(f'WebGL did not draw cue {cue} at {seconds:.2f}s: {report}')


def capture(directory, software):
    with sync_playwright() as playwright:
        browser = launch(playwright, software=software)
        page = browser.new_page(offline=True, viewport={'width': WIDTH, 'height': HEIGHT},
                                reduced_motion='no-preference')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('console', lambda message: errors.append(message.text) if message.type == 'error' else None)
        page.goto((ROOT / 'demo/en/lighthouse/index.html').as_uri())
        wait_frame(page)
        if page.locator('html').get_attribute('lang') != 'en':
            raise RuntimeError('The showcase requires the English edition of the story.')
        page.add_style_tag(content='#dock,.demo-nav{visibility:hidden!important}')
        shots = page.evaluate('''()=>{
          const find = id => Flight.beats.findIndex(beat => beat.id === id);
          const under = find('under');
          return {bridge: find('bridge'), under, boat: find('boat'), flight_ms: Flight.beats[under].ms};
        }''')
        if min(shots['bridge'], shots['under'], shots['boat']) < 0 or shots['under'] != shots['bridge'] + 1:
            raise RuntimeError('The bridge and moving-camera cues are no longer adjacent.')
        for index, (cue, seconds) in enumerate(sample_frames(**shots)):
            seek(page, cue, seconds)
            page.screenshot(path=str(directory / f'frame-{index:04d}.png'))
        seek(page, shots['under'], 2.25)
        page.screenshot(path=str(directory / 'poster.png'))
        page.close()

        for deck, beat in [('almaty', 'ridge'), ('sound', 'membrane')]:
            page = browser.new_page(offline=True, viewport={'width': 1440, 'height': 810})
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('console', lambda message: errors.append(message.text) if message.type == 'error' else None)
            page.goto((ROOT / 'demo' / deck / 'index.html').as_uri())
            wait_frame(page)
            cue = page.evaluate('id=>Flight.beats.findIndex(beat=>beat.id===id)', beat)
            if cue < 0:
                raise RuntimeError(f'The {deck} demo no longer has a {beat} cue.')
            page.add_style_tag(content='''
              #copy,#dim,#art,#status,#dock,.demo-nav,.chapter-bar,.city-orientation {visibility:hidden!important}
            ''')
            seek(page, cue, 1.55)
            page.screenshot(path=str(directory / f'{deck}.png'))
            page.close()
        if errors:
            raise RuntimeError(errors[0])
        browser.close()


def encode(directory, ffmpeg):
    def run(*args):
        subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)

    frames = ['-framerate', str(FPS), '-i', str(directory / 'frame-%04d.png')]
    video = str(directory / 'lighthouse-preview.mp4')
    run(*frames, '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
        video)
    gif_filter = ('fps=12,scale=672:-2:flags=lanczos,split[a][b];'
                  '[a]palettegen=max_colors=128:stats_mode=diff[p];'
                  '[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle')
    run('-i', video, '-filter_complex_threads', '1', '-filter_complex', gif_filter, '-loop', '0',
        str(directory / 'lighthouse-preview.gif'))
    for source, name in [('poster', 'lighthouse-preview'), ('almaty', 'almaty'), ('sound', 'sound')]:
        run('-i', str(directory / f'{source}.png'), '-frames:v', '1', '-quality', '88',
            str(directory / f'{name}.webp'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--software', action='store_true', help='Use software WebGL for capture')
    args = parser.parse_args()
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        parser.error('ffmpeg is required for GIF and MP4 encoding')
    media = ROOT / 'demo/media'
    targets = (ROOT / 'docs/demo/lighthouse-preview.gif', media / 'lighthouse-preview.mp4',
               media / 'lighthouse-preview.webp', media / 'almaty.webp', media / 'sound.webp')
    with TemporaryDirectory(prefix='flightdeck-showcase-') as scratch:
        directory = Path(scratch)
        capture(directory, args.software)
        encode(directory, ffmpeg)
        for target in targets:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(directory / target.name, target)
            print(f'{target.relative_to(ROOT)} ({target.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
