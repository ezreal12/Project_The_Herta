import traceback
from selenium_utils.driver import init_driver
from selenium_utils.cookies import load_cookies, save_cookies
from selenium_utils.scraping import parse_div_data, extract_text_from_url
from database.db_manager import init_db, insert_data, close_db
from config.settings import COOKIE_FILE, BASE_SLEEP_TIME_LOW, KEY_WORDS
from selenium_utils.utils import get_sleep_time
import util.file_util as file_util
import os
import time
import datetime


def exit(driver, conn, cursor):
    save_cookies(driver, COOKIE_FILE)
    driver.quit()
    close_db(conn, cursor)
def main():
    driver = None
    conn = None
    cursor = None
    for key_word in KEY_WORDS:
        try:
            driver = init_driver()
            driver.get("https://medium.com/search?q="+key_word)
            time.sleep(get_sleep_time(BASE_SLEEP_TIME_LOW))

            if os.path.exists(COOKIE_FILE):
                load_cookies(driver, COOKIE_FILE)
                driver.refresh()
                time.sleep(get_sleep_time(BASE_SLEEP_TIME_LOW))

            conn, cursor = init_db()

            end_date = datetime.datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.datetime.now() - datetime.timedelta(days=31)).strftime('%Y-%m-%d')
            target_count = 100

            parsed_data = parse_div_data(driver, start_date, end_date, target_count)
            print("\n파싱된 데이터:")
            for data in parsed_data:
                # title 양식을 바로 파일 저장 가능한 양식으로 치환
                data["title"] = file_util.sanitize_filename(data["title"])
                print(data)

                cursor.execute("SELECT COUNT(*) FROM news_db WHERE title = ?", (data["title"],))
                if cursor.fetchone()[0] == 0:
                    if "data-href" in data:
                        additional_text = extract_text_from_url(driver, data["data-href"])
                        print(f"추가 텍스트: {additional_text}")
                        insert_data(cursor, data["title"], additional_text, data["write_date"])
            exit(driver, conn, cursor)
            break

        except Exception as e:
            print("\n[오류 발생]")
            print("오류 내용:", e)
            print("오류 스택:")
            traceback.print_exc()  # 자세한 오류 정보 출력
            print("현재 드라이버를 닫지 않고 사용자 입력 대기 중...")
            
            user_input = input("'continue'를 입력하면 드라이버를 초기화하고 이어서 실행합니다. ('quit' 입력 시 종료): ").strip().lower()
            if user_input == "continue":
                if driver:
                    driver.quit()
                continue
            elif user_input == "quit":
                if driver:
                    exit(driver, conn, cursor)
                print("프로그램이 종료되었습니다.")
                break

if __name__ == "__main__":
    main()
