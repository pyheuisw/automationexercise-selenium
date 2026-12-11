from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait



class BasePage:  # 다른 Page 클래스들이 상속받을 기본(부모) 클래스
   BASE_URL = "https://automationexercise.com"
   def __init__(self, driver: WebDriver, timeout: int = 10):
       self.driver = driver
       self.wait = WebDriverWait(driver, timeout)
   def open(self, path: str = "/") -> None:
       self.driver.get(f"{self.BASE_URL}{path}")
   def wait_visible(self, locator):
       return self.wait.until(EC.visibility_of_element_located(locator))
   def wait_clickable(self, locator):
       return self.wait.until(EC.element_to_be_clickable(locator))
   def scroll_to_element(self, element) -> None:
       self.driver.execute_script(
           "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
           element,
       )
   def click(self, locator) -> None:
       el = self.wait_clickable(locator)
       self.scroll_to_element(el)
       try:
           el.click()
       except ElementClickInterceptedException:
           self.driver.execute_script("arguments[0].click();", el)
   def type_text(self, locator, text: str) -> None:
       el = self.wait_visible(locator)
       self.scroll_to_element(el)
       el.clear()
       el.send_keys(text)
   def select_by_text(self, locator, visible_text: str) -> None:
       el = self.wait_visible(locator)
       self.scroll_to_element(el)
       Select(el).select_by_visible_text(visible_text)
   def get_text(self, locator) -> str:
       return self.wait_visible(locator).text.strip()
   def is_visible(self, locator, timeout: int = 3) -> bool:
       try:
           WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
           return True
       except TimeoutException:
           return False