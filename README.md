# E-Commerce Checkout E2E Test Automation

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-9.x-0A9EDC)
![Selenium](https://img.shields.io/badge/Selenium-4.x-43B02A)
![Jenkins](https://img.shields.io/badge/CI-Jenkins-D24939?logo=jenkins&logoColor=white)

커머스 사이트([Automation Exercise](https://automationexercise.com))에서 **회원가입 → 첫 상품 장바구니 담기 → Checkout → 카드 결제 → 주문 완료**까지를
하나의 End-to-End 테스트로 자동화한 프로젝트입니다. Pytest + Selenium 기반이며, Jenkins 파이프라인으로 정기 실행과 리포트 발행까지 연결되어 있습니다.

화면을 조작하는 데서 끝내지 않고, **“주문이 실제로 완결되었는가”를 판정**하는 것을 목표로 합니다.
실패하면 그 시점의 화면·URL·DOM이 Allure 리포트에 자동으로 첨부되어, 재현 없이 원인을 좁힐 수 있습니다.

> 최근 실행: **2026-11-24 통과** — 장바구니 일치 검증부터 `ORDER PLACED!` 최종 판정까지

---

## 1. 검증 시나리오

공식 시나리오 **Test Case 16 (Place Order: Login before Checkout)** 의 결제 완료 흐름을 기준선으로 삼았습니다.
다만 로그인 계정을 미리 준비하는 대신, **매 실행마다 새 계정을 생성**해 선행 조건 의존을 없앴습니다.

### 왜 이 범위인가

범위를 이렇게 좁힌 이유는 실무 기준입니다. 무엇을 먼저 자동화할지는 아래 세 가지로 정했습니다.

- **돈이 오가는 경로** — 결제·할인·환불은 틀렸을 때 바로 손실이나 클레임으로 이어집니다. 결제 완료까지의 경로를 1순위로 두었습니다.
- **시간이 지나야 드러나는 것** — 기간 만료·배치 반영처럼 실행 시점과 결과 시점이 다른 조건은 수동 회귀에서 가장 자주 빠집니다. 코드가 바뀌지 않아도 정기 실행(cron)으로 매일 확인하는 이유입니다.
- **정상 흐름 이후의 예외** — 취소·반품·부분 취소처럼 정상 완료 뒤에 생기는 상태 전이는 이 시나리오에 넣지 않고 별도 시나리오로 분리했습니다.

이 중 매일 반복되는 결제 완료 경로 1건을 첫 자동화 대상으로 골랐습니다.

| 단계 | 동작 | 검증 |
|:---:|---|---|
| 1 | Signup / Login → 동적 계정 생성(`qa_{timestamp}@example.com`) → 상세 정보 입력 → Create Account | `ACCOUNT CREATED!` 문구 노출 |
| 2 | 메인 첫 번째 상품 카드에서 상품명 읽기 | — (이후 비교용 기대값) |
| 3 | 카드 hover → Add to cart → 모달의 View Cart | — |
| 4 | 장바구니 상품 목록 조회 | **2단계 상품명이 장바구니에 포함** |
| 5 | Proceed To Checkout → 코멘트 입력 → Place Order → 더미 카드 결제 | — |
| 6 | 주문 완료 화면 | **`ORDER PLACED!` 문구 포함 (최종 판정)** |

- 실행 대상 테스트: `tests/test_first_product_checkout.py::test_first_product_add_to_cart_and_checkout` (1건)
- Allure 라벨: `epic=E-Commerce Storefront`, `feature=Cart & Checkout`, `severity=CRITICAL`
- 결제 정보는 사이트가 제공하는 **테스트용 더미 카드 값**만 사용합니다.

---

## 2. 기술 스택

| 구분 | 사용 | 비고 |
|---|---|---|
| Language | Python 3.12+ | Jenkins 에이전트는 Python 3.13 기준 |
| Test Framework | `pytest==9.2.0` | fixture · hook 기반 |
| Browser Automation | `selenium==4.53.0` | Chrome, 드라이버는 Selenium 내장 관리 사용 |
| Reporting | `allure-pytest`, JUnit XML | Allure 스텝/첨부 + Jenkins 결과 수집 |
| Design Pattern | Page Object Model | `pages/base_page.py`, `pages/home_page.py` |
| CI | Jenkins (Pipeline, Declarative) | `Jenkinsfile` |

---

## 3. 폴더 구조

```
automationexercise-checkout/
├── Jenkinsfile                      # CI 파이프라인 정의 (트리거·스테이지·리포트 발행)
├── conftest.py                      # driver fixture, 실패 아티팩트 수집, makereport 훅
├── requirements.txt                 # pytest / selenium / allure-pytest
├── README.md
├── pages/
│   ├── base_page.py                 # 공통 액션 (대기·클릭·입력·스크롤)
│   └── home_page.py                 # 로케이터 + 도메인 플로우 (회원가입·장바구니·결제)
├── tests/
│   ├── test_first_product_checkout.py   # E2E 시나리오 (실제 검증 대상)
│   └── demo_failure_screenshot.py        # 실패 아티팩트 확인용 데모 (pytest 자동 수집 제외)
├── screenshots/                     # 실패 시 생성되는 스크린샷 (실행 후 생성)
└── reports/                         # JUnit XML · Allure 결과 (실행 후 생성)
```

> `demo_failure_screenshot.py` 는 실패 시 첨부가 실제로 생성되는지 확인하려고 둔 파일입니다.
> `test_` 로 시작하지 않아 `pytest` 가 자동 수집하지 않으며, CI 실행 대상에도 포함되지 않습니다.

---

## 4. 로컬 실행 방법

### 사전 준비

- Python 3.12 이상
- Google Chrome 설치 (드라이버는 Selenium이 실행 시 자동으로 준비하므로 별도 설정이 필요 없습니다. 최초 실행 시 인터넷 연결이 필요할 수 있습니다.)

### 설치

```powershell
# Windows PowerShell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 실행

```powershell
# 시나리오 1건 실행
.\.venv\Scripts\python.exe -m pytest -v

# Allure 리포트용 결과까지 함께 생성
.\.venv\Scripts\python.exe -m pytest -v tests/test_first_product_checkout.py --alluredir=reports/allure-results --clean-alluredir
```

```bash
# macOS / Linux
python -m pytest -v
```

`conftest.py` 에서 Chrome 실행 옵션을 지정합니다(창 크기 `1440x900`, headless 실행).
**실행 화면을 눈으로 확인하고 싶을 때**는 `conftest.py` 의 `--headless=new` 옵션 줄을 주석 처리하면 브라우저 창이 뜹니다.

### 결과 확인

| 산출물 | 위치 | 설명 |
|---|---|---|
| Allure 결과 | `reports/allure-results/` | `allure serve reports/allure-results` 로 열람 (Allure CLI 필요) |
| 실패 스크린샷 | `screenshots/{테스트이름}.png` | 실패 시에만 저장 |
| Allure 첨부 | 리포트 내 | 실패 시 `Failure Screenshot`(PNG) · `Current URL on Failure`(TEXT) · `Page Source on Failure`(HTML) |

### 실행 증거

리뷰어가 3분 안에 “돌아가는지”를 확인할 수 있도록, 최근 실행의 통과 리포트 1장을 저장소에 함께 둡니다.

<!-- docs/allure-overview.png 를 저장소에 올린 뒤 아래 행을 확정하세요. 이미지가 없으면 이 행을 빼고 빌드 로그 링크로 대체합니다. -->

| 항목 | 내용 |
|---|---|
| 최근 실행 | 2026-11-24 · 14:18 broken(가입 단계 타임아웃) → 14:20 passed(Allure 스텝 12개 전체 통과) |
| 통과 리포트 | `docs/allure-overview.png` — Allure Overview 화면 1장 |
| 실패 시 | 같은 리포트에 PNG · 현재 URL · Page Source 가 자동 첨부되어 재현 없이 원인을 좁힐 수 있음 |

---

## 5. Jenkins CI 연동

`Jenkinsfile` 을 저장소 루트에 두고, **Pipeline job(또는 Multibranch Pipeline)에서 SCM의 Jenkinsfile을 사용**하도록 설정합니다.

### 트리거

| 설정 | 값 | 의미 |
|---|---|---|
| SCM 폴링 | `pollSCM('H/5 * * * *')` | 5분 간격으로 변경 확인, 변경이 있으면 빌드 |
| 정기 실행 | `cron('TZ=Asia/Seoul\n0 15 * * 1-5')` | **Asia/Seoul 기준 평일 15시** 자동 실행 |

정기 실행을 함께 두는 이유는, 코드가 바뀌지 않아도 **대상 사이트의 상품·배너가 바뀌면 시나리오가 깨질 수 있기** 때문입니다.

### 스테이지

| # | 스테이지 | 내용 |
|:---:|---|---|
| 1 | Windows 실행 확인 | `whoami`, Python 버전 출력 — 환경 문제와 테스트 실패를 구분하기 위한 로그 |
| 2 | 가상환경 준비 | `venv` 생성 후 `pip install -r requirements.txt` |
| 3 | 결제 테스트 실행 | `pytest -v tests/test_first_product_checkout.py --junitxml=reports/junit.xml --alluredir=reports/allure-results --clean-alluredir` |
| — | `post { always }` | `junit` 결과 수집 + Allure 리포트 발행 (성공·실패 무관) |

### 전제 조건

- **Windows 에이전트**: 현재 파이프라인은 `bat` 스텝 기반이며 Python 실행 경로가 절대경로로 지정되어 있습니다.
  다른 환경에서 사용할 때는 `Jenkinsfile` 의 Python 경로를 해당 에이전트의 경로(또는 Jenkins `tool` 설정)로 바꿔야 합니다.
- **Jenkins 플러그인**: JUnit, Allure Jenkins Plugin
- **Allure Commandline**: Jenkins 전역 도구 설정에 `allure-3` 이름으로 등록 (파이프라인에서 `commandline: 'allure-3'` 로 참조)

---

## 6. 주요 설계 포인트

### 6.1 Page Object Model — 조작은 페이지로, 판정은 테스트로

로케이터(32개)와 화면 조작은 `pages/home_page.py` 에, 그 위의 공통 액션은 `pages/base_page.py` 에 두었습니다.
테스트 함수에는 시나리오만 남습니다.

```python
page.load()
first_product_name = page.get_first_product_name()
page.add_first_product_to_cart()
page.go_to_cart_from_modal()

cart_items = page.get_cart_item_names()
assert first_product_name in cart_items
```

사이트가 개편되어 선택자가 바뀌어도 수정 지점이 페이지 객체 한 곳으로 모입니다.

### 6.2 대기 전략 — 암묵적 대기를 끄고 명시적 대기만

`conftest.py` 에서 `implicitly_wait(0)` 으로 암묵적 대기를 끄고, `WebDriverWait` 조건 대기만 사용합니다.
대기 시간이 코드에 드러나므로 “느린데 왜 느린지 모르는” 상황이 줄어듭니다.

| 목적 | 대기 |
|---|---|
| 일반 요소 탐색 | 최대 10초 (`WebDriverWait(driver, 10)`) |
| 가시성 확인(분기용) | 3초 — 시간 초과 시 예외 대신 `False` 반환 |
| hover 오버레이 판별 | 2초 |

### 6.3 클릭 차단 대응 — JS 클릭 폴백

배너나 고정 헤더가 버튼을 덮으면 Selenium은 `ElementClickInterceptedException` 을 던집니다.
`BasePage.click()` 은 요소를 화면 중앙으로 스크롤한 뒤 일반 클릭을 시도하고, 차단되면 JS 클릭으로 폴백합니다.

```python
def click(self, locator) -> None:
    el = self.wait_clickable(locator)
    self.scroll_to_element(el)
    try:
        el.click()
    except ElementClickInterceptedException:
        self.driver.execute_script("arguments[0].click();", el)
```

> 폴백은 flakiness를 줄이는 수단입니다. 클릭 차단이 반복되는 화면은 UI 결함 후보로 따로 확인하는 것이 좋습니다.

### 6.4 테스트 데이터 격리 — 매 실행이 독립적이도록

고정 이메일을 쓰면 두 번째 실행부터 `Email Address already exist!` 로 실패합니다.
실행 시각을 꼬리표로 붙여 매 실행이 새 계정을 사용합니다.

```python
unique_suffix = int(time.time())
test_email = f"qa_{unique_suffix}@example.com"
```

### 6.5 장애 분석 자동화 — 실패한 순간을 그대로 남기기

`pytest_runtest_makereport` 훅으로 테스트 결과를 fixture에 전달하고, fixture 종료 시점에 실패 아티팩트를 수집합니다.

```python
@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if report.when == "call":
        item.rep_call = report
    return report
```

수집 항목: 스크린샷(로컬 `screenshots/` + Allure PNG), 현재 URL(Allure TEXT), Page Source(Allure HTML).
CI에서 빌드가 깨졌을 때 “다시 돌려서 눈으로 확인하는” 왕복을 줄이는 것이 목적입니다.

---

## 7. 테스트 데이터 및 주의사항

- 이 테스트는 **실제로 주문을 제출**합니다. 결제는 사이트가 제공하는 더미 카드 값으로만 진행됩니다.
- 생성한 계정과 장바구니는 **정리하지 않습니다**(계정 삭제 스텝 없음). 연습용 사이트 특성상 데이터가 누적될 수 있습니다.
- 발견한 상품명이 장바구니와 다르면 결제 단계 이전에 실패하도록 되어 있습니다.
- 중간에 실패한 뒤 다시 실행할 때는 계정이 매번 새로 만들어지므로 이전 상태와 충돌하지 않습니다.

---

## 8. 알려진 한계와 다음 단계

| 항목 | 현재 | 다음 |
|---|---|---|
| 공통 헬퍼 | `BasePage` 와 `HomePage` 에 유사 헬퍼가 각각 존재 | `HomePage` 가 `BasePage` 를 상속하도록 통합 |
| 실행 모드 | headless 옵션이 코드에 고정 | `--headed` 등 CLI 옵션으로 분기 |
| 테스트 데이터 정리 | 계정·장바구니 미정리, 초 단위 고유값 | 계정 삭제 스텝 추가, `uuid4` 기반 고유값 |
| 검증 범위 | 주문 완결 여부까지 | 수량·합계, 쿠폰 할인, 배송지·청구지 일치, 인보이스 다운로드 |
| 준비 구간 | 회원가입·장바구니를 UI로 수행 | API로 사전 세팅 후 UI는 검증 대상만 |
| 테스트 데이터 | 상품 1건 고정, 쿠폰·회원 조건 없음 | 회원유형·쿠폰·프로모션을 조건 축으로 정의해 조합 표에서 데이터를 생성 (실무에서 10축·200조합으로 운영한 방식을 이식) |
| 이식성 | Windows `bat` + 절대경로 | Jenkins `tool`·환경변수, Docker 에이전트 |

---

## 9. 참고

- 공식 시나리오: <https://automationexercise.com/test_cases> (Test Case 16)
- Allure Report: <https://allurereport.org/docs/>
- Selenium WebDriver (Python): <https://www.selenium.dev/documentation/webdriver/>
