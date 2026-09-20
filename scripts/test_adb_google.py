import asyncio
import json
import urllib.request
import websockets
import subprocess
import time

async def cdp_eval(ws, expr):
    msg = {
        "id": 1,
        "method": "Runtime.evaluate",
        "params": {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": True
        }
    }
    await ws.send(json.dumps(msg))
    resp = await ws.recv()
    return json.loads(resp)

async def main():
    subprocess.run("adb forward tcp:9222 localabstract:chrome_devtools_remote", shell=True)
    req = urllib.request.urlopen("http://localhost:9222/json")
    tabs = json.loads(req.read().decode("utf-8"))
    
    target = None
    for t in tabs:
        if "5173" in t.get("url", ""):
            target = t
            break
            
    if not target:
        print("Tab not found!")
        return

    print(f"Target tab: {target['url']} (id: {target['id']})")
    ws_url = target["webSocketDebuggerUrl"]
    
    async with websockets.connect(ws_url) as ws:
        # Clear storage and go to login
        print("Logging out and going to /login...")
        await cdp_eval(ws, """
        (() => {
            localStorage.clear();
            sessionStorage.clear();
            window.location.href = 'http://localhost:5173/login';
        })()
        """)
        await asyncio.sleep(3)
        
        # Check if Google button iframe rendered
        info = await cdp_eval(ws, """
        (() => {
            const iframes = Array.from(document.querySelectorAll('iframe')).map(f => ({
                src: f.src,
                title: f.title,
                width: f.offsetWidth,
                height: f.offsetHeight
            }));
            const googleDiv = document.querySelector('div[ref="containerRef"]') || document.querySelector('.g_id_signin');
            return {
                url: window.location.href,
                iframes: iframes,
                googleDivExists: !!googleDiv,
                googleDivHTML: googleDiv ? googleDiv.outerHTML : null
            };
        })()
        """)
        print("Page info after logout:", json.dumps(info, indent=2))
        
    # Take screenshot
    subprocess.run("adb exec-out screencap -p > /home/jv/.gemini/antigravity-ide/brain/de8feac9-12b0-42be-8bae-f0207a4e39ae/scratch/adb_login_screen_google.png", shell=True)
    print("Screenshot saved to scratch/adb_login_screen_google.png")

if __name__ == "__main__":
    asyncio.run(main())
