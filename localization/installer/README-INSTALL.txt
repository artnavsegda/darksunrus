Dark Sun: Shattered Lands — русский установщик 0.99

Нужна ваша английская retail/GOG-версия 1.10 (папка с DSUN.EXE, GPLDATA.GFF,
RESOURCE.GFF, CINE.GFF, SEGOBJEX.GFF). Игра в комплект не входит.

Запуск:
  macOS:   двойной клик по "Install.command"
  Windows: "Install.bat"
  Linux:   ./install.sh

Либо из терминала:
  python3 install.py --source "/путь/к/Dark Sun" --dest "/куда/поставить"

Установщик создаст:
  GAME/    — пропатченная DOS-версия (DOSBox и реальный DOS)
  YUANTI/  — движок yuan-ti с русским интерфейсом
  ярлыки запуска

Звук в DOSBox: Sound Blaster Pro II, порт 220, IRQ 5, DMA 1.

Рядом лежит папка DOSBOX/ (DOSBox Staging) — установщик скопирует её, и
ярлык запустит вложенный DOSBox без отдельной установки.
