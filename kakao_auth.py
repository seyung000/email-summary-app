import os
import requests
import json
from dotenv import load_dotenv

# .env 파일에서 환경변수 불러오기
load_dotenv()

KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")
REDIRECT_URI = "http://localhost"
TOKEN_URL = "https://kauth.kakao.com/oauth/token"

def get_auth_url():
    return f"https://kauth.kakao.com/oauth/authorize?client_id={KAKAO_REST_API_KEY}&redirect_uri={REDIRECT_URI}&response_type=code&scope=talk_message"

def get_tokens(auth_code):
    data = {
        "grant_type": "authorization_code",
        "client_id": KAKAO_REST_API_KEY,
        "redirect_uri": REDIRECT_URI,
        "code": auth_code
    }
    
    response = requests.post(TOKEN_URL, data=data)
    tokens = response.json()
    
    if "access_token" in tokens:
        with open("kakao_token.json", "w") as fp:
            json.dump(tokens, fp)
        print("토큰이 성공적으로 발급되어 kakao_token.json에 저장되었습니다!")
    else:
        print("토큰 발급 실패:", tokens)

if __name__ == "__main__":
    print("=== 카카오톡 API 초기 토큰 발급 ===")
    print("1. 아래 URL을 복사하여 브라우저에 붙여넣고 카카오 로그인을 진행해주세요.")
    print("--------------------------------------------------")
    print(get_auth_url())
    print("--------------------------------------------------")
    print("2. 로그인 후 동의하기를 완료하면, 브라우저의 URL 창이 다음과 같이 바뀝니다.")
    print("   http://localhost/?code=********************")
    print("3. 바뀐 URL 전체(혹은 code= 뒷부분)를 아래에 입력해주세요.")
    
    input_str = input("이곳에 붙여넣기: ").strip()
    
    # URL 템플릿 처리 (전체 URL을 복사했든, code만 복사했든 처리 가능하도록)
    if "?code=" in input_str:
        auth_code = input_str.split("?code=")[1].split("&")[0]
    else:
        auth_code = input_str
        
    get_tokens(auth_code)
