# Source: plugins/os-ai-guard/src/opnsense/scripts/ai_guard/ai_guard/ids_client.py (lines 1-38)
# Relevance: 1
# Tokens: 329

import json
import urllib.parse
import urllib.request


class IdsClient:
    def __init__(self, base_url, timeout=5):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout

    def _request(self, method, path, data=None):
        body = None
        headers = {'Accept': 'application/json'}
        if data is not None:
            body = urllib.parse.urlencode(data).encode('utf-8')
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
        request = urllib.request.Request(
            self.base_url + path,
            data=body,
            headers=headers,
            method=method,
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode('utf-8'))

    def query_alerts(self, filters=None):
        return self._request('POST', '/api/ids/service/query_alerts', filters or {})

    def get_alert_logs(self):
        return self._request('GET', '/api/ids/service/get_alert_logs')

    def get_alert_info(self, alert_id, file_id=''):
        query = urllib.parse.urlencode({'alertId': alert_id, 'fileid': file_id})
        return self._request('GET', f'/api/ids/service/get_alert_info?{query}')

    def status(self):
        return self._request('GET', '/api/ids/service/status')
