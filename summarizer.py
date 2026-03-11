import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Gemini API 클라이언트 초기화
client = genai.Client(api_key=GEMINI_API_KEY)

def summarize_email(subject, sender, body):
    """
    Gemini API를 사용하여 이메일 내용을 3~4줄로 요약합니다.
    """
    # 불필요한 공백이나 HTML 잔재가 너무 길면 잘라냄 (비용/토큰 최적화)
    if len(body) > 10000:
        body = body[:10000] + "\n...(중략)..."
        
    prompt = f"""
    당신은 이메일 내용을 핵심만 파악해서 바쁜 현대인에게 전달해주는 AI 비서입니다.
    아래 이메일의 제목, 보낸 사람, 그리고 본문을 읽고 가장 중요한 내용만 3~4줄로 명확하게 요약해주세요.
    말투는 정중하고 간결한 한국어로 작성해주세요.
    
    [보낸 사람]: {sender}
    [제목]: {subject}
    [본문]:
    {body}
    
    요약:
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        print(f"Gemini 요약 중 에러 발생: {e}")
        return "요약에 실패했습니다. (원문 내용을 확인해주세요)"

if __name__ == "__main__":
    # 테스트용 코드
    test_subject = "구글 클라우드 결제 알림"
    test_sender = "billing@google.com"
    test_body = "안녕하세요. 이번 달 청구 금액은 $100입니다. 기한 내에 결제해주시기 바랍니다. 감사합니다."
    
    result = summarize_email(test_subject, test_sender, test_body)
    print("\n[요약 결과]")
    print(result)
