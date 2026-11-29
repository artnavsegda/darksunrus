Dark Sun: Shattered Lands — русский установщик

Нужна ваша английская retail/GOG-версия 1.10 (папка с DSUN.EXE, GPLDATA.GFF,
RESOURCE.GFF, CINE.GFF, SEGOBJEX.GFF). Игра в комплект не входит.

Запуск:
  macOS:   двойной клик по "Install.command"
  Windows: двойной клик по "Install.bat" (графический установщик, Python не нужен)
  Linux:   ./install.sh

Терминал (macOS/Linux):
  python3 install.py --source "/путь/к/Dark Sun" --dest "/куда/поставить"

Windows: графический установщик сам спросит папки; в комплекте свой Python.

Установщик создаст:
  GAME/    — пропатченная DOS-версия (DOSBox и реальный DOS)
  YUANTI/  — движок yuan-ti с русским интерфейсом
  ярлыки запуска

Звук в DOSBox: Sound Blaster Pro II, порт 220, IRQ 5, DMA 1.

Рядом лежит папка DOSBOX/ (DOSBox Staging) — установщик скопирует её, и
ярлык запустит вложенный DOSBox без отдельной установки.
