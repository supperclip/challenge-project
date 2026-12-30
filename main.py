from machine import Pin, SPI, PWM
from ili9488 import Display, color565
import time
import json
import framebuf

with open("data.json", "r") as file:
    data = json.load(file)

roads = data["roads"]

runRoadMode = True

redScreen = [255, 0, 0]
greenScreen = [0, 255, 0]
blueScreen = [0, 0, 255]
blackScreen = [0, 0, 0]
whiteScreen = [255, 255, 255]
pinkScreen = [255, 105, 180]
yellowScreen = [255, 255, 0]
purpleScreen = [128, 0, 128]
orangeScreen = [255, 165, 0]
cyanScreen = [0, 255, 255]
brownScreen = [139, 69, 19]
greyScreen = [128, 128, 128]

globalScale = 3

backgroundColor = redScreen
textColor = [255, 255, 255]

backlight = PWM(Pin(13))
backlight.freq(1000)
backlight.duty_u16(65535)

spi = SPI(
    1,
    baudrate=60000000,
    sck=Pin(10),
    mosi=Pin(11),
    miso=Pin(12)
)

display = Display(
    spi,
    dc=Pin(8),
    cs=Pin(9),
    rst=Pin(15),
    width=480,
    height=320,
    rotation=90
)

touch_cs = Pin(16, Pin.OUT, value=1)

def is_touched():
    spi.init(baudrate=2000000)

    tx = bytearray([0xB3, 0, 0])
    rx = bytearray(3)

    touch_cs.value(0)
    spi.write_readinto(tx, rx)
    touch_cs.value(1)

    spi.init(baudrate=60000000)

    pressure = ((rx[1] << 8) | rx[2]) >> 3

    return pressure > 100


def printToScreenViaTouch(screenColor):
    display.clear(color565(*screenColor))

    while is_touched():
        time.sleep(0.02)

    while not is_touched():
        time.sleep(0.02)

    while is_touched():
        time.sleep(0.02)


def drawBigText(text, scale=4, y=None):

    text = str(text)

    if scale is None:
        scale = globalScale

    scale = max(1, int(scale))

    maxScale = 480 // max(8, len(text) * 8)
    scale = min(scale, max(1, maxScale))

    buffer = bytearray(8 * 8 // 8)
    char = framebuf.FrameBuffer(
        buffer, 8, 8, framebuf.MONO_HLSB
    )

    text_width = len(text) * 8 * scale
    text_height = 8 * scale

    start_x = max(0, (480 - text_width) // 2)

    if y is None:
        start_y = (320 - text_height) // 2
    else:
        start_y = y

    for i, letter in enumerate(text):
        char.fill(0)
        char.text(letter, 0, 0, 1)

        for py in range(8):
            for px in range(8):
                if char.pixel(px, py):
                    display.fill_rectangle(
                        start_x + i * 8 * scale + px * scale,
                        start_y + py * scale,
                        scale,
                        scale,
                        color565(*textColor)
                    )


def printTextToScreenViaTouch(screenColor, screenText):
    display.clear(color565(*screenColor))

    drawBigText(screenText, globalScale)

    while is_touched():
        time.sleep(0.02)

    while not is_touched():
        time.sleep(0.02)

    while is_touched():
        time.sleep(0.02)


def displayRoad(road):

    display.clear(color565(*backgroundColor))

    name = str(road["name"])
    distance = str(road["distance"]) + " metres"

    drawBigText(
        name,
        globalScale,
        80
    )

    drawBigText(
        distance,
        globalScale,
        180
    )


def displayRoadSmall(road):

    display.clear(color565(*backgroundColor))

    name = str(road["name"])
    distance = str(road["distance"]) + " metres"

    display.draw_text8x8(
        max(0, (480 - len(name) * 8) // 2),
        120,
        name,
        color565(*whiteScreen)
    )

    display.draw_text8x8(
        max(0, (480 - len(distance) * 8) // 2),
        160,
        distance,
        color565(*whiteScreen)
    )


currentRoad = 0

if runRoadMode:

    if roads:
        displayRoad(roads[currentRoad])

        while is_touched():
            time.sleep(0.02)

        while True:

            if is_touched():

                currentRoad += 1

                if currentRoad >= len(roads):
                    display.clear(color565(*backgroundColor))
                    drawBigText("Desination arrived!", globalScale)
                    break

                displayRoad(roads[currentRoad])

                while is_touched():
                    time.sleep(0.02)

            time.sleep(0.02)

    else:
        display.clear(color565(*backgroundColor))
        drawBigText("No roads found", 3, 140)
print("test run complete!")
