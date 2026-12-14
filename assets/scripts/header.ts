import { listen, listenAll } from './events'

const MENU_ITEM_HEIGHT = 48

const header = document.querySelector<HTMLElement>('.header')!
const drawerButton = document.querySelector<HTMLElement>(
    '.header__drawer-inner',
)!

listen(drawerButton, 'click', () => {
    header.classList.toggle('header--expanded')
})

const toggleButtons = document.querySelectorAll<HTMLElement>('.nav__toggle')
listenAll(toggleButtons, 'click', (ev) => {
    ev.preventDefault()
    const toggleButton = ev.currentTarget as HTMLElement
    const submenu = (toggleButton.nextSibling ||
        toggleButton.parentElement!.nextSibling) as HTMLElement
    const navItem = submenu.parentElement!

    const expanded = navItem.classList.toggle('nav__item--expanded')
    submenu.style.maxHeight = expanded
        ? submenu.children.length * MENU_ITEM_HEIGHT + 'px'
        : ''
})

const closeTriggers = document.querySelectorAll<HTMLElement>(
    '.header__title-link, a.nav__item-link > .nav__item-label, a.nav__subitem-link',
)
listenAll(closeTriggers, 'click', () => {
    header.classList.remove('header--expanded')
})
