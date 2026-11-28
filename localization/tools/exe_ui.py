#!/usr/bin/env python3
"""Patch visible UI strings in DSUN.EXE with 7-bit Russian.

The game draws UI text with FONT 100, whose Latin codes were repurposed
for Cyrillic.  English UI strings therefore turn into pseudo-Cyrillic.
This tool overwrites the visible ones with encoded Russian in place.

Each entry is (offset, english, russian).  The offset is the exact byte
position of the NUL-terminated string in DSUN.EXE; it is verified
against `english` before patching.  Encoded Russian must fit.
"""
import argparse
import sys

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

# (english, russian) — every NUL-terminated occurrence is patched
UI_STRINGS = [
    # game menu
    ('SAVE', 'СОХР'),
    ('QUIT', 'ВЫХД'),
    ('CANCEL', 'ОТМЕНА'),
    ('LOAD/RESTART GAME', 'ЗАГР - НОВАЯ ИГРА'),
    ('LOAD/SAVE GAME', 'ЗАГР - СОХР'),
    ('LOAD', 'ЗАГР'),
    ('RESTART', 'СНАЧАЛА'),
    ('EXIT GAME?', 'ВЫЙТИ?'),
    ('EXIT: SAVE GAME?', 'ВЫЙТИ С СОХР?'),
    ('GAME MENU', 'МЕНЮ ИГРЫ'),
    ('RETURN TO GAME', 'ВЕРНУТЬСЯ'),
    ('SET PREFERENCES', 'НАСТРОЙКИ'),
    ('ABOUT', 'ИНФО'),
    ('BALANCED', 'СРЕДНЕ'),
    ('HARD', 'ТРУД'),
    ('HIDEOUS', 'УЖАС'),
    # character sheet labels
    ('AC: %2d', 'ЗЩ: %2d'),
    ('DAM: ', 'УРН: '),
    ('NAME:', 'ИМЯ:'),
    ('LEVEL: %d', 'УРОВ: %d'),
    ('STR:', 'СИЛ:'),
    ('DEX:', 'ЛВК:'),
    ('CON:', 'ТЕЛ:'),
    ('INT:', 'ИНТ:'),
    ('WIS:', 'МДР:'),
    ('CHR:', 'ХАР:'),
    ('PSI DISCIPLINES', 'ПСИ-ДИСЦИПЛИНЫ'),
    ('EXP: ', 'ОПЫТ:'),
    ('USEABLE BY:', 'ИСПОЛЬЗУЕТ:'),
    ('NO ONE', 'НИКТО'),
    ('HD: %d', 'ЗД: %d'),
    ('%C%C%CHP:', '%C%C%CЖЗ:'),
    ('%C%C%CPSI:', '%C%C%CПСИ:'),
    ('INACTIVE CHARACTER', 'НЕАКТИВЕН'),
    # race
    ('MALE', 'МУЖ'),
    ('FEMALE', 'ЖЕН'),
    ('HUMAN', 'ЛЮДИ'),
    ('DWARF', 'ГНОМ'),
    ('ELF', 'ЭЛФ'),
    ('HALF-ELF', 'ПОЛУЭЛЬФ'),
    ('HALF-GIANT', 'ПОЛУГИГАНТ'),
    ('HALFLING', 'ХАФЛИНГ'),
    ('MUL', 'МУЛ'),
    ('THRI-KREEN', 'ТРИ-КРИН'),
    # class
    ('CLERIC', 'ЖРЕЦ'),
    ('DRUID', 'ДРУИД'),
    ('FIGHTER', 'ВОИН'),
    ('GLADIATOR', 'ГЛАДИАТОР'),
    ('PRESERVER', 'ХРАНИТЕЛЬ'),
    ('PSIONICIST', 'ПСИОНИК'),
    ('RANGER', 'РЕЙНДЖ'),
    ('THIEF', 'ВОР'),
    # alignment
    ('LAWFUL GOOD', 'ЗАК. ДОБРО'),
    ('LAWFUL NEUTRAL', 'ЗАК. НЕЙТР.'),
    ('LAWFUL EVIL', 'ЗАК. ЗЛО'),
    ('NEUTRAL GOOD', 'НЕЙТР. ДОБРО'),
    ('TRUE NEUTRAL', 'ИСТ. НЕЙТР.'),
    ('NEUTRAL EVIL', 'НЕЙТР. ЗЛО'),
    ('CHAOTIC GOOD', 'ХАОС. ДОБРО'),
    ('CHAOTIC NEUTRAL', 'ХАОС. НЕЙТР.'),
    ('CHAOTIC EVIL', 'ХАОС. ЗЛО'),
    # status
    ('Stunned', 'Оглушён'),
    ('Out Cold', 'Без созн'),
    ('Dying', 'Умир.'),
    ('Dead', 'Труп'),
    ('Animated', 'Зомби'),
    ('Petrified', 'Окаменел'),
    ('Gone', 'Ушёл'),
    # yes/no options
    ('YES', 'ДА'),
    ('NO', 'НЕ'),
    ('Yes', 'Да'),
    # movement / status messages
    ('NO PATH FROM HERE', 'НЕТ ПУТИ'),
    ('TOO FAR AWAY', 'ДАЛЕКО'),
    ('NO LINE OF SIGHT', 'НЕТ ОБЗОРА'),
    ('problem with links', 'ОШИБКА СВЯЗИ'),
    ("END %Fs's MOVE", '%Fs: ХОД'),
    ('END MOVE', 'ХОД'),
    ('END TURN', 'ХОД'),
    ('GUARD', 'СТРАЖ'),
    ('WAIT', 'ЖДИ'),
    ("THERE'S A SECRET DOOR!", 'ТАЙНАЯ ДВЕРЬ!'),
    ('THE DOOR IS LOCKED', 'ДВЕРЬ ЗАПЕРТА'),
    ("THE DOOR WON'T OPEN", 'ДВЕРЬ НЕ ОТКР.'),
    ('Default Name', 'ИМЯ ПО УМОЛЧ.'),
    ('NO RESTING DURING COMBAT', 'НЕЛЬЗЯ ОТДЫХАТЬ В БОЮ'),
    ('THE PARTY RESTS', 'ОТРЯД ОТДЫХАЕТ'),
    # prompts
    ('Okay', 'ОК'),
    ('Move : %d', 'ХОД : %d'),
    ('Answer Yes or No', 'ОТВЕТЬ ДА ИЛИ НЕ'),
    ('Continue', 'ДАЛЕЕ'),
    ('NO CHARACTERS AVAILABLE', 'НЕТ ПЕРСОНАЖЕЙ'),
    ('DELETE THIS PERSON?', 'УДАЛИТЬ ПЕРСОНАЖА?'),
    ('NO MEMORY', 'НЕТ ПАМ.'),
    ('PLEASE WAIT', 'ПОДОЖДИТЕ'),
    ('Press continue', 'ЖМИТЕ ДАЛЕЕ'),
    # materials
    ('Wooden', 'Древ.'),
    ('Bone', 'Кост'),
    ('Stone', 'Камен'),
    ('Obsidian', 'Обсидиан'),
    ('Metal', 'Метал'),
    ('Leather', 'Кожа'),
    # equipment slots
    ('RIGHT HAND', 'ПРАВ.РУКА'),
    ('LEFT HAND', 'ЛЕВ.РУКА'),
    ('FINGER', 'ПАЛЕЦ'),
    ('WAIST', 'ПОЯС'),
    ('LEGS', 'НОГИ'),
    ('HEAD', 'ГОЛ'),
    ('NECK', 'ШЕЯ'),
    ('CHEST', 'ГРУДЬ'),
    ('CLOAK', 'ПЛАЩ'),
    ('FOOT', 'НОГА'),
    ('BACKPACK', 'РЮКЗАК'),
    ('BACKPACK FULL', 'РЮКЗАК ПОЛОН'),
    ('BOX', 'ЯЩ'),
    ('BAG', 'СУМ'),
    ('STORE', 'СКЛАД'),
    ('ARM', 'РУК'),
    ('AMMO', 'БОЕП'),
    ('MISSILE', 'МЕТАТ'),
    # inventory buttons / messages
    ('DROP', 'БРОС'),
    ('DUAL', 'ДВОЙ'),
    ('OKAY', 'ОК'),
    ('NEW', 'НОВ'),
    ('ADD', 'ДОБ'),
    ('EDIT NAME', 'ИМЯ'),
    ('DELETE CHARS', 'УДАЛИТЬ'),
    ('MAXIMUM CHARACTERS:', 'МАКС. ПЕРСОНАЖЕЙ:'),
    ('DROP THIS CHARACTER?', 'УДАЛИТЬ ПЕРСОНАЖА?'),
    ("LAST ONE: CAN'T DROP", 'ПОСЛЕДНИЙ: НЕЛЬЗЯ'),
    ('TOO BIG TO CARRY', 'СЛИШКОМ БОЛЬШОЙ'),
    ('TOO MANY ITEMS TO CARRY', 'СЛИШКОМ МНОГО ВЕЩЕЙ'),
    ('YOU FIND %u$', 'НАШЛИ %u$'),
    ('YOU GET %u$', 'ВЗЯЛИ %u$'),
    ("CAN'T USE ITEM W/ITEM IN A %Fs", 'НЕЛЬЗЯ: ЗАНЯТО %Fs'),
    ('Too big to carry', 'Слишком большой'),
    ("Thrikreen can't use", 'Три-крин не может'),
    ('Cannot use this item', 'Нельзя использовать'),
    ('This item cannot be readied', 'Нельзя подготовить'),
    ('Cannot put container in bag', 'Нельзя в сумку'),
    ('Cannot put container in box', 'Нельзя в ящик'),
    ('Too heavy a load to carry', 'Слишком тяжёлый груз'),
    ('Too many items to carry', 'Слишком много вещей'),
    ('Two handed weapon in use', 'Двуручное оружие'),
    ('Cannot use two heavy weapons', 'Два тяжёлых оружия'),
    ('Need two free hands', 'Нужны две руки'),
    ('Cannot use two shields', 'Два щита нельзя'),
    ('Item grafted on', 'Предмет врос'),
    ("I can't hear you", 'Не слышу'),
    ("I've got a banana in my ear", 'Банан в ухе'),
    # party / leader
    ('PRESS RIGHT MOUSE BUTTON', 'ПРАВАЯ КНОПКА МЫШИ'),
    ('%Fs IS LEADER', '%Fs - ЛИДЕР'),
    ('SELECT %Fs', 'ВЫБОР %Fs'),
    ('MAKE %Fs LEADER', '%Fs - ЛИДЕР'),
    ('COMPUTER CONTROL IS LOCKED', 'УПРАВЛЕНИЕ ЗАБЛОКИРОВАНО'),
    ('COMPUTER CONTROL IS OFF', 'УПРАВЛЕНИЕ ВЫКЛ'),
    ('COMPUTER CONTROL IS ON', 'УПРАВЛЕНИЕ ВКЛ'),
    ("CAN'T ADD CHARS IN COMBAT", 'НЕЛЬЗЯ В БОЮ'),
    ("CAN'T CHANGE LEADER IN COMBAT", 'НЕЛЬЗЯ В БОЮ'),
    # combat / spells
    ('NO WEAPON IN HAND', 'НЕТ ОРУЖИЯ'),
    ('YOU NEED TO REST', 'НУЖЕН ОТДЫХ'),
    ('YOU WERE HIT', 'ВАС РАНИЛИ'),
    ('YOU CANNOT CAST SPELLS', 'НЕЛЬЗЯ КОЛДОВАТЬ'),
    ('TURN UNDEAD', 'ИЗГНАТЬ'),
    ("CAN'T START THAT PSIONIC", 'НЕЛЬЗЯ ЭТО'),
    ('ZERO LEVEL %d SPELLS TO CAST', 'ЗАКЛИНАНИЙ: %d'),
    ('%d LEVEL %d SPELL%FsTO CAST', '%d УР. %d ЗАКЛ.'),
    ('HIT POINTS: CURRENT/MAX', 'ЖИЗНИ: ТЕК-МАКС'),
    ('PSIONIC POINTS: CURRENT/MAX', 'ПСИ: ТЕК-МАКС'),
    ('CURRENT STATUS', 'СОСТОЯНИЕ'),
    ('VIEW CHARACTER', 'ПЕРСОНАЖ'),
    ('VIEW INVENTORY', 'ИНВЕНТАРЬ'),
    ('CAST SPELL/USE PSIONIC', 'ЗАКЛИНАНИЕ-ПСИ'),
    ('CURRENT SPELL EFFECTS', 'ЭФФЕКТЫ ЗАКЛ.'),
    ('MEMORIZE SPELLS', 'УЧИТЬ ЗАКЛ.'),
    ('TOGGLE SPELLS & PSIONICS', 'ЗАКЛ. И ПСИ'),
    ('SELECT SPELL LEVEL', 'УРОВЕНЬ ЗАКЛ.'),
    ('SELECT PSIONIC DISCIPLINE', 'ДИСЦИПЛИНА ПСИ'),
    ('ONLY ACTIVE CHAR CAN CAST', 'ТОЛЬКО АКТИВНЫЙ'),
    ('LEVEL %d', 'УР. %d'),
    # save / load messages
    ('SAVING GAME', 'СОХРАНЕНИЕ'),
    ('GAME SAVED', 'СОХРАНЕНО'),
    ('LOADING GAME', 'ЗАГРУЗКА'),
    ('Failed to save the game!', 'Ошибка сохранения!'),
    ("CAN'T SAVE DURING COMBAT", 'НЕЛЬЗЯ СОХРАНЯТЬ В БОЮ'),
    # preferences
    ('MUSIC ON', 'МУЗ. ВКЛ'),
    ('MUSIC OFF', 'МУЗ. ВЫКЛ'),
    ('SOUND EFFECTS ON', 'ЗВУК ВКЛ'),
    ('SOUND EFFECTS OFF', 'ЗВУК ВЫКЛ'),
    ('ANIMATIONS ON', 'АНИМ. ВКЛ'),
    ('ANIMATIONS OFF', 'АНИМ. ВЫКЛ'),
    ('MUSIC VOLUME', 'МУЗ. ГРОМК.'),
    ('SOUND EFFECT VOLUME', 'ГРОМК. ЗВУКА'),
    ('GAME DIFFICULTY', 'СЛОЖНОСТЬ'),
    ('ANIMATIONS ON/OFF', 'АНИМАЦИЯ ВКЛ-ВЫКЛ'),
    ('SOUND EFFECTS ON/OFF', 'ЗВУКИ ВКЛ-ВЫКЛ'),
]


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
    matches = []
    for en, ru in UI_STRINGS:
        needle = en.encode('latin-1') + b'\x00'
        enc = encode(ru).encode('latin-1')
        if len(enc) > len(en):
            print(f'  ! too long {ru!r} ({len(enc)} > {len(en)}) for {en!r}', file=sys.stderr)
            continue
        pos = 0
        found = 0
        while True:
            i = data.find(needle, pos)
            if i < 0:
                break
            pos = i + 1
            # only a standalone NUL-terminated string, not a suffix of a
            # longer one ("MALE" inside "FEMALE", "ELF" inside "HALF-ELF")
            if i > 0 and data[i - 1] != 0:
                continue
            matches.append((i, len(en), en, ru, enc))
            found += 1
        if found == 0:
            print(f'  ! not found: {en!r}', file=sys.stderr)
    matches.sort()
    # Strings embedded after a colour/format prefix (not NUL-separated).
    for off, en, ru in [
        (0x4accd, 'EASY', 'ЛЕГК'),
        (0x4a102, 'Wooden', 'Древ.'),
        (0x4a3df, 'SELECT %Fs', 'ВЫБОР %Fs'),
        (0x4bbfa, 'GAME MENU', 'МЕНЮ ИГРЫ'),
        (0x4ad82, 'SHATTERED LANDS (c)', 'РАЗРУШ. ЗЕМЛИ (c)'),
        (0x4ad9c, 'Copyright 1993, SSI.', '(c) 1993, SSI.'),
        (0x4adb7, 'All Rights Reserved.', 'Все права защищены.'),
        (0x4add2, 'Strategic Simulations, Inc.', 'Стратегические Симуляции'),
        (0x4adf4, '675 Almanor Ave., #201', '675 Алманор АВ., #201'),
        (0x4ae11, 'Sunnyvale, CA 94086-2901', 'Саннивейл, CA 94086-2901'),
        (0x4ae30, 'Technical Support:', 'Техподдержка:'),
        (0x4ae61, 'Hints: (900) 737-4468', 'Советы: 900-737-4468'),
    ]:
        if bytes(data[off:off + len(en)]) == en.encode('latin-1'):
            enc = encode(ru).encode('latin-1')
            data[off:off + len(en)] = enc.ljust(len(en), b'\x00')
            matches.append((off, len(en), en, ru, enc))
        else:
            print(f'  ! offset fix mismatch at {off:#x}', file=sys.stderr)
    matches.sort()
    ok = 0
    last_end = -1
    for i, n, en, ru, enc in matches:
        if i < last_end:
            print(f'  ! overlap at {i:#07x}: {en!r}', file=sys.stderr)
            continue
        data[i:i + n] = enc.ljust(n, b'\x00')
        last_end = i + n
        ok += 1
    open(args.out, 'wb').write(data)
    print(f'patched {ok} occurrences ({len(matches)} matches) -> {args.out}')


if __name__ == '__main__':
    main()
