import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")
TOKEN_FILE = "kakao_token.json"

def load_tokens():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as fp:
            return json.load(fp)
    return None

def save_tokens(tokens):
    with open(TOKEN_FILE, "w") as fp:
        json.dump(tokens, fp)

def refresh_tokens():
    tokens = load_tokens()
    if not tokens or "refresh_token" not in tokens:
        print("리프레시 토큰이 없습니다. 다시 인증해야 합니다.")
        return None

    url = "https://kauth.kakao.com/oauth/token"
    data = {
        "grant_type": "refresh_token",
        "client_id": KAKAO_REST_API_KEY,
        "refresh_token": tokens["refresh_token"]
    }
    
    response = requests.post(url, data=data)
    new_tokens = response.json()
    
    if "access_token" in new_tokens:
        # 기존 리프레시 토큰이 유지되는 경우 응답에 포함되지 않으므로 병합
        tokens.update(new_tokens)
        save_tokens(tokens)
        return tokens
    else:
        print("토큰 갱신 실패:", new_tokens)
        return None

def get_valid_access_token():
    tokens = load_tokens()
    if not tokens:
        return None
    
    # 토큰 유효성 검사 (간단히 정보 요청해보기)
    test_url = "https://kapi.kakao.com/v1/api/talk/profile"
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    res = requests.get(test_url, headers=headers)
    
    if res.status_code != 200:
        print("액세스 토큰 만료됨. 갱신 시도...")
        tokens = refresh_tokens()
    
    return tokens["access_token"] if tokens else None

def send_to_me(text, web_url=None):
    """
    카카오톡 나에게 보내기 기능
    web_url을 제공하면 '메일 읽기' 버튼이 추가됩니다.
    """
    access_token = get_valid_access_token()
    if not access_token:
        print("유효한 토큰이 없습니다. kakao_auth.py를 먼저 실행하세요.")
        return False

    url = "https://kapi.kakao.com/v2/api/talk/memo/default/send"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    if web_url:
        template_object = {
            "object_type": "text",
            "text": text,
            "link": {
                "web_url": web_url,
                "mobile_web_url": web_url
            },
            "button_title": "메일 열어보기"
        }
    else:
        template_object = {
            "object_type": "text",
            "text": text,
            "link": {
                "web_url": "https://mail.google.com/mail",
                "mobile_web_url": "https://mail.google.com/mail"
            }
        }
        
    data = {
        "template_object": json.dumps(template_object)
    }

    response = requests.post(url, headers=headers, data=data)
    if response.status_code == 200:
        print("카카오톡 메시지 전송 성공!")
        return True
    else:
        print("카카오톡 메시지 전송 실패:", response.json())
        return False

if __name__ == "__main__":
    send_to_me("카카오톡 연동 테스트입니다!\n정상적으로 작동합니다. 😎", "https://mail.google.com/mail")
