import os
import base64
from bs4 import BeautifulSoup

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Gmail API 권한 범위 (읽고 수정(읽음 처리) 가능)
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

def authenticate_gmail():
    creds = None
    # 이전에 로그인한 적이 있으면 token.json 파일에서 자격증명을 불러옴
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # 자격증명이 없거나 유효하지 않으면 로그인 시도
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # 다음 실행을 위해 자격증명을 저장
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
            
    return build('gmail', 'v1', credentials=creds)

def get_unread_emails(service):
    """안 읽은 메일 중, '오늘' 새로 온 메일만 가져옵니다."""
    import datetime
    # 오늘 자정 기준 (예: 2026/03/11)
    today_str = datetime.datetime.now().strftime("%Y/%m/%d")
    
    # is:unread 와 함께 after:오늘날짜 를 붙여서 검색
    query = f"is:unread after:{today_str}"
    
    results = service.users().messages().list(userId='me', q=query).execute()
    messages = results.get('messages', [])
    return messages

def get_email_content(service, msg_id):
    """메일의 제목, 보낸 사람, 본문 내용을 파싱합니다."""
    msg = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
    
    headers = msg['payload'].get('headers', [])
    subject = next((header['value'] for header in headers if header['name'] == 'Subject'), '제목 없음')
    sender = next((header['value'] for header in headers if header['name'] == 'From'), '보낸 사람 알 수 없음')
    
    parts = msg['payload'].get('parts', [])
    body = ''
    
    # payload 안에 parts가 있는 경우 (일반적인 멀티파트 이메일)
    if parts:
        for part in parts:
            if part.get('mimeType') == 'text/plain':
                data = part['body'].get('data')
                if data:
                    body += base64.urlsafe_b64decode(data).decode('utf-8')
            elif part.get('mimeType') == 'text/html':
                data = part['body'].get('data')
                if data:
                    html_content = base64.urlsafe_b64decode(data).decode('utf-8')
                    soup = BeautifulSoup(html_content, 'html.parser')
                    body += soup.get_text()
    
    # payload 자체가 텍스트인 경우
    else:
        data = msg['payload']['body'].get('data')
        if data:
            mimeType = msg['payload'].get('mimeType')
            decoded_data = base64.urlsafe_b64decode(data).decode('utf-8')
            if mimeType == 'text/html':
                soup = BeautifulSoup(decoded_data, 'html.parser')
                body = soup.get_text()
            else:
                body = decoded_data
                
    return {
        'id': msg_id,
        'subject': subject,
        'sender': sender,
        'body': body.strip()
    }

def mark_as_read(service, msg_id):
    """메일을 읽음 처리(UNREAD 라벨 제거) 합니다."""
    service.users().messages().modify(
        userId='me', 
        id=msg_id, 
        body={'removeLabelIds': ['UNREAD']}
    ).execute()

if __name__ == '__main__':
    print("Gmail 인증을 시작합니다...")
    service = authenticate_gmail()
    print("인증 완료! 안 읽은 메일을 확인합니다.")
    
    unread_msgs = get_unread_emails(service)
    print(f"안 읽은 메일: {len(unread_msgs)}개")
    
    if unread_msgs:
        first_msg = get_email_content(service, unread_msgs[0]['id'])
        print("\n--- 첫 번째 안 읽은 메일 샘플 ---")
        print(f"보낸 사람: {first_msg['sender']}")
        print(f"제목: {first_msg['subject']}")
        print(f"내용(앞부분): {first_msg['body'][:100]}...")
