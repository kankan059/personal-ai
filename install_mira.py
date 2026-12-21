"""Install Mira locally. Run via Setup.cmd on Windows x64."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess, sys, time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
CHUNK = 16 * 1024**2

def valid(path, record):
    if not path.is_file() or path.stat().st_size != record['size']:
        return False
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest() == record['sha256']

def fetch(name, record):
    target = (ROOT / name).resolve()
    if not target.is_relative_to(ROOT) or not record['url'].startswith(('https://huggingface.co/', 'https://github.com/', 'https://cdn.freesound.org/')):
        raise ValueError(name)
    if valid(target, record):
        return
    print('Downloading', name, flush=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + '.part')
    size = record['size']
    if part.exists() and part.stat().st_size >= size:
        if valid(part, record):
            part.replace(target)
            return
        part.unlink()
    while not part.exists() or part.stat().st_size < size:
        start = part.stat().st_size if part.exists() else 0
        end = min(start + CHUNK, size) - 1
        for attempt in range(6):
            try:
                headers = {'User-Agent': 'Mira-Windows-Setup/8.1'}
                if start or size > CHUNK:
                    headers['Range'] = f'bytes={start}-{end}'
                url = record['url']
                if attempt % 2 and 'huggingface.co/' in url:
                    url += '?download=true'
                with urlopen(Request(url, headers=headers), timeout=100) as r:
                    if r.status == 206:
                        if r.headers.get('Content-Range') != f'bytes {start}-{end}/{size}':
                            raise IOError('Unexpected byte range')
                        data = r.read(CHUNK+1)
                        if len(data) != end-start+1:
                            raise IOError('Incomplete range')
                        with part.open('ab') as f:
                            f.write(data)
                    elif r.status == 200:
                        with part.open('wb') as f:
                            shutil.copyfileobj(r, f, 1024**2)
                        if part.stat().st_size != size:
                            raise IOError('Incomplete download')
                    else:
                        raise IOError('Unexpected server response')
                break
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(2**attempt)
    if not valid(part, record):
        part.unlink()
        raise ValueError('Checksum failed for ' + name + '. Rerun Setup.cmd.')
    part.replace(target)

def assets():
    records = json.loads((ROOT/'models.lock.json').read_text('utf8'))
    for name, record in records.items():
        fetch(name, record)
    print(len(records), 'assets verified.')

def main():
    os.chdir(ROOT)
    if sys.prefix == sys.base_prefix:
        raise RuntimeError('Run Setup.cmd to create a virtual environment.')
    pip = [sys.executable, '-m', 'pip', 'install', '--disable-pip-version-check']
    subprocess.run(pip + ['-r', 'requirements.txt'], check=True)
    subprocess.run(pip + ['--no-deps','--upgrade','--target','vaddeps','silero-vad==6.3'], check=True)
    assets()
    import brain
    brain.ensure_ollama()
    exe = shutil.which('ollama.exe') or str(Path(os.environ['LOCALAPPDATA'])/'Programs/Ollama/ollama.exe')
    installed = {m['name'] for m in brain.request('tags')['models']}
    for name in brain.mem.MODELS:
        if name not in installed:
            subprocess.run([exe, 'pull', name], check=True, env=dict(os.environ, OLLAMA_HOST='127.0.0.1:11434'))
    subprocess.run([sys.executable,'-X','utf8','mira_v4.py','--test'],check=True)

if __name__ == '__main__':
    main()
