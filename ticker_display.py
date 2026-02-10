import pygame
import requests
import time
import csv
import io

pygame.init()

WIDTH, HEIGHT = 1024, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Market Ticker")

font = pygame.font.SysFont("Arial", 48)
clock = pygame.time.Clock()

symbols = [
    ("es.f", "S&P 500"),
    ("gc.f", "Gold"),
    ("si.f", "Silver")
]
def get_quote(symbol):
    try:
        url = f"https://stooq.com/q/l/?s={symbol}&f=sd2t2ohlcv&h&e=csv"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        rows = list(csv.DictReader(io.StringIO(response.text)))
        row = rows[0]
        price = float(row["Close"])
        open_price = float(row["Open"])

        if symbol == "si.f":
            price = price / 100.0
            open_price = open_price / 100.0

        change = ((price - open_price) / open_price) * 100 if open_price != 0 else 0.0
        return price, change
    except Exception as e:
        print("Fetch error:", symbol, e)
        return 0.0, 0.0

last_update = 0
prices = {}

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if time.time() - last_update > 15:
        for sym, name in symbols:
            prices[name] = get_quote(sym)
        last_update = time.time()

    screen.fill((0, 0, 0))

    y = 150
    for name, (price, change) in prices.items():
        color = (0, 200, 0) if change >= 0 else (200, 0, 0)
        text = f"{name}: {price:.2f} {change:+.2f}%"
        render = font.render(text, True, color)
        screen.blit(render, (100, y))
        y += 100

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
