import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import UserInfo from '@/views/UserInfo.vue'

// Hoisted spies 
const { elMessageSpy, confirmSpy } = vi.hoisted(() => {
  const msg = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  const confirm = vi.fn(() => Promise.resolve()) // default: resolved
  return { elMessageSpy: msg, confirmSpy: confirm }
})

// Mock Element Plus (keep real, override message & confirm)
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return { ...actual, ElMessage: elMessageSpy, ElMessageBox: { confirm: confirmSpy } }
})
vi.mock('element-plus/es', async () => {
  const actual = await vi.importActual('element-plus/es')
  return { ...actual, ElMessage: elMessageSpy, ElMessageBox: { confirm: confirmSpy } }
})

describe('UserInfo.vue — Unit test + Integration test', () => {
  let fetchSpy

  const mountComponent = () =>
    mount(UserInfo, {
      attachTo: document.body, 
    })

  beforeEach(() => {
    vi.useFakeTimers()
    // mock logged-in user
    localStorage.setItem('userInfo', JSON.stringify({ email: 'u@demo.com', username: 'demo' }))
    localStorage.setItem('access_token', 'ACCESS_TOKEN')
    elMessageSpy.mockClear()
    elMessageSpy.success.mockClear()
    elMessageSpy.error.mockClear()
    confirmSpy.mockClear()
    // default fetch mock
    fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({
      ok: true,
      json: async () => ({ message: 'ok', success: true }),
    })
  })

  afterEach(() => {
    fetchSpy.mockRestore()
    localStorage.clear()
    vi.useRealTimers()
  })

  // Load user info from localStorage
  it('loads user info from localStorage on mount and renders disabled inputs', async () => {
    const wrapper = mountComponent()
    await flushPromises()

    const inputs = wrapper.findAll('input')
    // 0: Email, 1: Username
    expect(inputs[0].element.value).toBe('u@demo.com')
    expect(inputs[0].attributes('disabled')).toBeDefined()
    expect(inputs[1].element.value).toBe('demo')
    expect(inputs[1].attributes('disabled')).toBeDefined()
  })

  // Show error if not logged in
  it('shows error when not logged in (no userInfo in localStorage)', async () => {
    localStorage.clear()
    const wrapper = mountComponent()
    await flushPromises()
    expect(elMessageSpy.error).toHaveBeenCalledWith('Not logged in')
    wrapper.unmount()
  })

  it('opens password dialog and resets form; closes and resets on cancel', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    // Fill the form before opening
    s.passwordForm.currentPassword = 'old'
    s.passwordForm.newPassword = 'new123'
    s.passwordForm.confirmPassword = 'new123'
    s.showPasswordDialog()
    await flushPromises()
    expect(s.passwordDialogVisible).toBe(true)

    // Inject fake form instance via .value to avoid call errors
    s.passwordFormRef.value = { clearValidate: vi.fn(), validate: vi.fn().mockResolvedValue() }

    s.cancelPasswordChange()
    await flushPromises()
    expect(s.passwordDialogVisible).toBe(false)
    expect(s.passwordForm.currentPassword).toBe('')
    expect(s.passwordForm.newPassword).toBe('')
    expect(s.passwordForm.confirmPassword).toBe('')
  })

  // ---------- Unit test: confirm box behavior when closing password dialog ----------
  it('handlePasswordDialogClose closes or keeps open based on ElMessageBox.confirm result', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.showPasswordDialog()
    await flushPromises()
    expect(s.passwordDialogVisible).toBe(true)

    // confirm resolves -> close
    confirmSpy.mockResolvedValueOnce()
    await s.handlePasswordDialogClose()
    await flushPromises()
    expect(s.passwordDialogVisible).toBe(false)

    // reopen and reject -> keep open
    s.showPasswordDialog()
    await flushPromises()
    confirmSpy.mockRejectedValueOnce(new Error('cancel'))
    await s.handlePasswordDialogClose()
    await flushPromises()
    expect(s.passwordDialogVisible).toBe(true)
  })

  // Change password success
  it('changePassword: calls API after validation, shows success, closes and resets form', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    s.showPasswordDialog()
    await flushPromises()

    // Inject fake form instance with validate resolving
    s.passwordFormRef.value = {
      validate: vi.fn().mockResolvedValue(),
      clearValidate: vi.fn(),
    }

    s.passwordForm.currentPassword = 'oldP@ss'
    s.passwordForm.newPassword = 'newPass1'
    s.passwordForm.confirmPassword = 'newPass1'

    // Delay fetch to observe flow
    let resolveFetch
    fetchSpy.mockReturnValueOnce(
      new Promise((res) => {
        resolveFetch = () =>
          res({ ok: true, json: async () => ({ message: 'Password updated successfully!' }) })
      })
    )

    const p = s.changePassword()
    await flushPromises() 
    resolveFetch()
    await p
    await flushPromises()

    expect(fetchSpy).toHaveBeenCalledWith('http://localhost:5020/change-password', expect.objectContaining({
      method: 'POST',
      headers: expect.objectContaining({
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ACCESS_TOKEN',
      }),
      body: JSON.stringify({
        currentPassword: 'oldP@ss',
        newPassword: 'newPass1',
        confirmPassword: 'newPass1',
      }),
    }))
    expect(elMessageSpy.success).toHaveBeenCalledWith('Password updated successfully!')
    expect(s.passwordDialogVisible).toBe(false)
    expect(s.passwordForm.currentPassword).toBe('')
    expect(s.passwordForm.newPassword).toBe('')
    expect(s.passwordForm.confirmPassword).toBe('')
  })

  // Change password failure
  it('changePassword: shows error when API returns not ok', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    s.showPasswordDialog()
    await flushPromises()
    s.passwordFormRef.value = { validate: vi.fn().mockResolvedValue(), clearValidate: vi.fn() }

    s.passwordForm.currentPassword = 'old'
    s.passwordForm.newPassword = 'short'
    s.passwordForm.confirmPassword = 'short'

    fetchSpy.mockResolvedValueOnce({ ok: false, json: async () => ({ message: 'Password update failed' }) })

    await s.changePassword()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(expect.stringContaining('Password update failed'))
    // Keep dialog open on error
    expect(s.passwordDialogVisible).toBe(true)
  })

  // ---------- Unit test: open/close/reset email dialog ----------
  it('opens email dialog and resets; closes and resets on cancel', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.emailForm.notification_email = 'new@x.com'
    s.showEmailDialog()
    await flushPromises()
    expect(s.emailDialogVisible).toBe(true)

    s.emailFormRef.value = { clearValidate: vi.fn(), validate: vi.fn().mockResolvedValue() }
    s.cancelEmailChange()
    await flushPromises()
    expect(s.emailDialogVisible).toBe(false)
    expect(s.emailForm.notification_email).toBe('')
  })

  // Confirm prompt when closing email dialog
  it('handleEmailDialogClose uses confirm box', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.showEmailDialog()
    await flushPromises()
    confirmSpy.mockResolvedValueOnce()
    await s.handleEmailDialogClose()
    await flushPromises()
    expect(s.emailDialogVisible).toBe(false)

    s.showEmailDialog()
    await flushPromises()
    confirmSpy.mockRejectedValueOnce(new Error('cancel'))
    await s.handleEmailDialogClose()
    await flushPromises()
    expect(s.emailDialogVisible).toBe(true)
  })

  // Change email success
  it('changeEmail: calls API after validation, shows success, closes and resets form', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    s.showEmailDialog()
    await flushPromises()

    s.emailFormRef.value = { validate: vi.fn().mockResolvedValue(), clearValidate: vi.fn() }
    s.emailForm.notification_email = 'notify@demo.com'

    let resolveFetch
    fetchSpy.mockReturnValueOnce(
      new Promise((res) => {
        resolveFetch = () =>
          res({ ok: true, json: async () => ({ success: true, message: 'Email updated successfully!' }) })
      })
    )

    const p = s.changeEmail()
    await flushPromises() // let validate() execute and return
    resolveFetch()
    await p
    await flushPromises()

    expect(fetchSpy).toHaveBeenCalledWith('http://localhost:5020/notification-email', expect.objectContaining({
      method: 'PUT',
      headers: expect.objectContaining({
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ACCESS_TOKEN',
      }),
      body: JSON.stringify({ notification_email: 'notify@demo.com' }),
    }))
    expect(elMessageSpy.success).toHaveBeenCalledWith('Email updated successfully!')
    expect(s.emailDialogVisible).toBe(false)
    expect(s.emailForm.notification_email).toBe('')
  })

  // Change email returns success=false
  it('changeEmail: shows error when API returns success=false', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    s.showEmailDialog()
    await flushPromises()
    s.emailFormRef.value = { validate: vi.fn().mockResolvedValue(), clearValidate: vi.fn() }
    s.emailForm.notification_email = 'bad@x'

    fetchSpy.mockResolvedValueOnce({ ok: true, json: async () => ({ success: false, message: 'Email update failed' }) })

    await s.changeEmail()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(expect.stringContaining('Email update failed'))
    expect(s.emailDialogVisible).toBe(true) // Keep open on error
  })

  // No API call when email validation fails
  it('does not call API when email validation fails', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    s.showEmailDialog()
    await flushPromises()
    s.emailFormRef.value = { validate: vi.fn().mockRejectedValue(new Error('invalid email')), clearValidate: vi.fn() }

    await s.changeEmail()
    await flushPromises()

    expect(fetchSpy).not.toHaveBeenCalled()
    expect(elMessageSpy.error).toHaveBeenCalledWith(expect.stringContaining('Email update failed'))
  })

  // Password confirm rule
  it('returns error when confirm password does not match new password', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    s.passwordForm.newPassword = 'abc123'
    const rule = s.passwordRules.confirmPassword[1]
    const cb = vi.fn()
    rule.validator({}, 'mismatch', cb)
    expect(cb).toHaveBeenCalled()
    const err = cb.mock.calls[0][0]
    expect(err).toBeInstanceOf(Error)
    expect(err.message).toBe('Passwords do not match')
  })
})
