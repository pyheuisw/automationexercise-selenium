import json       # 파이썬 데이터(dict)를 예쁜 JSON 글자로 바꿔주는 기본 도구 불러오기
import allure     # 테스트 결과를 리포트로 기록해 주는 Allure 도구 불러오기
import requests   # 인터넷 주소로 GET/POST 요청을 보내는 도구 불러오기
# 모든 API 주소 앞부분이 똑같아서 BASE_URL이라는 변수(상자)에 저장해 둠
import pytest  # import 모여있는 곳에 추가해도 되고, 여기에 둬도 동작해요


BASE_URL = "https://automationexercise.com/api"


@allure.feature("상품 API")                    # 리포트에서 큰 카테고리(기능 그룹) 이름표 붙이기
@allure.title("API 1: 전체 상품 목록 조회 (GET 200)")  # 리포트에 표시할 테스트 제목 정하기
def test_get_all_products_list():              # pytest가 실행할 테스트 함수 정의 (test_로 시작해야 인식)
   # 'with'로 스텝(단계) 시작 ~ 끝을 묶음: 아래 들여쓰기된 코드들이 이 스텝 안에 들어감
   with allure.step("GET /productsList 요청 보내기"):
       # f"{BASE_URL}/productsList" -> 변수 값을 끼워 넣어 완성한 주소로 GET 요청 후, 답장을 res 변수에 저장
       res = requests.get(f"{BASE_URL}/productsList")
       # 서버 답장(res) 안의 JSON 본문을 파이썬 딕셔너리({키: 값})로 풀어서 data 변수에 저장
       data = res.json()
       # 리포트 안에 서버 응답 JSON을 첨부파일로 붙이는 함수 호출
       allure.attach(
           json.dumps(data, ensure_ascii=False, indent=2)[:1500],  # 1번 재료: 한글 안 깨지게+2칸 들여쓰기로 바꾼 뒤 앞 1500글자만 자름
           name="응답 JSON 일부",                                   # 2번 재료(파라미터): 첨부파일 이름 지정
           attachment_type=allure.attachment_type.JSON,            # 3번 재료(파라미터): 이 첨부파일은 JSON 형식이라고 알려줌
       )
   # 두 번째 스텝 시작: 이제부터는 검증(Pass/Fail 판정) 단계
   with allure.step("응답 코드 200 및 상품 목록 검증"):
       assert res.status_code == 200      # 겉봉투 HTTP 상태 코드가 200인지 확인
       assert data["responseCode"] == 200 # 안쪽 JSON의 responseCode 값이 200인지 확인
       assert len(data["products"]) > 0   # products 목록 개수(len)가 0보다 큰지(1개 이상인지) 확인

@allure.feature("상품 API")
@allure.title("API 2: 상품 목록 조회 주소에 POST 요청 시 405 반환")
def test_post_all_products_list_not_allowed():
   with allure.step("POST /productsList 잘못된 메서드로 요청 보내기"):
       res = requests.post(f"{BASE_URL}/productsList")  # 이번엔 GET 대신 POST로 요청
       data = res.json()
       allure.attach(
           json.dumps(data, ensure_ascii=False, indent=2),  # 에러 메시지는 짧아서 [:1500] 없이 전체 첨부
           name="응답 JSON",
           attachment_type=allure.attachment_type.JSON,
       )
   with allure.step("겉은 200이지만 안쪽 responseCode가 405인지 검증"):
       assert res.status_code == 200                   # 겉 HTTP 코드는 200
       assert data["responseCode"] == 405              # 안쪽 responseCode는 405
       assert "not supported" in data["message"]       # message 문장 안에 "not supported"가 포함(in)되어 있는지 확인



@allure.feature("상품 API")
@allure.title("API 5: 상품 검색 성공 - '{keyword}' (POST 200)")
@pytest.mark.parametrize("keyword", ["top", "tshirt", "jean"])  # keyword에 3개 단어를 차례로 넣어 3번 실행
def test_search_product_success(keyword):                       # 괄호 안 keyword로 위 단어를 하나씩 받음
   with allure.step(f"POST /searchProduct 요청 (검색어: {keyword})"):
       # data= 안에 검색어를 담아 POST 요청 보내기
       res = requests.post(f"{BASE_URL}/searchProduct", data={"search_product": keyword})
       data = res.json()
       allure.attach(
           json.dumps(data, ensure_ascii=False, indent=2)[:1500],
           name=f"검색 결과 ({keyword})",
           attachment_type=allure.attachment_type.JSON,
       )
   with allure.step("응답 코드 200 및 검색 결과 존재 여부 검증"):
       assert res.status_code == 200        # 겉 HTTP 코드 200 확인
       assert data["responseCode"] == 200   # 안쪽 responseCode 200 확인
       assert len(data["products"]) > 0     # 검색된 상품이 1개 이상인지 확인

@allure.feature("상품 API")
@allure.title("API 6: 필수 파라미터 누락 시 400 반환")
def test_search_product_missing_param():
   with allure.step("search_product 없이 POST /searchProduct 요청"):
       # 일부러 data= 없이 빈손으로 POST 요청 보내기 (예외 케이스 테스트)
       res = requests.post(f"{BASE_URL}/searchProduct")
       data = res.json()
       allure.attach(
           json.dumps(data, ensure_ascii=False, indent=2),
           name="에러 응답 JSON",
           attachment_type=allure.attachment_type.JSON,
       )
   with allure.step("안쪽 responseCode 400 및 안내 문구 검증"):
       assert res.status_code == 200                            # 겉은 200
       assert data["responseCode"] == 400                       # 안쪽이 400(잘못된 요청)인지 확인
       assert "search_product" in data["message"]               # 어떤 파라미터가 빠졌는지 친절히 알려주는지 확인