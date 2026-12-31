import json
import urllib.error
import urllib.parse
import urllib.request


class IdsClientError(RuntimeError):
    def __init__(self, method, url, reason, status=None, body=None):
        self.method = method
        self.url = url
        self.status = status
        self.reason = reason
        self.body = body
        message = f'{method} {url} failed'
        if status is not None:
            message += f' with HTTP {status}'
        message += f': {reason}'
        if body:
            message += f' (body: {body[:200]})'
        super().__init__(message)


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
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as error:
            response_body = error.read().decode('utf-8', errors='replace')
            raise IdsClientError(
                method,
                request.full_url,
                f'HTTP {error.code}: {error.reason}',
                status=error.code,
                body=response_body,
            ) from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise IdsClientError(method, request.full_url, str(error)) from error

        try:
            return json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise IdsClientError(
                method,
                request.full_url,
                f'invalid JSON response: {error}',
                body=raw[:200].decode('utf-8', errors='replace'),
            ) from error

    def query_alerts(self, filters=None):
        return self._request('POST', '/api/ids/service/query_alerts', filters or {})

    def get_alert_logs(self):
        return self._request('GET', '/api/ids/service/get_alert_logs')

    def get_alert_info(self, alert_id, file_id=''):
        query = urllib.parse.urlencode({'alertId': alert_id, 'fileid': file_id})
        return self._request('GET', f'/api/ids/service/get_alert_info?{query}')

    def status(self):
        return self._request('GET', '/api/ids/service/status')
