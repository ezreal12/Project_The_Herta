from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
from selenium_utils.utils import get_sleep_time
from config.settings import BASE_SLEEP_TIME_LOW, BASE_SLEEP_TIME_MIDDLE
from datetime import datetime


def extract_data_from_div(driver, xpath):
    results = []
    parent_div = driver.find_element(By.XPATH, xpath)
    child_divs = parent_div.find_elements(By.XPATH, "./div")  # 바로 하위 div만 가져오기

    for child_div in child_divs:
        # "data-href" 속성 추출
        data_href_elements = child_div.find_elements(By.XPATH, ".//*[@data-href]")
        data_hrefs = [elem.get_attribute("data-href") for elem in data_href_elements]

        # "h2" 태그 텍스트 추출
        h2_elements = child_div.find_elements(By.TAG_NAME, "h2")
        title = h2_elements[0].text if h2_elements else ""

        # 날짜 데이터 추출
        date_elements = child_div.find_elements(By.XPATH, ".//*[contains(text(), 'Jan') or contains(text(), 'Feb') or contains(text(), 'Mar') or contains(text(), 'Apr') or contains(text(), 'May') or contains(text(), 'Jun') or contains(text(), 'Jul') or contains(text(), 'Aug') or contains(text(), 'Sep') or contains(text(), 'Oct') or contains(text(), 'Nov') or contains(text(), 'Dec')]")
        write_dates = []
        for date_elem in date_elements:
            raw_date = date_elem.text.strip()
            try:
                # 날짜 파싱 및 포맷 변환
                if "," in raw_date:
                    parsed_date = datetime.strptime(raw_date, "%b %d, %Y")
                else:
                    current_year = datetime.now().year
                    parsed_date = datetime.strptime(f"{raw_date}, {current_year}", "%b %d, %Y")
                write_dates.append(parsed_date.strftime("%Y-%m-%d"))
            except ValueError:
                continue

        # 결과 추가
        for data_href in data_hrefs:
            for write_date in write_dates:
                results.append({"title": title, "write_date": write_date, "data-href": data_href})

    # 중복 제목 제거
    unique_results = {item['title']: item for item in results}.values()
    return list(unique_results)


def click_show_more(driver):
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.END)
    time.sleep(get_sleep_time(BASE_SLEEP_TIME_LOW))
    try:
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for button in buttons:
            if "Show more" in button.text:
                button.click()
                time.sleep(get_sleep_time(BASE_SLEEP_TIME_MIDDLE))
                return True
    except Exception as e:
        print(f"다음 버튼을 클릭하는 중 오류 발생: {e}")
    return False

def extract_text_from_url(driver, url):
    try:
        # 새 탭 열기
        driver.execute_script("window.open('{}', '_blank');".format(url))
        driver.switch_to.window(driver.window_handles[-1])
        time.sleep(get_sleep_time(BASE_SLEEP_TIME_MIDDLE))  # 페이지 로딩 대기

        # "article" 태그의 모든 텍스트 추출
        articles = driver.find_elements(By.TAG_NAME, "article")
        max_text = ""
        for article in articles:
            article_text = article.text.strip()
            if len(article_text) > len(max_text):
                max_text = article_text

        # 탭 닫기
        driver.close()
        driver.switch_to.window(driver.window_handles[0])

        return max_text
    except Exception as e:
        print(f"URL 데이터 추출 중 오류 발생: {e}")
        return ""


def parse_div_data(driver, start_date, end_date, target_count, max_page_loop_count = 150):
    """
    지정된 날짜 범위와 데이터 개수 조건을 만족할 때까지 데이터를 수집하며 페이지를 이동합니다.

    :param driver: Selenium WebDriver
    :param start_date: 시작 날짜 (형식: 'YYYY-MM-DD')
    :param end_date: 종료 날짜 (형식: 'YYYY-MM-DD')
    :param target_count: 수집하려는 데이터의 개수
    :return: 수집된 데이터 리스트
    """
    xpath = '//*[@id="root"]/div/div[3]/div[2]/div/main/div/div/div[2]/div'
    results = []

    # 시작 날짜와 종료 날짜를 datetime 객체로 변환
    start_date_obj = datetime.strptime(start_date, "%Y-%m-%d")
    end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
    loop_count = 0
    while len(results) < target_count:
        print(f"현재 수집된 데이터 개수: {len(results)}/{target_count}")

        # 현재 페이지에서 데이터 추출
        page_results = extract_data_from_div(driver, xpath)

        # 날짜 필터링
        for item in page_results:
            write_date_obj = datetime.strptime(item["write_date"], "%Y-%m-%d")

            if start_date_obj <= write_date_obj <= end_date_obj:
                results.append(item)

                # 목표 개수 달성 시 중지
                if len(results) >= target_count:
                    break

        # 목표 개수를 달성했거나 더 이상 "Show more" 버튼이 없을 경우 중지
        if len(results) >= target_count or not click_show_more(driver):
            break

        # 루프 카운트 증가 및 최대 루프 카운트 초과 시 중지
        loop_count += 1
        if loop_count >= max_page_loop_count:
            print(f"최대 페이지 루프 카운트 {max_page_loop_count}에 도달하여 중지합니다.")
            break

        # 페이지 로딩 대기
        time.sleep(get_sleep_time(BASE_SLEEP_TIME_LOW))

    print(f"데이터 수집 완료. 총 {len(results)}개 수집됨.")
    return results
