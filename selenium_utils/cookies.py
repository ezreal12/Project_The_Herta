import pickle
import os

def save_cookies(driver, path):
    with open(path, "wb") as file:
        pickle.dump(driver.get_cookies(), file)
    print("쿠키가 저장되었습니다.")

def load_cookies(driver, path):
    if os.path.exists(path):
        with open(path, "rb") as file:
            cookies = pickle.load(file)
            for cookie in cookies:
                driver.add_cookie(cookie)
        print("쿠키가 로드되었습니다.")
    else:
        print("저장된 쿠키 파일이 없습니다.")
