#!/usr/bin/env python3
"""Translate the default character-name pools in RESOURCE.GFF.

The pools are TEXT chunks 0-32 (male), 100-118 (female), 200-207
(thri-kreen), one name per chunk, CRLF-terminated.  The quick-start
party draws its names from here, so translating the pools makes the
fixed party readable.

Usage:
  python3 work/name_pools.py --gff RESOURCE.GFF --textdir text_res \
      --out build/RESOURCE_names.GFF
"""
import argparse
import os
import shutil
import subprocess
import tempfile

GFF_CAT = os.environ.get(
    'GFF_CAT', '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/repos/opends/target/release/gff-cat')

GLYPH_TO_RU = {
    'A': 'А', 'a': 'а', 'B': 'Б', 'b': 'б', 'C': 'В', 'c': 'в',
    'D': 'Г', 'd': 'г', 'E': 'Д', 'e': 'д', 'F': 'Е', 'f': 'е',
    'G': 'Ё', 'g': 'ё', 'H': 'Ж', 'h': 'ж', 'I': 'З', 'i': 'з',
    'J': 'И', 'j': 'и', 'K': 'Й', 'k': 'й', 'L': 'К', 'l': 'к',
    'M': 'Л', 'm': 'л', 'N': 'М', 'n': 'м', 'O': 'Н', 'o': 'н',
    'P': 'О', 'p': 'о', 'Q': 'П', 'q': 'п', 'R': 'Р', 'r': 'р',
    'S': 'С', 's': 'с', 'T': 'Т', 't': 'т', 'U': 'У', 'u': 'у',
    'V': 'Ф', 'v': 'ф', 'W': 'Х', 'w': 'х', 'X': 'Ц', 'x': 'ц',
    'Y': 'Ч', 'y': 'ч', 'Z': 'Ш', 'z': 'ш', '%': 'Щ', '}': 'щ',
    '[': 'Ъ', '~': 'ъ', ']': 'Ы', '@': 'ы', '^': 'Ь', '"': 'ь',
    '`': 'Э', '+': 'э', '{': 'Ю', '#': 'ю', '|': 'Я', '/': 'я',
}
RU_TO_GLYPH = {v: k for k, v in GLYPH_TO_RU.items()}

NAMES = {
    # male pool (0-32)
    'Deestan': 'Дистан', 'Garn': 'Гарн', 'Dag': 'Даг', 'Halton': 'Халтон',
    'Magramar': 'Маграмар', 'Hamonde': 'Хамонде', 'Khamarr': 'Хамарр',
    'Zertus': 'Зертус', 'Aticus': 'Атикус', "T'Sharr": "Т'Шарр",
    "T'Jun": "Т'Джун", 'Borzak': 'Борзак', 'Elstar': 'Элстар',
    'Balthbeorn': 'Балтбеорн', 'Tezral': 'Тезрал', 'Lanthazar': 'Лантазар',
    'Cromwell': 'Кромвелл', "Morbad th'Worst": 'Морбад Злейший',
    'Finster': 'Финстер', 'Ulf': 'Ульф', 'Jaardoon': 'Джардун',
    'Celos': 'Целос', 'Pethius': 'Петиус', 'Shaggy': 'Шэгги',
    'Killer': 'Киллер', "Rick th'Untamed": 'Рик Неукротимый',
    'Cyrus the Great': 'Кир Великий', 'Swat': 'Свот', 'JohnBoy': 'Джонбой',
    'SeanBoy': 'Шонбой', 'HookBoldt': 'Хукболдт',
    'MadDog McClure': 'Бешеный МакКлур', 'Kornec': 'Корнек',
    # female pool (100-118)
    'Sarthana': 'Сартана', 'Shandra': 'Шандра', 'Meggyn': 'Меггин',
    'Yilballa': 'Илбалла', 'Roxpar': 'Рокспар', 'Railune': 'Рейлун',
    'Zulak': 'Зулак', "Y'Lar": "И'Лар", 'Zontorra': 'Зонторра',
    'Lanthazla': 'Лантазла', 'Anathea': 'Анатея', 'Seneca': 'Сенека',
    'Mistra': 'Мистра', 'Alura': 'Алура', 'Ester': 'Эстер',
    'Cenna': 'Ценна', 'Jenna': 'Дженна', 'Berry': 'Берри',
    'Caron the Sure': 'Карон Верный',
    # thri-kreen pool (200-207)
    "T'kir'taap": "Т'кир'таап", "C'lex'at": "К'лекс'ат",
    "Frin'kal'kan": "Фрин'кал'кан", "Myk'tyl'gan": "Мик'тил'ган",
    "Mt'z'pk'tlk": "Мт'з'пк'тлк", "Clk'whrr": "Клк'вхрр",
    "Bzz'klkd'ng": "Бзз'клкд'нг", "Diz'zg'l'spi": "Диз'зг'л'спи",
}


def encode(text):
    out = []
    for ch in text:
        if ch in RU_TO_GLYPH:
            out.append(RU_TO_GLYPH[ch])
        elif ord(ch) < 128:
            out.append(ch)
        else:
            raise ValueError(f'no glyph for {ch!r}')
    return ''.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gff', required=True)
    ap.add_argument('--textdir', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix='ru-names-')
    outdir = os.path.join(tmp, 'text')
    os.makedirs(outdir)

    done = 0
    for name in sorted(os.listdir(args.textdir)):
        if not (name.startswith('TEXT-') and name.endswith('.txt')):
            continue
        raw = open(os.path.join(args.textdir, name), 'rb').read()
        en = raw.decode('latin-1').rstrip('\r\n').rstrip()
        ru = NAMES.get(en)
        if ru is None:
            print(f'  ! no translation for {name}: {en!r}')
            continue
        # keep the original CRLF terminator style
        term = b'\r\n' if raw.endswith(b'\r\n') else b'\n'
        payload = encode(ru).encode('latin-1') + term
        open(os.path.join(outdir, name), 'wb').write(payload)
        done += 1

    r = subprocess.run([GFF_CAT, 'pack-text', args.gff, outdir, '-o', args.out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    print(f'replaced {done} TEXT chunks -> {args.out}')
    shutil.rmtree(tmp)


if __name__ == '__main__':
    main()
