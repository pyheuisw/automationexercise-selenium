import sqlite3
import allure
import pytest

@pytest.fixture
def db_conn():
   # 1. 테스트용 가상 DB 생성 (:memory:는 파일 없이 메모리에서 초고속 실행)
   conn = sqlite3.connect(":memory:")
   cursor = conn.cursor()
   # 2. 이커머스 주문·상품 테이블 생성 (수량 > 0 제약조건 포함)
   cursor.execute("""
       CREATE TABLE orders (
           order_id INTEGER PRIMARY KEY,
           order_no TEXT UNIQUE,
           total_amount INTEGER,
           status TEXT
       )
   """)
   cursor.execute("""
       CREATE TABLE order_items (
           item_id INTEGER PRIMARY KEY,
           order_id INTEGER,
           product_name TEXT,
           price INTEGER,
           quantity INTEGER CHECK (quantity > 0)
       )
   """)
   # 3. 테스트 데이터 삽입: 1번 주문 (스킨 30,000원 2개 + 로션 40,000원 1개 = 총 100,000원)
   cursor.execute(
       "INSERT INTO orders VALUES (1, 'ORD-20261214-001', 100000, 'ORDERED')"
   )
   cursor.execute("INSERT INTO order_items VALUES (1, 1, '보습 스킨', 30000, 2)")
   cursor.execute("INSERT INTO order_items VALUES (2, 1, '영양 로션', 40000, 1)")
   conn.commit()
   yield conn
   conn.close()

@allure.feature("DB 무결성 검증")
@allure.title("주문 총금액과 개별 품목(단가 x 수량) 합계 정합성 검증")
def test_order_total_amount_integrity(db_conn):
   cursor = db_conn.cursor()
   with allure.step("1. SQL JOIN과 SUM으로 개별 품목 실제 합계 계산"):
       cursor.execute("""
           SELECT o.total_amount, SUM(i.price * i.quantity)
           FROM orders o
           JOIN order_items i ON o.order_id = i.order_id
           WHERE o.order_id = 1
           GROUP BY o.order_id
       """)
       row = cursor.fetchone()
       expected_total, actual_sum = row[0], row[1]
   with allure.step(f"2. 주문 총금액({expected_total}원)과 품목 합계({actual_sum}원) 일치 비교"):
       assert (
           expected_total == actual_sum
       ), f"불일치 발생: 총금액={expected_total}, 품목합={actual_sum}"

@allure.feature("DB 상태 전이 검증")
@allure.title("결제 완료 시 주문 상태 ORDERED -> PAID 변경 검증")
def test_order_status_transition_to_paid(db_conn):
   cursor = db_conn.cursor()
   with allure.step("1. 결제 완료 처리 (UPDATE status = 'PAID')"):
       cursor.execute(
           "UPDATE orders SET status = 'PAID' WHERE order_id = 1"
       )
       db_conn.commit()
   with allure.step("2. DB에서 주문 상태 조회 및 검증"):
       cursor.execute("SELECT status FROM orders WHERE order_id = 1")
       status = cursor.fetchone()[0]
       assert status == "PAID"

@allure.feature("DB 제약조건 검증")
@allure.title("비정상 수량(0 이하) 입력 시 DB IntegrityError 차단 검증")
def test_invalid_quantity_rejected_by_db(db_conn):
   cursor = db_conn.cursor()
   with allure.step("1. 수량이 0인 잘못된 상품 INSERT 시도 시 DB가 차단하는지 확인"):
       with pytest.raises(sqlite3.IntegrityError):
           cursor.execute(
               "INSERT INTO order_items VALUES (3, 1, '오류 상품', 10000, 0)"
           )