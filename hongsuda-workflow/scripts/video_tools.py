"""Local entry points for the deployed video tools; no credentials required."""
from pathlib import Path
import argparse
import os
import runpy
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'vendor'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['doctor', 'download', 'tts', 'batch'])
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    rest = args.arguments
    if args.command == 'doctor':
        missing = []
        for tool in ['ffmpeg', 'ffprobe', 'node']:
            found = shutil.which(tool)
            print(f'{tool}: {found or "MISSING"}')
            if not found:
                missing.append(tool)
        import yt_dlp.version
        import edge_tts
        print('yt-dlp:', yt_dlp.version.__version__)
        print('edge-tts:', edge_tts.__version__)
        return 1 if missing else 0
    if args.command == 'download':
        target = ROOT / 'runtime' / 'downloads'
        target.mkdir(parents=True, exist_ok=True)
        sys.argv = ['yt-dlp', '--no-cache-dir', '--paths', str(target), *rest]
        runpy.run_module('yt_dlp', run_name='__main__')
    elif args.command == 'tts':
        sys.argv = ['edge-tts', *rest]
        runpy.run_module('edge_tts', run_name='__main__')
    else:
        env = dict(os.environ)
        env['PYTHONPATH'] = str(ROOT / 'vendor') + os.pathsep + env.get('PYTHONPATH', '')
        return subprocess.call([sys.executable, str(ROOT / 'workflows' / 'account026.py'), *rest], env=env)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
