from src.infrastructure.general.settings import settings
from abc import ABC
import requests


class BasePaymentStrategy( ABC):

    def _api_request(self,method,params=None,data=None,headers=None):

        url = settings.API_SYRIA_BASE_URL
        headers = headers or {}
        headers.setdefault("X-Api-Key", settings.API_SYRIA_KEY)
        headers.setdefault("Accept", "application/json")

        try :
            if method.upper() == "GET" : 
                response = requests.get(url,params = params , headers = headers , timeout = 5)    
            else :
                response = requests.post(url,params = params , data = data , headers = headers , timeout = 5)
            if response.status_code != 200 :
                return {
                "success": False,
                "error": f"HTTP{response.status_code} : {response.text}"
                }
    
        except Exception as e :
            return {
                "success": False,
                "error": str(e)
            }