import { noop } from './common'

export const supportsPassiveListener = (() => {
    let supportsPassiveOption = false
    try {
        const opts = Object.defineProperty({}, 'passive', {
            get() {
                supportsPassiveOption = true
            },
        })
        const fn = noop
        window.addEventListener('test', fn, opts)
        window.removeEventListener('test', fn, opts)
    } catch (_e) {
        // ignored
    }
    return supportsPassiveOption
})()
