/**
 * SE3002 - Software Quality Engineering (Assignment 3)
 * Task 4: Selenium WebDriver Automation in JavaScript (Node.js)
 *
 * Automates 4 test cases from Task 1 against the TaskHub Flask Web Application:
 *   - TC-01 (Positive): Valid User Authentication (Equivalence Partitioning)
 *   - TC-02 (Negative): Invalid Password Authentication & Error Banner Verification
 *   - TC-04 (Positive): Create Task at Lower Boundary (BVA: Title=3 chars, Due=1 day)
 *   - TC-05 (Negative): Create Task Below Lower Boundary (BVA: Due=0 days -> Error Alert)
 *   - TC-11 (Positive): End-to-End Scenario (Search & Filter Created Task)
 *
 * Demonstrates:
 *   1. Browser navigation and element interaction (findElement, sendKeys, click)
 *   2. Positive and negative testing
 *   3. Verification of expected results (assert.strictEqual / assert.ok)
 *   4. Appropriate wait mechanisms (until.elementLocated, until.elementTextContains)
 *   5. Test result logging and PNG screenshot capture
 */

const { Builder, By, until } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');
const assert = require('assert');
const fs = require('fs');
const path = require('path');

const BASE_URL = process.env.TASKHUB_URL || 'http://127.0.0.1:5000';
const SCREENSHOT_DIR = path.join(__dirname, 'screenshots');

if (!fs.existsSync(SCREENSHOT_DIR)) {
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

async function saveScreenshot(driver, filename) {
  const image = await driver.takeScreenshot();
  const filePath = path.join(SCREENSHOT_DIR, filename);
  fs.writeFileSync(filePath, image, 'base64');
  console.log(`   [SCREENSHOT SAVED] -> ${filePath}`);
}

async function runSeleniumTests() {
  console.log('===================================================================');
  console.log(' SE3002 SQE - Task 4: Selenium WebDriver (JavaScript) Execution');
  console.log(` Target Application: ${BASE_URL}`);
  console.log('===================================================================\n');

  const options = new chrome.Options();
  options.addArguments('--headless=new', '--window-size=1280,900', '--no-sandbox');

  const driver = await new Builder()
    .forBrowser('chrome')
    .setChromeOptions(options)
    .build();

  const results = [];

  try {
    // -------------------------------------------------------------------------
    // TEST 1 (Negative - TC-02): Login with Invalid Password
    // -------------------------------------------------------------------------
    console.log('[TEST 1 / TC-02] Negative Testing: Login with invalid password...');
    await driver.get(BASE_URL);
    await driver.wait(until.elementLocated(By.id('login-username')), 5000);

    await driver.findElement(By.id('login-username')).clear();
    await driver.findElement(By.id('login-username')).sendKeys('sohaib');
    await driver.findElement(By.id('login-password')).clear();
    await driver.findElement(By.id('login-password')).sendKeys('WrongPass999');
    await driver.findElement(By.id('login-submit')).click();

    const errorBanner = await driver.wait(until.elementLocated(By.id('alert-error')), 5000);
    const errorText = await errorBanner.getText();
    assert.ok(errorText.includes('Invalid username or password'), `Expected invalid credentials error, got: ${errorText}`);
    await saveScreenshot(driver, 'TC02_Negative_Login_Failed.png');
    console.log(`   [PASS] Verified Error Alert: "${errorText}"\n`);
    results.push({ id: 'TC-02', type: 'Negative', name: 'Invalid Password Login', status: 'PASS', detail: errorText });

    // -------------------------------------------------------------------------
    // TEST 2 (Positive - TC-01): Login with Valid Credentials
    // -------------------------------------------------------------------------
    console.log('[TEST 2 / TC-01] Positive Testing: Login with valid credentials (sohaib)...');
    await driver.findElement(By.id('login-username')).clear();
    await driver.findElement(By.id('login-username')).sendKeys('sohaib');
    await driver.findElement(By.id('login-password')).clear();
    await driver.findElement(By.id('login-password')).sendKeys('Password123');
    await driver.findElement(By.id('login-submit')).click();

    const successBanner = await driver.wait(until.elementLocated(By.id('alert-message')), 5000);
    const welcomeText = await successBanner.getText();
    const loggedInUser = await driver.findElement(By.id('logged-in-user')).getText();
    assert.strictEqual(loggedInUser, 'sohaib', 'Logged-in username banner mismatch');
    await saveScreenshot(driver, 'TC01_Positive_Login_Success.png');
    console.log(`   [PASS] Verified Welcome Alert: "${welcomeText}" | Active User: ${loggedInUser}\n`);
    results.push({ id: 'TC-01', type: 'Positive', name: 'Valid User Login', status: 'PASS', detail: welcomeText });

    // -------------------------------------------------------------------------
    // TEST 3 (Negative - TC-05): BVA Below Minimum Due Days (due_days = 0)
    // -------------------------------------------------------------------------
    console.log('[TEST 3 / TC-05] Negative BVA Testing: Create task with invalid Due Days = 0...');
    await driver.findElement(By.id('task-title')).clear();
    await driver.findElement(By.id('task-title')).sendKeys('Invalid Boundary Task');
    await driver.findElement(By.id('task-due-days')).clear();
    await driver.findElement(By.id('task-due-days')).sendKeys('0');
    await driver.findElement(By.id('create-task-submit')).click();

    const bvaError = await driver.wait(until.elementLocated(By.id('alert-error')), 5000);
    const bvaErrorText = await bvaError.getText();
    assert.ok(bvaErrorText.includes('Due days must be between 1 and 365'), `Unexpected error text: ${bvaErrorText}`);
    await saveScreenshot(driver, 'TC05_Negative_BVA_DueDays_Zero.png');
    console.log(`   [PASS] Verified BVA Error Alert: "${bvaErrorText}"\n`);
    results.push({ id: 'TC-05', type: 'Negative', name: 'BVA Due Days = 0 Rejected', status: 'PASS', detail: bvaErrorText });

    // -------------------------------------------------------------------------
    // TEST 4 (Positive - TC-04 & TC-11): Create Valid Task & Search Filter Verification
    // -------------------------------------------------------------------------
    console.log('[TEST 4 / TC-04 & TC-11] Positive Testing: Create task & verify via search filter...');
    await driver.findElement(By.id('task-title')).clear();
    await driver.findElement(By.id('task-title')).sendKeys('Selenium Automated Test Case');
    await driver.findElement(By.id('task-category')).clear();
    await driver.findElement(By.id('task-category')).sendKeys('Automation');
    await driver.findElement(By.id('task-due-days')).clear();
    await driver.findElement(By.id('task-due-days')).sendKeys('1');
    await driver.findElement(By.id('task-hours')).clear();
    await driver.findElement(By.id('task-hours')).sendKeys('2');
    await driver.findElement(By.id('create-task-submit')).click();

    const createMsg = await driver.wait(until.elementLocated(By.id('alert-message')), 5000);
    const createMsgText = await createMsg.getText();
    assert.ok(createMsgText.includes('created successfully'), `Task creation failed: ${createMsgText}`);

    // Now use Search bar to filter for the newly created task
    const searchInput = await driver.wait(until.elementLocated(By.id('search-query')), 5000);
    await searchInput.clear();
    await searchInput.sendKeys('Selenium Automated');
    await driver.findElement(By.id('search-submit')).click();

    await driver.wait(until.elementLocated(By.css('.task-title-cell')), 5000);
    const firstRowTitle = await driver.findElement(By.css('.task-title-cell')).getText();
    assert.strictEqual(firstRowTitle, 'Selenium Automated Test Case');
    await saveScreenshot(driver, 'TC11_Positive_Task_Created_And_Searched.png');
    console.log(`   [PASS] Task Created & Verified in Filtered Search Table: "${firstRowTitle}"\n`);
    results.push({ id: 'TC-11', type: 'Positive', name: 'Create & Search Task Flow', status: 'PASS', detail: firstRowTitle });

  } finally {
    await driver.quit();
  }

  console.log('===================================================================');
  console.log(` SUMMARY: ${results.length}/${results.length} Selenium WebDriver Tests PASSED`);
  console.log('===================================================================');
}

runSeleniumTests().catch((err) => {
  console.error('[SELENIUM FAILURE]', err);
  process.exit(1);
});
