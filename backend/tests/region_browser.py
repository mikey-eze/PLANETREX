from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as s:
 b=s.chromium.launch(executable_path='/tmp/wc-browser/chrome-headless-shell-linux64/chrome-headless-shell')
 for width in (375,1440):
  p=b.new_page(viewport={'width':width,'height':900})
  p.route('http://test/**',lambda r:r.fulfill(path=Path(__file__).resolve().parents[1]/'app/web'/r.request.url.split('/')[-1].split('?')[0]))
  p.goto('http://test/discover.html')
  p.wait_for_selector('#list summary')
  assert '55.9%' in p.locator('#list summary').first.inner_text()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.select_option('#target','hadley')
  assert '45.7%' in p.locator('#list summary').first.inner_text()
  p.select_option('#preset','field')
  assert '62.0%' in p.locator('#list summary').first.inner_text()
  p.fill('#floor','100')
  assert p.locator('#list summary').count()==0
  p.click('#reset')
  p.locator('#w1').press('End')
  assert p.locator('#preset').input_value()=='custom'
  p.click('#more')
  assert p.locator('#list summary').count()==20
  print(width,'pass')
  p.select_option('#mode','scan')
  p.wait_for_selector('#list summary')
  assert '90.9%' in p.locator('#list summary').first.inner_text()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.select_option('#target','jezero')
  assert '45.222857' in p.locator('#list summary').first.inner_text()
  p.fill('#gentle','80')
  assert '45.222857' not in p.locator('#list').inner_text()
  p.click('#reset')
  p.select_option('#order','avg')
  assert 'mean' in p.locator('#list summary').first.inner_text()
  p.select_option('#mode','weighted')
  assert '55.9%' in p.locator('#list summary').first.inner_text()
  print(width,'scan passed')
  p.goto('http://test/discover.html?mode=regional')
  p.wait_for_selector('#list summary')
  assert p.locator('#mode').input_value()=='regional'
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for target in ('jezero','hadley'):
   p.select_option('#target',target)
   p.select_option('#preset','field')
   p.fill('#bare','50')
   p.wait_for_selector('#list summary')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   with p.expect_download() as event:
    p.click('#download')
   lines=event.value.path().read_text().splitlines()
   assert all(float(row.split(',')[9])>=50 for row in lines[1:])
   print(target,lines[1][:80])
   p.fill('#floor','100')
   assert p.locator('#download').is_disabled()
   p.click('#reset')
   assert p.locator('#bare').input_value()=='0'
  print(width,'regional passed')
