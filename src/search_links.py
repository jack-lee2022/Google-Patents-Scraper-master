from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.common.by import By
import sys
import time
import socket
import re


class SearchLinks:

    def __init__(self, ip = None):
        socket.setdefaulttimeout(30)
        self.options = Options()
        self.options.add_argument("--headless")
        self.options.add_argument("--incognito")
        # 使用固定的Chrome user-agent
        self.options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36')
        if ip:
            self.options.add_argument('--proxy-server=http://' + ip)
        # 适配新版本的Selenium API
        self.driver = webdriver.Chrome(options=self.options)
        self.driver.get('http://patents.google.com/advanced')
        self.prefix = 'https://patents.google.com/patent/'
        self.number_of_results = None
        self.links = []
        self.titles = []

    def search(self, search_terms):
        try:
            # presence_of_element_located doesn't mean it was displayed
            WebDriverWait(self.driver, 10).until(ec.presence_of_element_located((By.ID, 'searchInput')))
        except:
            print('Error loading https://patents.google.com/advanced')
            sys.exit()
        time.sleep(3)
        self.driver.find_element(By.ID, 'searchInput').send_keys(search_terms)
        time.sleep(3)
        self.driver.find_element(By.ID, 'searchButton').click()
        time.sleep(3)
        # set Results/page to 100, so we can perform less "Next page"
        try:
            WebDriverWait(self.driver, 10).until(
                ec.presence_of_element_located((By.XPATH, '//dropdown-menu[@label="Results / page"]')))
            self.driver.find_element(By.XPATH, '//dropdown-menu[@label="Results / page"]').click()
            self.driver.find_element(By.XPATH, '//dropdown-menu[@label="Results / page"]/'
                                              'iron-dropdown/div/div/div/div[4]').click()
        except:
            print('Error selecting 100 results/page')
            sys.exit()

    def check_page_loaded(self):
        try:
            WebDriverWait(self.driver, 10).until(
                ec.presence_of_element_located((
                    By.XPATH, '//paper-tab/div[@class="tab-content style-scope paper-tab"]')))
        except:
            print('Error loading searching results page')
            sys.exit()

    def search_links(self):
        self.check_page_loaded()
        if not self.number_of_results:
            # 添加错误处理，防止正则表达式匹配失败
            try:
                num_results_text = self.driver.find_element(By.ID, 'numResultsLabel').text
                match = re.search('\\b\\d+\\b', num_results_text)
                if match:
                    self.number_of_results = int(match.group())
                else:
                    self.number_of_results = 0  # 设置默认值
                    print(f"无法提取结果数量，文本为: {num_results_text}")
            except Exception as e:
                self.number_of_results = 0
                print(f"获取结果数量时出错: {str(e)}")
        link_elements = self.driver.find_elements(By.XPATH,
            '//search-result-item//article//h4[@class="metadata style-scope search-result-item"]//'
            'span[@class="bullet-before style-scope search-result-item"]//'
            'span[@class="style-scope search-result-item"]')
        title_elements = self.driver.find_elements(By.XPATH,
            '//search-result-item//article//state-modifier//a//h3//span')
        self.links.extend([e.text for e in link_elements if e.text != ''])
        self.titles.extend([e.text for e in title_elements if e.text != ''])

    def collect_links(self):
        while True:
            time.sleep(3)
            self.search_links()
            try:
                WebDriverWait(self.driver, 10).until(
                    ec.presence_of_element_located((By.XPATH, '//iron-icon[@id="icon"]')))
                next_btn = self.driver.find_elements(By.XPATH, '//iron-icon[@id="icon"]')[1]
                if next_btn.is_displayed():
                    next_btn.click()
                else:
                    raise ValueError
            except:
                print('Final page reach!')
            break

        return self.links, self.titles
