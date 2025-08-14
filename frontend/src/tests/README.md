# README - Test Instructions

This folder contains unit and integration tests for multiple frontend page components, written using **Vitest** and **Vue Test Utils**. The tests cover invoice creation, invoice management, history records, user login/registration, and personal information updates.

---

## Test Files and Coverage

### 1. `CreateInvoice.test.js`
- **Coverage**
  - Form rendering, required field validation, and total amount calculation (Quantity / Unit Price / GST).
  - Validation logic before submitting an invoice (duplicate number, field errors).
  - Page navigation and success message after successful submission.
  - Handling failures (network errors, backend error messages, token expiration, etc.).
  - Form reset and back button behavior.

---

### 2. `History.test.js`
- **Coverage**
  - Load history records and pending invoices on mount, filter display by status.
  - Refresh button calls `/invoice/refresh` and updates displayed data.
  - Search and pagination functionality.
  - Mapping of invoice status to tag types, creation time formatting.
  - Viewing invoice details (including missing data warnings).
  - Downloading PDF/XML files (success and failure cases, empty file handling).
  - Displaying `loading` state during data fetching.

---

### 3. `Login.test.js`
- **Coverage**
  - Login page UI rendering (input fields, buttons).
  - Form validation (empty values, password length limit).
  - Navigation via register button.
  - Storing token and user information locally on successful login, delayed navigation.
  - Error messages for failed login or network errors.

---

### 4. `Myinvoices.test.js`
- **Coverage**
  - Load and display invoice list (only allowed statuses are shown).
  - Search and pagination.
  - Preview invoice details.
  - Send invoice (success and error cases).
  - Mark invoice as paid (including confirmation cancel branch).
  - Send payment reminder (default and modified custom email).
  - Refresh data button functionality.
  - Export and download invoices.

---

### 5. `setup.js`
- **Test Environment Initialization**
  - Global `ElMessage` mock.
  - Browser `matchMedia` method mock.
  - Cleanup after each test case (unmount components, clear local storage, reset mocks).

---

### 6. `Signup.test.js`
- **Coverage**
  - Navigation via "Back to login" button.
  - Form validation (empty values, username length, password length, password confirmation).
  - Success message and delayed navigation on successful registration.
  - Error handling for failed registration.

---

### 7. `UserInfo.test.js`
- **Coverage**
  - Load user information from local storage on mount (show error if not logged in).
  - Change password workflow (open/close dialog, confirmation prompt, form validation, success and failure cases).
  - Change notification email workflow (open/close dialog, confirmation prompt, form validation, success and failure cases).
  - Password confirmation rule validation.

---

## How to Run

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Run all tests
npm run test
