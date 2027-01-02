"""Optional browser smoke test. Run from backend with PYTHONPATH=. and Playwright."""
import os
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api.routes.science_v3 import router
app = FastAPI()
app.include_router(router)
client = TestClient(app)
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from pathlib import Path

def handler(route):
    url = route.request.url
    path = urlparse(url).path
    if path in ('/observatory','/explorer-assets/observatory.js','/explorer-assets/observatory.css'):
        return route.fulfill(path=Path('app/web') / ('observatory.html' if path=='/observatory' else Path(path).name))
    if path.startswith('/science/v3/'):
        r=client.get(url)
        return route.fulfill(status=r.status_code,json=r.json())
    if path=='/exploration/sites':
        key='perseverance' if 'mars' in url else 'apollo-15'
        return route.fulfill(json={'sites':[dict(name=key,id=key,latitude=20,longitude=5)]})
    if path=='/science/earth-discovery':
        keys=[('earth_+60_+010',60,10),('earth_-75_-130',-75,-130)]
        return route.fulfill(json=dict(ready=True,results=[dict(id=i,name=i,latitude=y,longitude=x,terrain_distance=.25) for i,y,x in keys]))
    route.fulfill(status=404,json={})

with sync_playwright() as s:
    b=s.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    for width in (375,1440):
        p=b.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.route('**/*',handler)
        p.set_default_timeout(6000)
        p.goto('http://test/observatory')
        try:
            p.wait_for_function('document.getElementById("pilot-v3")?.innerText.includes("Permanent water 15.59%")')
            panel=p.locator('#pilot-v3')
            assert 'HADLEY' in panel.inner_text()
            assert panel.evaluate('p=>p.scrollWidth<=p.clientWidth+1')
            p.locator('#candidate-list button').nth(1).click()
            p.wait_for_function('document.getElementById("pilot-v3")?.innerText.includes("Insufficient")')
            p.locator('#target-mars').click()
            p.wait_for_function('document.getElementById("pilot-v3")?.innerText.includes("JEZERO")')
            assert '15.59%' in panel.inner_text()
            print(width,'passed',errors)
            assert not errors
        finally:
            if errors:print(errors)
            print(p.locator('#pilot-v3').all_inner_texts()[0][:350] if p.locator('#pilot-v3').count() else 'No panel')
        p.close()
    b.close()
