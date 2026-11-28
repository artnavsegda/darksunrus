#!/usr/bin/env python3
"""Translate the DSUN.EXE spell-name table in place.

The table is a packed block of NUL-terminated names.  The engine indexes
spells by offset, so every replacement is padded with spaces to the
exact original length.
"""
import argparse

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
    'BURNING HANDS': 'ОГН. ЛАДОНИ',
    'CHARM PERSON': 'ОЧАРОВАНИЕ',
    'CHILL TOUCH': 'ЛЕД. КАСАН.',
    'COLOR SPRAY': 'ЦВЕТ. ВСПЫШ',
    'ENLARGE': 'УВЕЛИЧ.',
    'GAZE REFLECTION': 'ОТРАЖ. ВЗГЛЯДА',
    'GREASE': 'МАСЛО',
    'MAGIC MISSILE': 'МАГ. СНАРЯД',
    'SHOCKING GRASP': 'ЭЛ. КАСАНИЕ',
    'WALL OF FOG': 'СТЕНА ТУМ.',
    'BLUR': 'БЛУР',
    'DETECT INVISIBILITY': 'ВИДЕТЬ НЕВИД.',
    'FLAMING SPHERE': 'ПЛАМ. СФЕРА',
    'FOG CLOUD': 'ТУМАН',
    'GLITTERDUST': 'БЛЕСТКИ',
    'ACID ARROW': 'КИСЛ. СТР.',
    'MIRROR IMAGE': 'ЗЕРК. ОБРАЗ',
    'PROTECTION FROM PARALYSIS': 'ЗАЩИТА ОТ ПАРАЛИЧА',
    'SCARE': 'ИСПУГ',
    'STINKING CLOUD': 'ЗЛОВОН. ОБЛАКО',
    'WEB': 'СЕТ',
    'BLINK': 'МИГ',
    'DISPEL MAGIC': 'ИЗГН. МАГИИ',
    'FIREBALL': 'ОГН. ШАР',
    'FLAME ARROW': 'ОГН. СТРЕЛА',
    'HASTE': 'УСКОР',
    'HOLD PERSON': 'УДЕРЖАНИЕ',
    'HOLD UNDEAD': 'УДЕРЖ. НЕЖ.',
    'LIGHTNING BOLT': 'МОЛНИЯ',
    'MINUTE METEORS': 'МАЛ. МЕТЕОРЫ',
    'MINOR MALISON': 'МАЛ. ПРОКЛ.',
    'MONSTER SUMMONING I': 'ПРИЗЫВ МОНСТРОВ 1',
    "PROT'N FROM NORMAL MISSILES": 'ЗАЩИТА ОТ СНАРЯДОВ',
    'SLOW': 'МЕДЛ',
    'SPIRIT ARMOR': 'ДУХ. БРОНЯ',
    'VAMPIRIC TOUCH': 'ВАМП. КАСАНИЕ',
    'CHARM MONSTER': 'ОЧАР. МОНСТРА',
    'CONFUSION': 'ЗАМЕШАТ.',
    'BLACK TENTACLES': 'ЧЕРН. ЩУПАЛЬЦА',
    'FEAR': 'УЖАС',
    'FIRE SHIELD': 'ОГН. ЩИТ',
    'ICE STORM': 'ЛЕД. БУРЯ',
    'IMPROVED INVISIBILITY': 'ЛУЧШ. НЕВИДИМОСТЬ',
    'M. GLOBE OF INVULNERABILITY': 'МАЛ. СФЕРА ЗАЩИТЫ',
    'MINOR SPELL TURNING': 'МАЛ. ОТРАЖЕНИЕ',
    'MONSTER SUMMONING II': 'ПРИЗЫВ МОНСТРОВ 2',
    'RAINBOW PATTERN': 'РАДУЖ. УЗОР',
    'SOLID FOG': 'ТУМАН',
    'STONESKIN': 'КАМ. КОЖА',
    'TURN PEBBLE INTO BOULDER': 'КАМЕНЬ В ВАЛУН',
    'WALL OF FIRE': 'СТЕНА ОГНЯ',
    'WALL OF ICE': 'СТЕНА ЛЬДА',
    'CHAOS': 'ХАОС',
    'CLOUDKILL': 'СМЕРТЬ',
    'CONE OF COLD': 'КОНУС ХОЛОДА',
    'CONJURE ELEMENTAL': 'ПРИЗЫВ ЭЛЕМ.',
    'DISMISSAL': 'ИЗГНАНИЕ',
    'FEEBLEMIND': 'СЛАБОУМИЕ',
    'HOLD MONSTER': 'УДЕРЖ. МОН.',
    'LOWER RESISTANCE TO MAGIC': 'СНИЖ. СОПРОТИВЛ.',
    'MONSTER SUMMONING III': 'ПРИЗЫВ МОНСТРОВ 3',
    'SUMMON SHADOW': 'ПРИЗЫВ ТЕНИ',
    'WALL OF FORCE': 'СТЕНА СИЛЫ',
    'WALL OF STONE': 'СТЕНА КАМНЯ',
    'BLESS': 'БЛАГО',
    'CURSE': 'ПРОКЛ',
    'CURE LIGHT WOUNDS': 'ЛЕЧ. ЛЕГК. РАН',
    'CAUSE LIGHT WOUNDS': 'ПРИЧ. ЛЕГК. РАН',
    'ENTANGLE': 'ОПУТАТЬ',
    'INVISIBILITY TO UNDEAD': 'НЕВИД. ДЛЯ НЕЖ.',
    'MAGICAL STONE': 'МАГ. КАМЕНЬ',
    'PROTECTION FROM EVIL': 'ЗАЩИТА ОТ ЗЛА',
    'REMOVE FEAR': 'СНЯТЬ СТРАХ',
    'CAUSE FEAR': 'СТРАХ',
    'SHILLELAGH': 'ШИЛЛЕЛА',
    'AID': 'ПОМ',
    'BARKSKIN': 'КОРА',
    'CHARM PERSON OR MAMMAL': 'ОЧАР. СУЩЕСТВО',
    'DUST DEVIL': 'ПЫЛ. ВИХРЬ',
    'FIND TRAPS': 'ПОИСК ЛОВ.',
    'FLAME BLADE': 'ОГН. КЛИНОК',
    'RESIST FIRE': 'СОПР. ОГНЮ',
    'RESIST COLD': 'СОПР. ХОЛ.',
    'SPIRITUAL HAMMER': 'ДУХ. МОЛОТ',
    'CONJURE LESSER AIR ELEMENTAL': 'МАЛ. ЭЛЕМ. ВОЗДУХА',
    'CONJURE LESSER FIRE ELEMENTAL': 'МАЛ. ЭЛЕМ. ОГНЯ',
    'CONJURE LESSER EARTH ELEMENTAL': 'МАЛ. ЭЛЕМ. ЗЕМЛИ',
    'CONJURE LESSER WATER ELEMENTAL': 'МАЛ. ЭЛЕМ. ВОДЫ',
    'CURE BLINDNESS OR DEAFNESS': 'ЛЕЧ. СЛЕП. ГЛУХ.',
    'CAUSE BLINDNESS OR DEAFNESS': 'ПРИЧ. СЛЕП. ГЛУХ.',
    'CURE DISEASE': 'ЛЕЧ. БОЛЕЗНИ',
    'CAUSE DISEASE': 'ПРИЧ. БОЛЕЗНЬ',
    'MAGICAL VESTMENTS': 'МАГ. ОБЛАЧЕНИЕ',
    'NEGATIVE PLANE PROTECTION': 'ЗАЩ. ОТ НЕГ. ПЛАНА',
    'PRAYER': 'МОЛИТ',
    'PROTECTION FROM FIRE': 'ЗАЩИТА ОТ ОГНЯ',
    'REMOVE CURSE': 'СНЯТЬ ПРОКЛ.',
    'BESTOW CURSE': 'ПРОКЛЯТЬ',
    'REMOVE PARALYSIS': 'СНЯТЬ ПАРАЛИЧ',
    'SUMMON INSECTS': 'ПРИЗЫВ НАСЕК.',
    'ABJURE': 'ИЗГН.',
    'BLOOD FLOW': 'КРОВОТОК',
    'CLOAK OF BRAVERY': 'ПЛАЩ ХРАБРОСТИ',
    'CLOAK OF FEAR': 'ПЛАЩ СТРАХА',
    'CONDENSE': 'СГУЩЕНИЕ',
    'CURE SERIOUS WOUNDS': 'ЛЕЧ. СЕРЬЕЗ. РАН',
    'CAUSE SERIOUS WOUNDS': 'ПРИЧ. СЕРЬЕЗ. РАН',
    'DEHYDRATE': 'ОБЕЗВОЖ.',
    'DUST CLOUD': 'ПЫЛЬ',
    'FOCUS HEAT': 'КОНЦ. ЖАРА',
    'FREE ACTION': 'СВОБОДА',
    'NEUTRALIZE POISON': 'НЕЙТР. ЯД',
    'PRODUCE FIRE': 'СОЗД. ОГОНЬ',
    "PROT'N FROM EVIL 10' RAD.": "ЗАЩ. ОТ ЗЛА 10'",
    'PROTECTION FROM LIGHTNING': 'ЗАЩИТА ОТ МОЛНИЙ',
    'CONJURE AIR ELEMENTAL': 'ПРИЗЫВ ЭЛ. ВОЗД.',
    'CONJURE FIRE ELEMENTAL': 'ПРИЗЫВ ЭЛ. ОГНЯ',
    'CONJURE EARTH ELEMENTAL': 'ПРИЗЫВ ЭЛ. ЗЕМЛИ',
    'CONJURE WATER ELEMENTAL': 'ПРИЗЫВ ЭЛ. ВОДЫ',
    'CURE CRITICAL WOUNDS': 'ЛЕЧ. КРИТ. РАН',
    'CAUSE CRITICAL WOUNDS': 'ПРИЧ. КРИТ. РАН',
    'DEFLECTION': 'ОТКЛОНЕНИЕ',
    'DISPEL EVIL': 'ИЗГН. ЗЛА',
    'FLAME STRIKE': 'ОГН. УДАР',
    'INSECT PLAGUE': 'НАСЕКОМЫЕ',
    'IRONSKIN': 'ЖЕЛКОЖА',
    'QUICKSAND': 'ЗЫБУЧКА',
    # spell-screen labels
    'CHOOSE A SPELL,': 'ВЫБЕРИ ЗАКЛ.,',
    'LEARN': 'УЧИТЬ',
    'IS LEARNED!': 'ИЗУЧЕНО!',
    "YOU HAVEN'T CHOSEN": 'НЕ ВЫБРАНО',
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
    ap.add_argument('--exe', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    data = bytearray(open(args.exe, 'rb').read())
    ok = 0
    for en, ru in NAMES.items():
        needle = en.encode('latin-1') + b'\x00'
        enc = encode(ru).encode('latin-1')
        if len(enc) > len(en):
            print(f'  ! too long: {en!r} -> {ru!r} ({len(enc)} > {len(en)})')
            continue
        pos = 0
        hits = 0
        while True:
            i = data.find(needle, pos)
            if i < 0:
                break
            pos = i + 1
            if i > 0 and data[i - 1] != 0:
                continue
            data[i:i + len(en)] = enc.ljust(len(en), b' ')
            hits += 1
        if hits == 0:
            print(f'  ! not found: {en!r}')
        ok += hits
    open(args.out, 'wb').write(data)
    print(f'patched {ok} spell-name occurrences -> {args.out}')


if __name__ == '__main__':
    main()
