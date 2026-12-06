"""Portable, installation-scoped backups. Run from the repository root."""
import argparse, hashlib, json, os, pathlib, subprocess, sys, tarfile
from datetime import datetime, timezone
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.chdir(ROOT)

def installation():
    result = subprocess.run(['docker','compose','config','--format','json'], check=True, capture_output=True)
    config = json.loads(result.stdout)
    return config['name']

def compose(*args, **kwargs):
    return subprocess.run(['docker','compose',*args], check=True, **kwargs)

COMMANDS = {
 'postgres.dump': ('db', ['sh','-c','exec pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc']),
 'mongo.archive.gz': ('mongodb', ['sh','-c','exec mongodump --host=127.0.0.1 --username="$MONGO_INITDB_ROOT_USERNAME" --password="$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase=admin --db="$MONGO_INITDB_DATABASE" --archive --gzip']),
 'media.tar': ('backend', ['tar','-C','/app/media','-cf','-','.']),
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['backup','restore'])
    parser.add_argument('directory', type=pathlib.Path)
    parser.add_argument('--confirm-installation', help='Required for restore; must equal current Compose project name')
    args=parser.parse_args(); name=installation(); directory=args.directory.resolve()
    if args.action=='backup':
        directory.mkdir(parents=True, exist_ok=False)
        hashes={}
        for filename,(service,command) in COMMANDS.items():
            path=directory/filename
            with path.open('wb') as output: compose('exec','-T',service,*command,stdout=output)
            hashes[filename]=hashlib.sha256(path.read_bytes()).hexdigest()
        (directory/'manifest.json').write_text(json.dumps({'installation':name,'created':datetime.now(timezone.utc).isoformat(),'sha256':hashes},indent=2))
        print('Backup verified:',name)
    else:
        meta=json.loads((directory/'manifest.json').read_text())
        if args.confirm_installation!=name or meta['installation']!=name:
            parser.error('Restore blocked: installation does not match the explicit confirmation and backup manifest.')
        for filename in COMMANDS:
            if hashlib.sha256((directory/filename).read_bytes()).hexdigest()!=meta['sha256'].get(filename):
                parser.error('Restore blocked: backup checksum mismatch.')
        with tarfile.open(directory/'media.tar') as archive:
            if any(pathlib.PurePosixPath(m.name).is_absolute() or '..' in pathlib.PurePosixPath(m.name).parts
                   or m.issym() or m.islnk() or not (m.isfile() or m.isdir()) for m in archive.getmembers()):
                parser.error('Restore blocked: unsafe media archive member.')
        # Only this Compose project is stopped. Database servers stay running.
        compose('stop','backend','expirador_pedidos','recordatorios_carrito')
        try:
            with (directory/'postgres.dump').open('rb') as source:
                compose('exec','-T','db','sh','-c','exec pg_restore --clean --if-exists --no-owner -U "$POSTGRES_USER" -d "$POSTGRES_DB"',stdin=source)
            with (directory/'mongo.archive.gz').open('rb') as source:
                compose('exec','-T','mongodb','sh','-c','exec mongorestore --host=127.0.0.1 --username="$MONGO_INITDB_ROOT_USERNAME" --password="$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase=admin --nsInclude="$MONGO_INITDB_DATABASE.*" --drop --archive --gzip',stdin=source)
            compose('run','--rm','-T','--no-deps','backend','python','-c',
                "from pathlib import Path; import shutil; p=Path('/app/media').resolve(); assert str(p)=='/app/media'; "
                "[(shutil.rmtree(c) if c.is_dir() and not c.is_symlink() else c.unlink()) for c in p.iterdir()]")
            with (directory/'media.tar').open('rb') as source:
                compose('run','--rm','-T','--no-deps','backend','tar','-C','/app/media','-xf','-',stdin=source)
        finally:
            compose('up','-d','--wait','backend','expirador_pedidos','recordatorios_carrito')
        print('Restore completed:',name)

if __name__=='__main__': main()
