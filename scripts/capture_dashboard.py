"""Capture the real lab dashboard and verify every panel query."""
import base64
import json
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

base = 'http://127.0.0.1:13001'
password = base64.b64decode(subprocess.check_output([
    'kubectl', '-n', 'monitoring', 'get', 'secret', 'monitoring-grafana',
    '-o', 'jsonpath={.data.admin-password}'])).decode()
with open('/tmp/grafana-forward.log', 'w') as log:
    forward = subprocess.Popen(['kubectl', '-n', 'monitoring', 'port-forward',
                                'svc/monitoring-grafana', '13001:80'], stdout=log, stderr=log)
    try:
        time.sleep(3)
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome', headless=True)
            context = browser.new_context(viewport={'width': 1540, 'height': 1160})
            response = context.request.post(base + '/login', data={'user': 'admin', 'password': password})
            assert response.ok, 'Grafana login failed'
            dashboard = context.request.get(base + '/api/dashboards/uid/portfolio-health-api').json()['dashboard']
            samples = []
            for panel in dashboard['panels']:
                for target in panel['targets']:
                    response = context.request.get(base + '/api/datasources/proxy/uid/prometheus/api/v1/query', params={'query': target['expr']})
                    result = response.json()['data']['result']
                    assert result, panel['title']
                    samples.append({'panel': panel['title'], 'query': target['expr'], 'values': [s['value'][1] for s in result]})
            Path('panel-samples.json').write_text(json.dumps(samples, indent=2))
            page = context.new_page()
            page.goto(base + '/d/portfolio-health-api/health-api-infrastructure?from=now-15m&to=now&kiosk', wait_until='networkidle')
            page.get_by_text('95th percentile request duration', exact=True).wait_for(timeout=60000)
            for attempt in range(24):
                page.wait_for_timeout(5000)
                if page.get_by_text('No data', exact=True).count() == 0:
                    break
                page.reload(wait_until='networkidle')
            assert page.get_by_text('No data', exact=True).count() == 0, 'Dashboard has empty panels'
            page.screenshot(path='grafana.png', full_page=True)
            browser.close()
    finally:
        forward.terminate()
        forward.wait(timeout=10)

