def test_failure_screenshot(driver):
    driver.get("data:text/html,<h1>Screenshot check</h1>")
    assert False, "실패 화면 첨부 확인용 테스트"