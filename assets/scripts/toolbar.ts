import { listen } from './events'
import { getQRCode } from './qrcode'
import { createRangeSlider } from './rangeslider'

const toolbarLocalStorageKey = 'toolbar'
const fontSizeLocalStorageKey = 'fontsize'

function getInitialFontSize() {
    try {
        return Number(localStorage.getItem(fontSizeLocalStorageKey)) || 100
    } catch (_) {
        return 100
    }
}

function storeFontSize(val: number) {
    try {
        localStorage.setItem(fontSizeLocalStorageKey, val + '')
    } catch (_) {
        // Omitted
    }
}

function registerFontsizeButton(toolbar: HTMLElement) {
    const button = document.createElement('div')
    button.className = 'icon toolbar__fontsize'
    toolbar.insertBefore(button, toolbar.firstChild)

    const initialValue = getInitialFontSize()
    const main = document.querySelector<HTMLElement>('.main')!
    const slider = createRangeSlider({
        min: 80,
        max: 160,
        value: initialValue,
        onChange(val) {
            main.style.fontSize = (val / 100).toFixed(2) + 'em'
            storeFontSize(val)
        },
    })

    const popup = document.querySelector<HTMLElement>('.fontsize')!

    const editor = document.createElement('div')
    editor.className = 'fontsize__editor'
    popup.appendChild(editor)

    const minus = document.createElement('div')
    minus.className = 'icon fontsize__button fontsize__button--minus'
    editor.appendChild(minus)

    const sliderContainer = document.createElement('div')
    sliderContainer.className = 'fontsize__slider'
    sliderContainer.appendChild(slider.element)
    editor.appendChild(sliderContainer)

    const plus = document.createElement('div')
    plus.className = 'icon fontsize__button fontsize__button--plus'
    editor.appendChild(plus)

    listen(plus, 'click', () => {
        slider.val(slider.val() + 10)
    })

    listen(minus, 'click', () => {
        slider.val(slider.val() - 10)
    })

    listen(button, 'click', () => {
        popup.classList.toggle('fontsize--hidden')
    })
}

function registerQrcodeButton(toolbar: HTMLElement) {
    const button = document.createElement('div')
    button.className = 'icon toolbar__qrcode'
    toolbar.insertBefore(button, toolbar.firstChild)

    const container = document.createElement('div')
    container.className = 'qrcode qrcode--hidden'
    document.getElementById('app')!.appendChild(container)

    const popup = document.createElement('div')
    popup.className = 'qrcode__container'
    container.appendChild(popup)

    const close = document.createElement('div')
    close.className = 'icon qrcode__close'
    popup.appendChild(close)

    listen(button, 'click', () => {
        if (popup.childNodes.length === 1) {
            const qrcode = getQRCode(location.href)
            popup.appendChild(qrcode)
        }
        const qrcodeSize =
            Math.max(
                100,
                Math.min(500, window.innerWidth, window.innerHeight) - 100,
            ) + 'px'
        popup.style.width = qrcodeSize
        popup.style.height = qrcodeSize
        container.classList.remove('qrcode--hidden')
    })

    listen(close, 'click', () => {
        container.classList.add('qrcode--hidden')
    })
}

function registerShareButton(toolbar: HTMLElement) {
    const button = document.createElement('div')
    button.className = 'icon toolbar__share'
    toolbar.insertBefore(button, toolbar.firstChild)

    listen(button, 'click', () => {
        if (window.navigator && typeof navigator.share === 'function') {
            navigator.share({
                url: location.href,
                title: document.title,
            })
        }
    })
}

function registerSearchButton(toolbar: HTMLElement) {
    const button = document.createElement('div')
    button.className = 'icon toolbar__search'
    toolbar.appendChild(button)

    const container = document.querySelector<HTMLElement>('.search-bar')!
    const input = container.querySelector<HTMLInputElement>('.search__input')!
    listen(button, 'click', () => {
        container.classList.remove('search-bar--hidden')
        input.focus()
    })
    listen(container, 'click', (ev) => {
        if (ev.target === ev.currentTarget) {
            container.classList.add('search-bar--hidden')
        }
    })
    listen(
        document.querySelector<HTMLElement>('.search-bar__close')!,
        'click',
        () => {
            container.classList.add('search-bar--hidden')
        },
    )
}

const staffStorageKey = 'staff'

function getStaffState(): string | null {
    try {
        return sessionStorage.getItem(staffStorageKey)
    } catch (_) {
        return null
    }
}

function storeStaffState(state: '0' | '1') {
    try {
        sessionStorage.setItem(staffStorageKey, state)
    } catch (_) {
        return
    }
}

function insertEditLink(toolbar: HTMLElement, url: string) {
    const link = document.createElement('a')
    link.className = 'toolbar__edit'
    link.href = url
    link.textContent = '✏️'
    toolbar.appendChild(link)
}

function registerEditButton(toolbar: HTMLElement) {
    if (getStaffState() === '0') {
        return
    }

    const request = new XMLHttpRequest()
    request.open(
        'GET',
        `/adminapi/edit-url?path=${encodeURIComponent(location.pathname)}`,
    )
    request.withCredentials = true
    request.onreadystatechange = () => {
        if (request.readyState !== 4) {
            return
        }
        if (request.status >= 200 && request.status < 300) {
            storeStaffState('1')
            let data: { url?: unknown }
            try {
                data = JSON.parse(request.responseText)
            } catch (_) {
                return
            }
            if (data && typeof data.url === 'string') {
                insertEditLink(toolbar, data.url)
            }
        } else if (request.status === 401 || request.status === 403) {
            storeStaffState('0')
        }
    }
    request.send()
}

let toggleState = false

function registerToggleButton(toolbar: HTMLElement) {
    const button = document.createElement('div')
    button.className = 'icon toolbar__toggle'
    toolbar.insertBefore(button, toolbar.firstChild)

    listen(button, 'click', () => {
        toolbar.classList.toggle('toolbar--expanded')
        toggleState = !toggleState
        localStorage.setItem(toolbarLocalStorageKey, toggleState ? '1' : '0')
    })
}

function registerToolbar() {
    const toolbar = document.querySelector('.toolbar') as HTMLElement

    toggleState = localStorage.getItem(toolbarLocalStorageKey) !== '0'
    if (toggleState) {
        toolbar.classList.add('toolbar--expanded')
    }
    toolbar.style.display = 'block'

    registerSearchButton(toolbar)
    registerQrcodeButton(toolbar)
    registerShareButton(toolbar)
    registerFontsizeButton(toolbar)
    registerToggleButton(toolbar)
    registerEditButton(toolbar)
}

registerToolbar()
