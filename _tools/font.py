"""과학 119 index.html 에 박힌 손글씨 글꼴(나눔손글씨 바른히피) 조각을 페이지 글자에 맞춰 다시 만든다.

페이지 글자를 더하거나 바꾼 뒤(단원 이름, 안내 문구 등) 한 번 돌린다.
조각에 없는 글자는 맑은 고딕으로 떨어져 모양이 섞여 보이기 때문이다.

    python _tools/font.py                 # 기본 경로의 바른히피 ttf 사용
    python _tools/font.py 경로/NanumBaReunHiPi.ttf

밑줄 폴더라 GitHub Pages 에는 올라가지 않는다. 줄바꿈(CRLF)은 그대로 둔다.
"""
import base64
import io
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

PAGE = Path(__file__).resolve().parent.parent / 'index.html'
DEFAULT_TTF = Path.home() / 'Desktop/dev/apps/science-recall/tools/fonts/NanumBaReunHiPi.ttf'
B64 = re.compile(r'(font/woff2;base64,)([A-Za-z0-9+/=]+)')


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ttf = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_TTF
    raw = PAGE.read_bytes().decode('utf-8')
    m = B64.search(raw)
    if not m:
        sys.exit('index.html 에서 woff2 글꼴을 못 찾음')
    rest = raw[:m.start(2)] + raw[m.end(2):]
    want = {ord(c) for c in rest if ord(c) >= 32} | set(range(32, 127))

    font = TTFont(str(ttf))
    cmap = font.getBestCmap()
    have = sorted(u for u in want if u in cmap)
    miss = ''.join(sorted(chr(u) for u in want if u not in cmap and u > 127))

    opts = subset.Options()
    opts.layout_features = ['*']
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=have)
    sub.subset(font)
    font.flavor = 'woff2'
    buf = io.BytesIO()
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode('ascii')

    PAGE.write_bytes((raw[:m.start(2)] + b64 + raw[m.end(2):]).encode('utf-8'))
    hangul = sum(1 for u in have if 0xAC00 <= u <= 0xD7A3)
    print(f'글자 {len(have)}개(한글 {hangul}) · woff2 {len(buf.getvalue()) / 1024:.1f} KB')
    if miss:
        print('글꼴에 없어 맑은 고딕으로 보이는 글자:', miss)


if __name__ == '__main__':
    main()
