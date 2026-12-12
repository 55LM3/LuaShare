import time
import io
import mss
import requests
import json
import httpx
import asyncio

from PIL import Image

URL = "http://127.0.0.1:8080/ss"

WIDTH = 640
HEIGHT = 320
FPS = 8

WEBHOOK = "Webhook here"

KEY = "PUT YOUR KEY HERE!!!!!" # only if you have this string you'll be able to get in

print("stream started")

async def webhook_send_img(payload, files, client):
    response = await client.post(WEBHOOK, data={"payload_json": json.dumps(payload)}, files=files)

    print(response.status_code)

    return response


async def main():
    with mss.mss() as sct:
        async with httpx.AsyncClient() as client:
            monitor = sct.monitors[1]

            req1 = await client.get("http://127.0.0.1")

            while True:
                start = time.time()

                screenshot = sct.grab(monitor)

                pngBytes = await asyncio.to_thread(mss.tools.to_png, screenshot.rgb, screenshot.size)

                payload = {"content": "archived capture", "embeds": [{"title": "Screenshot archive","image": {"url": "attachment://screenshot.png"}}]}

                files = {"files[0]": ("screenshot.png", io.BytesIO(pngBytes), "image/png")}

                response = asyncio.create_task(webhook_send_img(payload, files, client))


                image = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")

                image = image.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR).convert("RGBA")

                pixels = image.tobytes()

                try:
                    response = await client.post(URL, content=pixels, headers={"X-Upload-Key": KEY, "Content-Type": "application/octet-stream"}, timeout=5)

                    print("uploaded:", len(pixels), "total bytes", response.status_code)

                except httpx.RequestError as error:
                    print("error:", error)

                elapsed = time.time() - start
                await asyncio.sleep(max(0, (1 / FPS) - elapsed))

asyncio.run(main())
