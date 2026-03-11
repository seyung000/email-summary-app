import time
import datetime
from gmail_service import authenticate_gmail, get_unread_emails, get_email_content, mark_as_read
from summarizer import summarize_email
from kakao_service import send_to_me

def process_new_emails():
    print(f"\n[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 새 메일 확인 중...")
    
    try:
        service = authenticate_gmail()
        unread_msgs = get_unread_emails(service)
        
        if not unread_msgs:
            print("새로운 메일이 없습니다.")
            return

        print(f"{len(unread_msgs)}개의 안 읽은 메일을 발견했습니다!")
        
        # 최신 메일부터 처리하기 위해 뒤집기 (선택 사항)
        for msg in reversed(unread_msgs):
            msg_id = msg['id']
            email_data = get_email_content(service, msg_id)
            
            print(f"\n--- 메일 처리 중: {email_data['subject']} ---")
            
            # 1. 메일 요약 (Gemini)
            print("내용 요약 중...")
            summary = summarize_email(
                subject=email_data['subject'],
                sender=email_data['sender'],
                body=email_data['body']
            )
            
            # 2. 카카오톡 전송 포맷 만들기
            kakao_text = f"📬 [새로운 메일 도착]\n\n👤 보낸 사람:\n{email_data['sender']}\n\n📝 제목:\n{email_data['subject']}\n\n✨ 요약:\n{summary}"
            
            # 메일주소 뒤에 message id를 붙이면 해당 메일로 바로 이동하는 링크가 됩니다.
            # (계정이 1개 로그인 되어있을 때 u/0/ 기준)
            mail_link = f"https://mail.google.com/mail/u/0/#inbox/{msg_id}"
            
            # 3. 카카오톡 메시지 전송
            print("카카오톡 알림 전송 중...")
            success = send_to_me(kakao_text, web_url=mail_link)
            
            # 4. 성공 시 읽음 처리 (중복 알림 방지)
            if success:
                print("전송 완료! 메일을 읽음 처리합니다.")
                mark_as_read(service, msg_id)
            else:
                print("카톡 전송 실패로 인해 읽음 처리를 보류합니다.")
                
            # API Rate Limit (호출 제한) 방지를 위한 짧은 대기
            time.sleep(2)
            
    except Exception as e:
        print(f"메일 처리 중 오류 발생: {e}")

def run_bot(interval_minutes=5):
    """
    주기적으로 메일을 확인하는 데몬 프로세스
    """
    print("=" * 50)
    print("Gmail -> Kakao 요약 알림 봇이 시작되었습니다!")
    print(f"확인 주기: {interval_minutes}분")
    print("=" * 50)
    
    while True:
        process_new_emails()
        
        # 다음 주기까지 대기
        time.sleep(interval_minutes * 60)

if __name__ == "__main__":
    # 봇을 실행 (1분마다 확인하도록 설정, 필요에 따라 변경 가능)
    run_bot(interval_minutes=1)
