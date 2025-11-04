import requests

class APIClient:
    def __init__(self, app_instance):
        self.app = app_instance
        
    def make_api_request(self, method, endpoint, payload=None, headers=None):
        """Use the app's method instead of creating a new one"""
        return self.app.make_api_request(method, endpoint, payload, headers)