#!/usr/bin/env python3
"""在新目录恢复所选作品。Python 3.11+。只访问本作品已固定版本的 GitHub 发行附件。
可用 --list 查看分组，--group all 还原本版全部非重复成果，--offline 使用已有下载。"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, http.client, json, os, re, shutil, stat, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request, zipfile

ARCHIVE = json.loads(r'''{
  "repo": "McLaren-Senna",
  "version": "v1.0.0",
  "folder": "McLaren-Senna-Studio",
  "join": {
    "names": [
      "Senna_4K.mp4.001",
      "Senna_4K.mp4.002",
      "Senna_4K.mp4.003",
      "Senna_4K.mp4.004",
      "Senna_4K.mp4.005",
      "Senna_4K.mp4.006"
    ],
    "sha": "d6aa8590639159acd155c1f6ec4ff526ec69f5f83e2c2dc41cdf79804b0ef45d",
    "size": 2323659915,
    "target": "Senna_Film/Senna_4K.mp4"
  },
  "items": [
    {
      "name": "McLaren_Senna.blend",
      "size": 30689581,
      "sha": "443ae5da10b2dc4c14371387c5e5dc1a8e8d79c7c4ce94ea50ff0a9eb4d6a793",
      "groups": [],
      "target": null
    },
    {
      "name": "McLaren_Senna.glb",
      "size": 193192752,
      "sha": "25bbbd4911c5398bdab4152ccd4dd639ddac4dc5dbc1087aca175eb5b0ca546a",
      "groups": [],
      "target": null
    },
    {
      "name": "McLaren_Senna.html",
      "size": 131077805,
      "sha": "b6a14207e73afc991bd5cfb4a1a489a64d8a0eb5cb25549d38cafe827efe559c",
      "groups": [],
      "target": null
    },
    {
      "name": "McLaren_Senna.mp4",
      "size": 185952584,
      "sha": "372849e0c8a86c3f4d352a10f7f5318ea5bf035e62b3417643d46b92ba24393b",
      "groups": [
        "shorts"
      ],
      "target": "Senna/McLaren_Senna.mp4"
    },
    {
      "name": "McLaren_Senna.pdf",
      "size": 19440511,
      "sha": "7378c39fe0b689def40f35e561c7b481a588b40600b04351a13637c0a7b476c7",
      "groups": [],
      "target": null
    },
    {
      "name": "McLaren_Senna.zip",
      "size": 1016837563,
      "sha": "e0c2a20948aacd280eca79d79071d7745e1f37e35330f6c10d5fc5742cf342ee",
      "groups": [
        "model",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "McLaren_Senna_Model.zip",
      "size": 394594675,
      "sha": "24504ebcabc4934df349659aeee769c90521f909eb32b6cc430369da7090ce0d",
      "groups": [],
      "target": null
    },
    {
      "name": "Senna-Edit-Audio.zip",
      "size": 115877315,
      "sha": "c1233d58f70cc7c938fcce2de640c1489d9cbb9b9b7618f92d29bf183b226ea5",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Film-Source.zip",
      "size": 28030692,
      "sha": "0932d35c710b9566e5c0bc2ceb22bb9bc9836813c9b0a2b640924474492b6948",
      "groups": [
        "edit",
        "source",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Graphics.zip",
      "size": 730763711,
      "sha": "141368c757d26464c77b77199309b9d028065a9b0da4dc6359571b61be2d38a3",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Media-01.zip",
      "size": 535300481,
      "sha": "a17370052eca6122a5f6306e62bbf48046ef11700b703b0a2c37c77c659d24fa",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Media-02.zip",
      "size": 374481652,
      "sha": "d1b72add195460b9bfe3dca6beacb705fbab80fcf03c16bd096b7639d0618e68",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Media-03.zip",
      "size": 336597081,
      "sha": "b83fe9eab477537f12f7b0493f9f929dd9cf3ef53f4e2015810490f5b42ec653",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Media-04.zip",
      "size": 420198753,
      "sha": "e6b45a9414769271ed2997977dca0ce616599f218b5cd36a777615ef233523ee",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Media-05.zip",
      "size": 388238027,
      "sha": "96a3830d8ee1ce09c1eb3367c212d7f6d787c0209347f1be97917209ec701612",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Previews.zip",
      "size": 630350763,
      "sha": "0d2526872ae89ecc92a1511675ab73845fe0cfafbe8692cb26f2c5cf5d4c04b9",
      "groups": [
        "shorts",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Scenes-01.zip",
      "size": 467198772,
      "sha": "229ce3f2148d3c9a35d30ed96a74d3bbd26fec4796c2858cbcc74d3aa3900953",
      "groups": [
        "scenes",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Scenes-02.zip",
      "size": 434632280,
      "sha": "34db41747fbe25393a3912d7cd2e6f50501e38a0676b660f08be99860f4680af",
      "groups": [
        "scenes",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Stills.zip",
      "size": 102039839,
      "sha": "d3260e77f3d2b607afe0e26e47b9cd9a24f91aff7a98ac2858b8cf33c9ca0124",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna-Web.zip",
      "size": 869446804,
      "sha": "ff75750acc9bb01c0dcc421efc6a00a7f7fa39d25a9d2a39b7d334b723349d02",
      "groups": [
        "web",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Senna.zh-CN.srt",
      "size": 2638,
      "sha": "bf4736c4852cf5627834d81ade7c3ceeb701bce65c18b97ee91dfef5ace8e44a",
      "groups": [
        "film"
      ],
      "target": "Senna_Film/Subtitles/Senna.zh-CN.srt"
    },
    {
      "name": "Senna.zh-CN.vtt",
      "size": 2646,
      "sha": "8924ad87625df0e3218047dbc6715cabda44f090208749e13128fcb08d46eb22",
      "groups": [
        "film"
      ],
      "target": "Senna_Film/Subtitles/Senna.zh-CN.vtt"
    },
    {
      "name": "Senna_4K.mp4.001",
      "size": 400000000,
      "sha": "933e9cd95f922750f735ea9ccdab774e03b46d2de85f1052a82a08c3419a7c0e",
      "groups": [
        "master",
        "all"
      ],
      "target": "part"
    },
    {
      "name": "Senna_4K.mp4.002",
      "size": 400000000,
      "sha": "b2d6ed504b3fb4707c25670575e9ddd18ef6742c2b32a947d29553f7489dfb01",
      "groups": [
        "master",
        "all"
      ],
      "target": "part"
    },
    {
      "name": "Senna_4K.mp4.003",
      "size": 400000000,
      "sha": "dcc04de4622563e03091dcbe635693db7551a461f7b6696f5301de659dbdc191",
      "groups": [
        "master",
        "all"
      ],
      "target": "part"
    },
    {
      "name": "Senna_4K.mp4.004",
      "size": 400000000,
      "sha": "f572d097b8c856642900b5c245ef9e4373c22a41515d432c1a285a2a0af87a9b",
      "groups": [
        "master",
        "all"
      ],
      "target": "part"
    },
    {
      "name": "Senna_4K.mp4.005",
      "size": 400000000,
      "sha": "b17516e67a0e613765aa27c80a6634b00cbc4975f07f001e30699fecfafe0158",
      "groups": [
        "master",
        "all"
      ],
      "target": "part"
    },
    {
      "name": "Senna_4K.mp4.006",
      "size": 323659915,
      "sha": "dc88e00e7e4d964d933648a018060ca44ba34acb25f3531b547e3c17aa830e08",
      "groups": [
        "master",
        "all"
      ],
      "target": "part"
    },
    {
      "name": "Senna_P15.pdf",
      "size": 11600613,
      "sha": "0cc46ce5aeb3d0a1cef7ae42157af955269c0b67719908136c38b10d007688fb",
      "groups": [],
      "target": null
    },
    {
      "name": "Senna_Portable.html",
      "size": 64672529,
      "sha": "5fa2deaa9fbfd3197753a96faf14dc4306c0e750177f7a79ac7c369b71b444d7",
      "groups": [],
      "target": null
    },
    {
      "name": "Senna_Showcase_4K.mp4",
      "size": 404592973,
      "sha": "00b20ceec7fb457aff06955810babda2764a2d391588a412751ac909297f839a",
      "groups": [
        "film",
        "all"
      ],
      "target": "Screening/Senna_Showcase_4K.mp4"
    },
    {
      "name": "Senna_V8.zip",
      "size": 34858234,
      "sha": "6bd849b86ec503e3b9d28b05b51ee3f7fd5ec70e0a86dbaa5b4d84a960ce7843",
      "groups": [],
      "target": null
    },
    {
      "name": "Senna_Web_HD.glb",
      "size": 192949232,
      "sha": "38520d5ab37586c33ea4b2669b5a6bdac3c3a7ecd8b5b245f94d7ce56565234f",
      "groups": [
        "exchange",
        "all"
      ],
      "target": "Exchange/Senna_Web_HD.glb"
    },
    {
      "name": "Senna_Web_Portable.glb",
      "size": 95857412,
      "sha": "8a50ec5145eb2b3208bb5fb115a4a93aec640edbea35f6d5d22b6c62b64940b7",
      "groups": [
        "exchange",
        "all"
      ],
      "target": "Exchange/Senna_Web_Portable.glb"
    }
  ]
}''')
FILES = {r['name']: r for r in ARCHIVE['items']}
BASE = 'https://github.com/helloZ10001/{repo}/releases/download/{version}/'.format(**ARCHIVE)
CHUNK = 1024 * 1024

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def valid(path, size, sha):
    return path.is_file() and path.stat().st_size == size and digest(path) == sha

def safe_path(root, key):
    pp = PurePosixPath(key)
    if not key or str(pp) != key or pp.is_absolute() or '..' in pp.parts or '\\' in key or ':' in key:
        raise ValueError('无效文件名 ' + key)
    q = root
    for name in pp.parts:
        if name in ('.', '..') or name.endswith(('.', ' ')) or '\0' in name:
            raise ValueError(key)
        q = q / name
        if q.is_symlink():
            raise ValueError('跳过符号链接 ' + key)
        if q.exists() and getattr(q.lstat(), 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 1024):
            raise ValueError('跳过重解析点 ' + key)
    if not q.resolve().is_relative_to(root):
        raise ValueError(key)
    return q

class AssetOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, target):
        u = urllib.parse.urlsplit(target)
        host = u.hostname or ''
        if (u.scheme != 'https' or u.username or u.password or u.port not in (None,443)
                or not (host == 'github.com' or host.endswith('.githubusercontent.com'))):
            raise ValueError('发行附件跳转到未知来源，已停止')
        return super().redirect_request(req, fp, code, msg, headers, target)

def fetch(item, cache, offline):
    name, size, sha = item['name'], item['size'], item['sha']
    q = safe_path(cache, name)
    if q.exists():
        if not valid(q, size, sha):
            raise ValueError('同名文件校验失败，保留原文件，请移出后重试 ' + str(q))
        return q
    if offline:
        raise FileNotFoundError(str(q))
    cache.mkdir(parents=True, exist_ok=True)
    part = safe_path(cache, name + '.part')
    url = BASE + urllib.parse.quote(name, safe='')
    opener = urllib.request.build_opener(AssetOnly)
    for attempt in range(7):
        start = part.stat().st_size if part.exists() else 0
        if start > size:
            raise ValueError('临时文件超过预期大小 ' + str(part))
        if start == size:
            break
        headers = {'User-Agent':'Exhibition-Archive/1', 'Accept-Encoding':'identity'}
        if start:
            headers['Range'] = f'bytes={start}-'
        try:
            req = urllib.request.Request(url, headers=headers)
            with opener.open(req, timeout=75) as r:
                if r.status == 206:
                    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', r.headers.get('Content-Range',''))
                    if not match or int(match[1]) != start or int(match[3]) != size:
                        raise ValueError('远端分段范围错误')
                elif r.status == 200:
                    start = 0
                else:
                    raise ValueError('下载状态异常 ' + str(r.status))
                with part.open('ab' if start else 'wb') as w:
                    now, mark = start, start
                    while block := r.read(CHUNK):
                        now += len(block)
                        if now > size:
                            raise ValueError('远端文件大小超出清单')
                        w.write(block)
                        if now - mark >= 32 * CHUNK:
                            print(f'  {now/size:.0%}', flush=True)
                            mark = now
            if part.stat().st_size == size:
                break
        except (OSError, http.client.HTTPException) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 404):
                raise RuntimeError(f'{name} HTTP {exc.code}') from None
            if attempt == 6:
                raise RuntimeError('网络或文件写入中断，可重试 ' + name) from None
            print(f'  重试 {attempt+1}', flush=True)
        time.sleep(min(20, 2 ** attempt))
    if not valid(part, size, sha):
        raise ValueError('文件校验失败，请检查临时下载 ' + str(part))
    if q.exists():
        raise FileExistsError(str(q))
    part.replace(q)
    return q

def place(reader, out, expected=None):
    """先在目标同级目录写入临时文件，再原子移入。已修改的文件保持原样。"""
    out.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    exists = out.exists()
    temp = None
    try:
        if not exists:
            temp = tempfile.NamedTemporaryFile(dir=out.parent, prefix='.restore-', delete=False)
        for stream in reader:
            with stream:
                while block := stream.read(CHUNK):
                    h.update(block)
                    if temp:
                        temp.write(block)
        value = h.hexdigest()
        if expected and value != expected:
            raise ValueError('合并校验失败 ' + out.name)
        if exists:
            if not out.is_file() or digest(out) != value:
                raise FileExistsError('保留已有修改，请选择新目录 ' + str(out))
        else:
            temp.close()
            if out.exists():
                raise FileExistsError(str(out))
            Path(temp.name).replace(out)
    finally:
        if temp:
            temp.close()
            Path(temp.name).unlink(missing_ok=True)

def unpack(q, root):
    with zipfile.ZipFile(q) as z:
        names=set()
        for info in z.infolist():
            if info.is_dir():
                continue
            mode = stat.S_IFMT(info.external_attr >> 16)
            key = info.filename
            if mode not in (0, stat.S_IFREG) or key.casefold() in names:
                raise ValueError('无效归档成员 ' + key)
            names.add(key.casefold())
            out = safe_path(root, key)
            place([z.open(info)], out)

def main():
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    ap=argparse.ArgumentParser(description=__doc__)
    groups=sorted(set(g for r in FILES.values() for g in r['groups']))
    ap.add_argument('--list', action='store_true', help='列出分组和所需下载量')
    ap.add_argument('--group', choices=groups, action='append', help='可多次选择，自动去重')
    ap.add_argument('--asset', action='append', choices=sorted(FILES), metavar='NAME', help='按附件名下载到缓存，不展开')
    ap.add_argument('--dest', type=Path, default=Path(ARCHIVE['folder']), help='解压目录，推荐空目录')
    ap.add_argument('--cache', type=Path, help='发行附件目录，默认放在解压目录下的 Downloads 中')
    ap.add_argument('--offline', action='store_true', help='只使用缓存中的文件')
    ap.add_argument('--verify', action='store_true', help='仅验证缓存的文件大小和 SHA-256，无网络请求')
    ap.add_argument('--no-extract', action='store_true', help='仅下载并校验')
    if 'join' in ARCHIVE:
        ap.add_argument('--join', action='store_true', help='离线校验并合并现有的六个母版文件，配合 --cache 使用')
    if ARCHIVE.get('shots'):
        ap.add_argument('--shot', action='append', choices=ARCHIVE['shots'], help='只下载对应镜头，可多次使用')
    args=ap.parse_args()
    if getattr(args,'join',False):
        args.group=['master']
        args.offline=True
    if args.list or not (args.group or args.asset or getattr(args,'shot',None)):
        print(ARCHIVE['repo'], ARCHIVE['version'])
        for g in groups:
            rows=[r for r in FILES.values() if g in r['groups']]
            print(f"{g:12} {len(rows):2} 项  {sum(r['size'] for r in rows)/1e6:10.2f} MB")
        if ARCHIVE.get('shots'):
            print('   '.join(ARCHIVE['shots']))
        print('使用 --group all 恢复当前发行版的全部非重复内容。')
        return
    root=args.dest.resolve()
    cache=(args.cache or root/'Downloads').resolve()
    selected=set(args.group or [])
    shots=set(getattr(args,'shot',None) or [])
    rows=[r for r in FILES.values() if selected.intersection(r['groups']) or r.get('shot') in shots]
    picked=[r for r in FILES.values() if r in rows or r['name'] in (args.asset or [])]
    print(f"共 {len(picked)} 个文件，下载上限 {sum(r['size'] for r in picked)/1e9:.3f} GB")
    parts=[]
    for i, r in enumerate(picked,1):
        name=r['name']
        print(f'[{i}/{len(picked)}] {name}',flush=True)
        q=fetch(r, cache, args.offline or args.verify)
        if r not in rows or args.verify or args.no_extract:
            continue
        if r['target']=='zip':
            unpack(q,root)
        elif r['target']=='part':
            parts.append(q)
        elif r['target']:
            out=safe_path(root,r['target'])
            place([q.open('rb')],out,r['sha'])
    if parts:
        job=ARCHIVE['join']
        if [q.name for q in parts] != job['names']:
            raise ValueError('缺少分卷或次序错误')
        out=safe_path(root,job['target'])
        print('正在合并 ' + out.name,flush=True)
        place((q.open('rb') for q in parts),out,job['sha'])
        if out.stat().st_size != job['size']:
            raise ValueError('母版大小错误')
    print('校验完成', cache if (args.verify or args.no_extract or not rows) else root)

if __name__=='__main__':
    try:
        main()
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as err:
        raise SystemExit(str(err))
