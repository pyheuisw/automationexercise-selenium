import json
import time      # 겹치지 않는 이메일을 만들기 위해 현재 시간 숫자를 가져오는 도구
import allure
import requests


BASE_URL = "https://automationexercise.com/api"


@allure.feature("인증 API")
@allure.title("API 7: 없는 계정으로 로그인 시 404 반환")
def test_verify_login_invalid_user():
   with allure.step("존재하지 않는 이메일/비밀번호로 POST /verifyLogin 요청"):
       # email과 password 두 개를 data= 딕셔너리에 같이 담아 보냄
       res = requests.post(
           f"{BASE_URL}/verifyLogin",
           data={"email": "not_exist_99999@example.com", "password": "wrongpw"},
       )
       data = res.json()
       allure.attach(json.dumps(data, ensure_ascii=False, indent=2), name="응답 JSON", attachment_type=allure.attachment_type.JSON)
   with allure.step("안쪽 responseCode 404 및 User not found 확인"):
       assert res.status_code == 200
       assert data["responseCode"] == 404
       assert "User not found" in data["message"]

@allure.feature("인증 API")
@allure.title("API 8: 비밀번호 누락 시 400 반환")
def test_verify_login_missing_password():
   with allure.step("password 없이 email만 담아서 POST /verifyLogin 요청"):
       res = requests.post(
           f"{BASE_URL}/verifyLogin",
           data={"email": "test@example.com"},
       )
       data = res.json()
       allure.attach(json.dumps(data, ensure_ascii=False, indent=2), name="응답 JSON", attachment_type=allure.attachment_type.JSON)
   with allure.step("안쪽 responseCode 400 및 누락 안내 문구 확인"):
       assert res.status_code == 200
       assert data["responseCode"] == 400
       assert "missing" in data["message"]

@allure.feature("인증 API")
@allure.title("API 11-7-12 체이닝: 계정 생성(201) -> 로그인 검증(200) -> 계정 삭제(200)")
def test_account_lifecycle_chaining():
   # 실행할 때마다 달라지는 임시 이메일/비밀번호를 변수에 저장 (뒤 단계에서 계속 꺼내 씀!)
   test_email = f"qa_test_{int(time.time())}@example.com"
   test_pw = "Pass1234!"
   # 1단계: 임시 계정 생성 (필수 입력값들을 딕셔너리 하나에 모아둠)
   user_payload = {
       "name": "QAUser",
       "email": test_email,
       "password": test_pw,
       "title": "Mr",
       "birth_date": "10",
       "birth_month": "05",
       "birth_year": "1995",
       "firstname": "Jisu",
       "lastname": "Jeong",
       "company": "QA",
       "address1": "Seoul",
       "country": "India",
       "zipcode": "06000",
       "state": "Seoul",
       "city": "Seoul",
       "mobile_number": "01012345678",
   }
   with allure.step(f"1단계: 임시 계정 생성 ({test_email})"):
       res_create = requests.post(f"{BASE_URL}/createAccount", data=user_payload)
       assert res_create.json()["responseCode"] == 201  # 생성 성공은 201(Created)
   with allure.step("2단계: 방금 만든 계정으로 로그인 검증"):
       res_login = requests.post(
           f"{BASE_URL}/verifyLogin",
           data={"email": test_email, "password": test_pw},
       )
       login_data = res_login.json()
       allure.attach(json.dumps(login_data, ensure_ascii=False, indent=2), name="로그인 응답", attachment_type=allure.attachment_type.JSON)
       assert login_data["responseCode"] == 200
       assert "User exists" in login_data["message"]
   with allure.step("3단계: 테스트용 임시 계정 삭제 (뒷정리)"):
       # 삭제할 때는 requests.delete(...) 사용!
       res_delete = requests.delete(
           f"{BASE_URL}/deleteAccount",
           data={"email": test_email, "password": test_pw},
       )
       assert res_delete.json()["responseCode"] == 200
       assert "Account deleted" in res_delete.json()["message"]