"""Build one Windows desktop executable from the offline release page (Python 3.11+)."""
from pathlib import Path
import argparse, gzip, hashlib, os, shutil, subprocess, tempfile
here = Path(__file__).resolve().parent
out = here.parent / 'SecondCourt' / 'Saved' / 'Portable'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--page', type=Path, default=out / 'House307.html')
parser.add_argument('--out', type=Path, default=out / 'SecondCourt.exe')
args = parser.parse_args()
page = args.page.resolve(strict=True)
target = args.out.resolve()
if target.suffix.lower() != '.exe' or page.suffix.lower() != '.html':
    raise SystemExit('Expected an HTML source and EXE output path')
if os.name != 'nt':
    raise SystemExit('Build on Windows with .NET Framework 4.8 installed.')
candidates = [Path(os.environ['WINDIR']) / 'Microsoft.NET' / arch / 'v4.0.30319' / 'csc.exe'
              for arch in ('Framework64', 'Framework')]
compiler = next((p for p in candidates if p.is_file()), None)
if not compiler:
    raise SystemExit('Missing Microsoft .NET Framework C# compiler (csc.exe)')
with page.open('rb') as stream:
    fingerprint = hashlib.file_digest(stream, 'sha256').hexdigest()
target.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=target.parent, prefix='sc-build-') as tmp:
    work = Path(tmp)
    with page.open('rb') as src, (work / 'Game.gz').open('wb') as dest:
        with gzip.GzipFile(filename='', mode='wb', fileobj=dest, compresslevel=4, mtime=0) as pack:
            shutil.copyfileobj(src, pack, length=1024*1024)
    (work / 'Payload.cs').write_text(
        'internal static class Payload { public const string Digest = "' + fingerprint +
        '"; public const long Length = ' + str(page.stat().st_size) + 'L; }\n', encoding='ascii')
    for name in ('SecondCourt.cs','Plate307.ico'):
        shutil.copyfile(here / name, work / name)
    subprocess.run([str(compiler), '/target:winexe', '/platform:anycpu', '/optimize+', '/debug-',
                    '/nologo', '/codepage:65001', '/win32icon:Plate307.ico', '/warnaserror+',
                    '/out:SecondCourt.exe','/resource:Game.gz,SecondCourt.Offline',
                    '/reference:System.Windows.Forms.dll','/reference:System.IO.Compression.dll',
                    'SecondCourt.cs', 'Payload.cs'], cwd=work, check=True)
    binary = work / 'SecondCourt.exe'
    subprocess.run([str(binary), '--check'], check=True, timeout=120)
    os.replace(binary, target)
print('Verified bundled HTML', fingerprint, 'EXE bytes', target.stat().st_size)
