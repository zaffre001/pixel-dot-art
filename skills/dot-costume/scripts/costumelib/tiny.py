"""3x5-dot letters for the sheet: digits, capitals and a few marks."""
# each glyph: five rows of three dots, written as the octal digit of the row
FONT = dict(g.split('=') for g in (
    '0=75557 1=26227 2=71747 3=71717 4=55711 5=74717 6=74757 7=71122 8=75757 9=75717 '
    'A=25755 B=65656 C=34443 D=65556 E=74647 F=74644 G=34553 H=55755 I=72227 J=11152 K=55655 L=44447 M=57755 '
    'N=65555 O=25552 P=65644 Q=25563 R=65655 S=34216 T=72222 U=55557 V=55552 W=55775 X=55255 Y=55222 Z=71247 '
    '-=00700 +=02720 /=11244 %=51245 .=00002 ,=00024 :=02020').split())


def write(put, x, y, text, color, unit=1):
    """Draw text with put(x, y, color); returns the x after the last letter."""
    for ch in str(text).upper():
        for r, row in enumerate(FONT.get(ch, '00000')):
            for c in range(3):
                if int(row, 8) >> (2 - c) & 1:
                    for dy in range(unit):
                        for dx in range(unit):
                            put(x + c * unit + dx, y + r * unit + dy, color)
        x += 4 * unit
    return x


def width(text, unit=1):
    return 4 * unit * len(str(text)) - unit
