import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from pages.base_page import BasePage  # 부모 클래스 불러오기


class HomePage(BasePage):  # BasePage의 open, click, type_text 등을 그대로 물려받음!
   # --- 메인 화면 로케이터 ---
   FIRST_PRODUCT_CARD = (By.CSS_SELECTOR, ".features_items .product-image-wrapper:first-of-type")
   FIRST_PRODUCT_ADD_BTN = (
       By.CSS_SELECTOR,
       ".features_items .product-image-wrapper:first-of-type .productinfo .add-to-cart",
   )
   FIRST_PRODUCT_OVERLAY_ADD_BTN = (
       By.CSS_SELECTOR,
       ".features_items .product-image-wrapper:first-of-type .product-overlay .add-to-cart",
   )
   FIRST_PRODUCT_NAME = (
       By.CSS_SELECTOR,
       ".features_items .product-image-wrapper:first-of-type .productinfo p",
   )
   MODAL_VIEW_CART_LINK = (By.CSS_SELECTOR, "#cartModal a[href='/view_cart']")
   HEADER_SIGNUP_LOGIN = (By.CSS_SELECTOR, "header a[href='/login']")
   # --- 회원가입/로그인 로케이터 ---
   SIGNUP_NAME = (By.CSS_SELECTOR, "[data-qa='signup-name']")
   SIGNUP_EMAIL = (By.CSS_SELECTOR, "[data-qa='signup-email']")
   SIGNUP_BTN = (By.CSS_SELECTOR, "[data-qa='signup-button']")
   PASSWORD = (By.ID, "password")
   FIRST_NAME = (By.ID, "first_name")
   LAST_NAME = (By.ID, "last_name")
   ADDRESS = (By.ID, "address1")
   COUNTRY = (By.ID, "country")
   STATE = (By.ID, "state")
   CITY = (By.ID, "city")
   ZIPCODE = (By.ID, "zipcode")
   MOBILE = (By.ID, "mobile_number")
   CREATE_ACCOUNT_BTN = (By.CSS_SELECTOR, "[data-qa='create-account']")
   ACCOUNT_CREATED_MSG = (By.CSS_SELECTOR, "[data-qa='account-created']")
   CONTINUE_BTN = (By.CSS_SELECTOR, "[data-qa='continue-button']")
   # --- 장바구니 로케이터 ---
   CART_ITEMS_NAME = (By.CSS_SELECTOR, "#cart_info_table tbody tr .cart_description h4 a")
   PROCEED_TO_CHECKOUT = (By.CSS_SELECTOR, ".check_out")
   # --- 주문/결제 로케이터 ---
   COMMENT_TEXTAREA = (By.CSS_SELECTOR, "#ordermsg textarea[name='message']")
   PLACE_ORDER_BTN = (By.CSS_SELECTOR, "a[href='/payment']")
   NAME_ON_CARD = (By.CSS_SELECTOR, "[data-qa='name-on-card']")
   CARD_NUMBER = (By.CSS_SELECTOR, "[data-qa='card-number']")
   CVC = (By.CSS_SELECTOR, "[data-qa='cvc']")
   EXPIRY_MONTH = (By.CSS_SELECTOR, "[data-qa='expiry-month']")
   EXPIRY_YEAR = (By.CSS_SELECTOR, "[data-qa='expiry-year']")
   PAY_CONFIRM_BTN = (By.CSS_SELECTOR, "[data-qa='pay-button']")
   ORDER_PLACED_MSG = (By.CSS_SELECTOR, "[data-qa='order-placed']")
   # --- 메인 화면 동작 ---
   @allure.step("메인 페이지 로드")
   def load(self) -> "HomePage":
       self.open("/")
       self.wait_visible(self.FIRST_PRODUCT_CARD)
       return self
   @allure.step("메인 화면 첫 번째 상품명 조회")
   def get_first_product_name(self) -> str:
       name = self.get_text(self.FIRST_PRODUCT_NAME)
       allure.attach(name, name="First Product Name", attachment_type=allure.attachment_type.TEXT)
       return name
   @allure.step("메인 화면 첫 번째 상품 장바구니 담기")
   def add_first_product_to_cart(self) -> None:
       card = self.wait_visible(self.FIRST_PRODUCT_CARD)
       self.scroll_to_element(card)
       ActionChains(self.driver).move_to_element(card).perform()
       if self.is_visible(self.FIRST_PRODUCT_OVERLAY_ADD_BTN, timeout=2):
           self.click(self.FIRST_PRODUCT_OVERLAY_ADD_BTN)
       else:
           self.click(self.FIRST_PRODUCT_ADD_BTN)
       self.wait_clickable(self.MODAL_VIEW_CART_LINK)
   @allure.step("장바구니 추가 모달에서 'View Cart' 클릭하여 장바구니 이동")
   def go_to_cart_from_modal(self) -> None:
       self.click(self.MODAL_VIEW_CART_LINK)
   @allure.step("회원가입/로그인 페이지로 이동")
   def go_to_login(self) -> None:
       self.click(self.HEADER_SIGNUP_LOGIN)
   # --- 회원가입 동작 ---
   @allure.step("임시 테스트 계정 가입: {email}")
   def register_quick_user(self, name: str, email: str, password: str = "TestPass123!") -> None:
       self.type_text(self.SIGNUP_NAME, name)
       self.type_text(self.SIGNUP_EMAIL, email)
       self.click(self.SIGNUP_BTN)
       self.type_text(self.PASSWORD, password)
       self.type_text(self.FIRST_NAME, "QA")
       self.type_text(self.LAST_NAME, "Tester")
       self.type_text(self.ADDRESS, "123 Test Street")
       self.select_by_text(self.COUNTRY, "Canada")
       self.type_text(self.STATE, "Ontario")
       self.type_text(self.CITY, "Toronto")
       self.type_text(self.ZIPCODE, "M5V2T6")
       self.type_text(self.MOBILE, "01012345678")
       self.click(self.CREATE_ACCOUNT_BTN)
       assert "ACCOUNT CREATED!" in self.get_text(self.ACCOUNT_CREATED_MSG).upper()
       self.click(self.CONTINUE_BTN)
   # --- 장바구니 및 결제 동작 ---
   @allure.step("장바구니 내 상품 목록 조회")
   def get_cart_item_names(self) -> list[str]:
       self.wait_visible(self.CART_ITEMS_NAME)
       items = [el.text.strip() for el in self.driver.find_elements(*self.CART_ITEMS_NAME)]
       allure.attach("\n".join(items), name="Cart Items", attachment_type=allure.attachment_type.TEXT)
       return items
   @allure.step("장바구니에서 'Proceed To Checkout' 진행")
   def proceed_to_checkout(self) -> None:
       self.click(self.PROCEED_TO_CHECKOUT)
   @allure.step("주문 코멘트 입력 및 'Place Order' 클릭")
   def place_order(self, comment: str = "Automated E2E order") -> None:
       self.type_text(self.COMMENT_TEXTAREA, comment)
       self.click(self.PLACE_ORDER_BTN)
   @allure.step("카드 결제 정보 입력 및 결제 확정")
   def pay_with_card(
       self,
       name: str,
       card_number: str,
       cvc: str,
       month: str,
       year: str,
   ) -> None:
       self.type_text(self.NAME_ON_CARD, name)
       self.type_text(self.CARD_NUMBER, card_number)
       self.type_text(self.CVC, cvc)
       self.type_text(self.EXPIRY_MONTH, month)
       self.type_text(self.EXPIRY_YEAR, year)
       self.click(self.PAY_CONFIRM_BTN)
   @allure.step("결제 완료 메시지 조회")
   def get_order_confirmation_text(self) -> str:
       return self.get_text(self.ORDER_PLACED_MSG)