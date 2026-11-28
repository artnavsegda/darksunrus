#!/usr/bin/env python3
"""Translate the DS1 NAME pool (GPLDATA.GFF NAME 1) into Russian.

Each record is 25 bytes:
  0..   display name, NUL-terminated
  ..21  optional ASCII path suffix, NUL-terminated, ending by byte 21
  22-23 u16 LE item index
  24    flag

The engine reads the name and the fixed u16/flag; the path suffix is
legacy art metadata.  We keep the ASCII suffix (truncated from the
left if the Russian name needs the room) and the u16/flag untouched.

Usage:
  python3 work/item_names.py --gff GPLDATA.GFF --out build/GPLDATA_names.GFF
"""
import argparse
import os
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
    'Sling': 'Праща', 'Staff Sling': 'Посох-праща', 'Bow': 'Лук',
    'Great Axe': 'Секира', 'Quarterstaff': 'Посох', 'Shield': 'Щит',
    'Helm': 'Шлем', 'Chest Armor': 'Нагрудник', 'Arm Armor': 'Наручи',
    'Leg Armor': 'Поножи', 'Ring Chest Armor': 'Кольчуга',
    'Ring Arm Armor': 'Кольч. наручи', 'Ring Leg Armor': 'Кольч. поножи',
    'Bracer': 'Наруч', 'Cloak': 'Плащ', 'Bag': 'Сум', 'Dagger': 'Кинжал',
    'Club': 'Бита', 'Polearm': 'Древко', 'Mace': 'Мейс',
    'Cahulaks': 'Кахулак', 'Broken Wheel': 'Слом. колесо',
    'Sewer Drain': 'Сток', 'Genie Bottle': 'Бутыль джинна',
    'Trail of Blood': 'Кровавый след', 'Insect': 'Насекомое',
    'Axe': 'Топор', 'Shillelagh': 'Шиллела', 'Long Sword': 'Дл. меч',
    'Flame Blade': 'Пламя', 'Spiritual Hammer': 'Дух. молот',
    'Body Weaponry': 'Оружие тела', 'Animal Affinity': 'Сродство',
    'Parting Staff': 'Посох разлуки', 'Passion Fruit': 'Маракуйя',
    'Banana': 'Банан', 'Lemon': 'Лимон', 'Orange': 'Апельсин',
    'Lime': 'Лайм', 'Grain': 'Зерно', 'Seeds': 'Семена', 'Bread': 'Хлеб',
    'Belt': 'Пояс', 'Boots': 'Сапог', 'Torch': 'Факел', 'Grate': 'Решетка',
    'Grapes': 'Виноград', 'Feather': 'Перо',
    "Nagi's Talisman": 'Талисман Наги', 'Golden Pendant': 'Зол. подвеска',
    'Brick Circle': 'Кирп. круг', 'Sacrificial Stone': 'Жертв. камень',
    'Chest': 'Сундук', 'Bottle': 'Бутыль', 'Arrows': 'Стрелы',
    'Blackmace': 'Черн. мейс', "Hero's Body": 'Тело героя',
    'Chatkcha': 'Чаткча', 'Gythka': 'Гитка',
    'Warning Symbol': 'Знак тревоги', 'Rope': 'Веревка',
    "Phrain's Bow": 'Лук Фрейна', "Dagolar's Wand": 'Жезл Даголара',
    'Wand of Missiles': 'Жезл стрел', "Derth's Wand": 'Жезл Дерта',
    'Wildwynd Wand': 'Жезл Винда', 'Light of Dawn': 'Свет зари',
    'Steadfast Ring': 'Кольцо стойк.', 'Storm Ring': 'Кольцо бури',
    'Wind Ring': 'Кольцо ветра', "El's Ring": 'Кольцо Эла',
    'Drake Armor': 'Броня дрейка', "Grey's Scale": 'Чешуя Грея',
    '- Shimmer Armor': 'Мерц. броня', "El's Shield": 'Щит Эла',
    'Drake Shield': 'Щит дрейка', 'Belt of Might': 'Пояс силы',
    "Balk's Staff": 'Посох Балка', 'Dark Flame': 'Тем. пламя',
    "El's Drinker": 'Пьющий Эл', 'Draketooth': 'Дракозуб',
    'Swiftbite': 'Быстрозуб', 'Brgnd.Chst Armor': 'Брг. нагрудник',
    'Brgnd. Arm Armor': 'Брг. наручи', 'Brgnd.Leg Armor': 'Брг. поножи',
    'Scale Chest Armor': 'Чеш. нагрудник', 'Scale Arm Armor': 'Чеш. наручи',
    'Scale Leg Armor': 'Чеш. поножи', 'Chain Chest Armor': 'Кольч. нагруд.',
    'Chain Arm Armor': 'Кольч. наручи', 'Chain Leg Armor': 'Кольч. поножи',
    'Metal Detection': 'Поиск металла', 'Hole': 'Дыра',
    'Magical Circle': 'Маг. круг', 'Living Sculpture': 'Живая скульптура',
    'Torch Sconce': 'Подставка', "Jasmine's Book": 'Книга Жасмин',
    'Rest icon': 'Отдых', 'Jar of Slime': 'Банка слизи',
    "Dagolar's Book": 'Книга Даголара', 'Unusual Organ': 'Странный орган',
    'Bone Crank': 'Костяная рукоять', 'Slavepen key': 'Ключ рабства',
    'Iron Necklace': 'Жел. ожерелье', 'Ring of Insight': 'Кольцо прозрения',
    'Note': 'Записка', 'Coffin': 'Гроб',
    "Tanelyv's Armor": 'Броня Танелива', 'Helm/Contempltn': 'Шлем мысли',
    'Lava Dome': 'Лавовый купол', 'Silk Armor': 'Шелк. броня',
    'Corn': 'Кукуруза', 'Statue Piece': 'Часть статуи',
    'Dagolar Powder': 'Порошок Даголара', 'Steam tank': 'Пар. бак',
    "Nagi's Curse": 'Проклятие Наги', 'Hound Necklace': 'Ожерелье пса',
    "Dag's Dagger": 'Кинжал Дага', 'Guava': 'Гуава',
    'Silver Necklace': 'Серебр. ожерелье', 'Necklace': 'Ожерелье',
    'Chameleon Gloves': 'Перчатки хамелеона',
    'Quicksilver Glove': 'Ртутная перчатка', 'Living Cloak': 'Живой плащ',
    'Orb of Knowledge': 'Сфера знаний', 'Golden Torque': 'Зол. гривна',
    'Scroll': 'Свиток', 'Silk Talisman': 'Шелк. талисман',
    'Wyvern Hook': 'Крюк виверны', 'Magical Devices': 'Маг. устройства',
    'The Unnamed': 'Безымянный', 'Mirrors': 'Зеркала',
    'Wind Potion': 'Зелье ветра', 'Lizard': 'Ящерица',
    "Nagi's Journal": 'Дневник Наги', 'Spellbook': 'Книга заклинаний',
    'Ceramic Piece': 'Часть керамики', 'Boiler': 'Котел',
    'Tapestry': 'Гобелен', 'Strange Circle': 'Странный круг',
    'Terror Blade': 'Клинок ужаса', 'Coat': 'Куртка',
    'Mudpot': 'Грязевой горшок', "Dapartea's Helm": 'Шлем Дапартеи',
    'Stakes': 'Колья', 'crystal': 'Кристалл', 'Cabinet': 'Шкаф',
    "Degula's Tear": 'Слеза Дегулы', 'Soulcrusher': 'Крушитель душ',
    "Koeatl's Cloak": 'Плащ Коатля', 'Dreaming Eye': 'Спящий глаз',
    'Serpent Ring': 'Кольцо змея', 'Seeker': 'Искатель',
    'Bloodwrath': 'Кровавый гнев', 'Cactus': 'Кактус',
    'Hornblade': 'Роговой клинок', 'Water pump': 'Вод. насос',
    'Fire equipment': 'Огн. снаряжение', 'Key': 'Ключ',
    "Keldar's Book": 'Книга Келдара', "Elder's Bowl": 'Чаша старейшины',
    'Rock': 'Камень', 'Gong': 'Гонг', 'Striker': 'Боек',
    'Serpent Tree': 'Змеиное дерево', 'Mixing bowl': 'Миска',
    'Terror extract': 'Экстракт ужаса', 'Shovel': 'Лопата',
    'pick': 'Кирка', 'Dead Body': 'Труп', 'sand pile': 'Песчаная куча',
    'Spider': 'Паук', 'Worm': 'Червь', 'Junk': 'Хлам',
    'A haystack': 'Стог сена', 'skull': 'Череп', 'Rat': 'Крыса',
    'Tash': 'Таш', 'Share Strength': 'Делиться силой',
    'Sling +2': 'Праща 2', 'lilypad': 'Кувшинка',
    'Dead Slave': 'Мертвый раб', 'Skeleton': 'Скелет',
    'ceramic pot': 'Керам. горшок', 'broken pot': 'Разбитый горшок',
    'bag of sand': 'Мешок песка', 'Book of Focuses': 'Книга фокусов',
    'Gem': 'Самоцвет', 'Sand Howler Eye': 'Глаз песчаника',
    'Fire Eel Tongue': 'Язык огн. угря', 'Butterfly Wing': 'Крыло бабочки',
    'Beetle Wing': 'Крыло жука', 'Mastyrial Sting': 'Жало мастириала',
    'Human sculpture': 'Скульптура человека', 'Fountain': 'Фонтан',
    'Ragged-looking Man': 'Оборванец',
    "Messenger's Scroll": 'Свиток гонца', 'Broken Weapon': 'Слом. оружие',
    'Announcer': 'Глашатай', 'Slave': 'Раб', 'Gargoyle': 'Горгулья',
    'Chief Daughter': 'Дочь вождя', 'Villager': 'Селянин',
    'Book of Guidance': 'Книга наставлений', 'magic sling': 'Маг. праща',
    'Wheel': 'Колесо', 'Well': 'Колодец', 'Mind Bar': 'Мент. барьер',
    'Staff +2': 'Посох 2', 'weapon rack': 'Стойка оружия',
    'open lavadome': 'Открытый купол', 'Obelisk': 'Обелиск',
    'a button': 'Кнопка', 'altar': 'Алтарь',
    'Caged animal': 'Зверь в клетке', 'Magera Drummer': 'Барабанщик Магера',
    "Tynan's Heart": 'Сердце Тинана', 'a diary': 'Дневник',
    'Button': 'Кнопка', 'Portculis': 'Опуск. решетка',
    'Bag of Pith': 'Мешок сердцевины', 'Brick Wall': 'Кирп. стена',
    'Pith Extract': 'Экстракт сердцевины',
    "A'poss's Heart": "Сердце А'Посса", 'Lever': 'Рычаг',
    'Unusual Fountain': 'Странный фонтан',
    'Tristram-heart': 'Сердце Тристрама',
    'Heart Crystal': 'Сердечный кристалл', 'Door': 'Дверь',
    'Pear': 'Груша', 'Helm of Might': 'Шлем силы',
    'Life Draining': 'Вытягивание жизни', 'Holy Relics': 'Святые реликвии',
    'Weapon Rack': 'Стойка оружия', 'Empty Water Pot': 'Пустой сосуд',
    'Graft Weapon': 'Приращение оружия', 'Jar': 'Банка',
    'Pot of Water': 'Сосуд с водой', 'Apple': 'Яблоко', 'Ring': 'Кольцо',
    'Butterfly': 'Бабочка', 'Bed': 'Кровать', 'Guard': 'Стражник',
    'Brazier': 'Жаровня', 'Curtain': 'Занавес', 'Nest': 'Гнездо',
    'Water': 'Вода', 'Candelabra': 'Канделябр', 'Candle': 'Свеча',
    'Wardrobe': 'Шкаф', 'Sick patient': 'Больной', 'Vulture': 'Стервятник',
    'Geyser': 'Гейзер', 'Serpentine Statue': 'Статуя змея',
    'Water Tank': 'Бак с водой', 'Bridge of Memory': 'Мост памяти',
    'Wall banner': 'Знамя', 'Dirt': 'Грязь', 'Eye stalk': 'Глазной стебель',
    'Archery Target': 'Мишень', 'Anvil': 'Наковальня',
    'Philtre Device': 'Устройство фильтра', 'Forge': 'Горн',
    'Metal Rod': 'Метал. стержень', 'Bellows': 'Мехи',
    'Talisman Venom': 'Яд талисмана', 'Reeds': 'Камыш',
    'Knuckle Bones': 'Кости', 'Gythka +3': 'Гитка 3',
    'Door of Eyes': 'Дверь глаз', 'Heavy bones': 'Тяжелые кости',
    'Human archway': 'Арка человека', 'torture rack': 'Дыба',
    'Fancy rug': 'Ковер', 'Horn': 'Рог', 'Floor safe': 'Тайник в полу',
    'Animal Bones': 'Кости животного', 'A Wall': 'Стена',
    'Ancient coffin': 'Древний гроб', 'Serpent Boots': 'Змеиные сапоги',
    'Bug': 'Жук', 'Ruins': 'Руины', 'Plank bridge': 'Дощатый мост',
    'Grappling hook': 'Крюк-кошка', 'Two-handed Sword': 'Двуручный меч',
    'Energy Containment': 'Сдерживание энергии',
    'Project Force': 'Проекция силы', 'Shelf': 'Полка',
    "Llod's Rod": 'Жезл Ллода', 'Ego Whip': 'Хлыст эго',
    'Dragonsbane': 'Погибель драконов', 'Sword Blank': 'Заготовка меча',
    'Dark hole': 'Темная дыра', 'Drainage grate': 'Сточная решетка',
    'A pot of grain': 'Горшок зерна', "Mirlon's Gem": 'Самоцвет Мирлона',
    'Starfruit': 'Звездный плод', 'Screen': 'Ширма',
    'Water Trough': 'Вод. корыто', 'Folk': 'Люди',
    'Seedpod': 'Семенная коробка', 'New Plant': 'Новое растение',
    'Synaptic Static': 'Синаптический статик',
    'Intellect Fortress': 'Крепость разума',
    'Psionic Blast': 'Псионический удар', 'Trap': 'Ловушка',
    'Terror Bloom': 'Цветок ужаса', 'Personal Diary': 'Личный дневник',
    'Meteor Metal': 'Метеоритный металл', "Bag o'Salt": 'Мешок соли',
    'Rope-like Plant': 'Растение-веревка', 'Wall of Fog': 'Стена тумана',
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
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix='ru-names-')
    chunk_path = os.path.join(tmp, 'NAME.bin')
    r = subprocess.run([GFF_CAT, 'extract', args.gff, 'NAME', '1', '-o', chunk_path],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)

    data = bytearray(open(chunk_path, 'rb').read())
    if len(data) % 25:
        raise SystemExit(f'unexpected NAME size {len(data)}')
    patched = 0
    missing = set()
    for off in range(0, len(data), 25):
        rec = bytes(data[off:off + 25])
        n = rec.find(b'\x00')
        name = rec[:n].decode('latin-1')
        ru = NAMES.get(name)
        if ru is None:
            if name:
                missing.add(name)
            continue
        enc = encode(ru).encode('latin-1')
        if len(enc) > 20:
            print(f'  ! too long: {name!r} -> {ru!r} ({len(enc)})')
            continue
        # original path suffix, if it is printable ASCII
        s = rec.find(b'\x00', n + 1)
        suffix = rec[n + 1:s] if s > n + 1 else b''
        if not all(32 <= c < 127 for c in suffix):
            suffix = b''
        room = 21 - (len(enc) + 1)
        if len(suffix) > room:
            suffix = suffix[-room:] if room > 0 else b''
        out = enc + b'\x00' + suffix + b'\x00'
        out = out.ljust(22, b'\x00')
        out += rec[22:25]          # u16 index + flag, untouched
        data[off:off + 25] = out
        patched += 1

    open(chunk_path, 'wb').write(data)
    out_gff = args.out
    r = subprocess.run([GFF_CAT, 'replace', args.gff, 'NAME', '1', chunk_path,
                        '-o', out_gff], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    print(f'patched {patched} NAME records -> {out_gff}')
    if missing:
        print(f'  {len(missing)} untranslated names (left English), e.g. '
              + ', '.join(sorted(missing)[:10]))


if __name__ == '__main__':
    main()
